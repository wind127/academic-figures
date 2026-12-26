"""Convert compose.py's basic SVG subset into a new, single-slide native PPTX.

No raster fallback. Keep text editable, including its Chinese font and anchor.
PowerPoint font metrics can differ; check text and arrow clearances after export.
Transforms support translation, positive uniform scaling and the centered
vertical axis title emitted by plots.series. Other rotations are rejected.
CSS blocks, opacity, markers, arcs and images are rejected.
"""
import argparse
from copy import deepcopy
from math import isfinite
from pathlib import Path
import re
import unicodedata

from defusedxml import ElementTree as xml
from PIL import ImageColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Mm

if __package__:
    from .native import Canvas
else:
    from native import Canvas


_PT_MM = 72 / 25.4
_NUMBER = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[Ee][+-]?\d+)?"
_ATTRS = {
    "svg": "width height viewBox version preserveAspectRatio",
    "g": "",
    "rect": "x y width height rx ry",
    "circle": "cx cy r",
    "ellipse": "cx cy rx ry",
    "line": "x1 y1 x2 y2",
    "polyline": "points",
    "polygon": "points",
    "path": "d",
    "text": "x y dx dy",
}
_STYLE = set("""fill stroke stroke-width stroke-dasharray stroke-linejoin stroke-linecap
    font-family font-size font-weight font-style text-anchor dominant-baseline color""".split())


class _SvgCanvas(Canvas):
    def _point(self, x, y):
        # A viewBox that exactly fills the slide can round a few ulps beyond it.
        return super()._point(round(x, 9), round(y, 9))


def _number(value):
    n = float(value)
    if not isfinite(n):
        raise ValueError(f"Non-finite value {value!r}")
    return n


def _length(value):
    """Return CSS lengths in user units (96 px/in before viewBox scaling)."""
    match = re.fullmatch(f"({_NUMBER})(px|pt|mm|cm|in)?", value.strip())
    if not match:
        raise ValueError(f"Invalid or unsupported SVG length {value!r}")
    return _number(match[1]) * {None: 1, "px": 1, "pt": 96/72, "mm": 96/25.4,
                                "cm": 96/2.54, "in": 96}[match[2]]


def _tokens(value, commands=False):
    pattern = _NUMBER + (r"|[A-Za-z]" if commands else "")
    if re.sub(pattern, "", value).strip(", \t\r\n"):
        raise ValueError(f"Unsupported data near {value[:80]!r}")
    return [s if s.isalpha() else _number(s) for s in re.findall(pattern, value)]


def _transform(parent, value):
    s, x, y = parent
    while value.strip():
        match = re.match(r"\s*(translate|scale)\s*\(([^()]*)\)[,\s]*", value)
        if not match:
            raise ValueError(f"Unsupported transform {value!r}")
        args = _tokens(match[2])
        if not 1 <= len(args) <= 2:
            raise ValueError(f"Invalid transform {value!r}")
        if match[1] == "translate":
            x += s * args[0]
            y += s * (args[1] if len(args) > 1 else 0)
        elif args[0] <= 0 or args[0] != args[-1]:
            raise ValueError("Use positive uniform scale only")
        else:
            s *= args[0]
        value = value[match.end():]
    return s, x, y


def _check_axis_rotation(group, value, style):
    """Only plots.series' one centered label can rotate about its own anchor."""
    match = re.fullmatch(r"rotate\s*\(([^()]*)\)", value)
    if not match or len(group) != 1 or group[0].tag not in (
            "text", "{http://www.w3.org/2000/svg}text"):
        raise ValueError("Unsupported rotation: expected one centered axis label")
    label = group[0]
    attrs = _style(label, "text", style)
    pivot = [_length(label.get(k, "0")) for k in ("x", "y")]
    if (_tokens(match[1]) != [-90, *pivot] or label.get("transform")
            or any(_length(label.get(k, "0")) for k in ("dx", "dy"))
            or attrs.get("text-anchor") != "middle"
            or attrs.get("dominant-baseline") != "central"):
        raise ValueError("Unsupported rotation: use rotate(-90 x y) centered on the axis label")


def _style(elem, tag, parent):
    attrs = elem.attrib
    unknown = set(attrs) - set(_ATTRS[tag].split()) - _STYLE - {
        "transform", "style", "id", "role", "aria-label",
    }
    for key in unknown:
        if not key.startswith("data-"):
            raise ValueError(f"Unsupported {tag} attribute {key!r}")
    style = {**parent, **{k: v.strip() for k, v in attrs.items() if k in _STYLE}}
    for prop in elem.get("style", "").split(";"):
        if prop.strip():
            key, _, value = prop.partition(":")
            if key.strip() not in _STYLE or not value.strip():
                raise ValueError(f"Unsupported inline style {prop!r}")
            style[key.strip()] = value.strip()
    return style


def _rgb(value, style):
    if value.lower() == "currentcolor":
        value = style.get("color", "black")
    if value == "none":
        return None
    if not re.fullmatch(r"#[a-fA-F0-9]{3}(?:[a-fA-F0-9]{3})?|[a-zA-Z]+|rgb\([0-9, %]+\)", value):
        raise ValueError(f"Unsupported color {value!r}")
    rgb = ImageColor.getrgb(value)
    if len(rgb) != 3 or max(rgb) > 255:
        raise ValueError(f"Expected opaque RGB color {value!r}")
    return "%02X%02X%02X" % rgb


def _path(data):
    """Resolve relative and implicit coordinates, retaining Bézier controls."""
    parts = _tokens(data, commands=True)
    if not parts or parts[0] not in ("M", "m"):
        raise ValueError("Expected a move at the start of the SVG path")
    x = y = i = 0
    commands = []
    while i < len(parts):
        if isinstance(parts[i], str):
            cmd = parts[i]
            i += 1
        op = cmd.upper()
        if op == "Z":
            commands.append(("Z", []))
            x, y = origin
            cmd = ""
            continue
        n = {"M": 2, "L": 2, "V": 1, "H": 1, "C": 6, "S": 4, "Q": 4, "T": 2}.get(op)
        if not n:
            raise ValueError(f"Unsupported or missing path command {cmd!r}")
        args = parts[i:i+n]
        if len(args) != n or any(isinstance(v, str) for v in args):
            raise ValueError(f"Missing coordinates for path command {cmd!r}")
        i += n
        dx, dy = (x, y) if cmd.islower() else (0, 0)
        if op in ("H", "V"):
            pts = [(args[0] + dx, y) if op == "H" else (x, args[0] + dy)]
            op = "L"
        else:
            pts = [(a + dx, b + dy) for a, b in zip(args[::2], args[1::2])]
        if op == "M":
            origin = pts[0]
            cmd = "l" if cmd == "m" else "L"
        if op in ("S", "T"):
            op = "C" if op == "S" else "Q"
            prev, controls = commands[-1]
            a, b = controls[-2] if prev == op else (x, y)
            pts.insert(0, (2*x-a, 2*y-b))
        x, y = pts[-1]
        commands.append((op, pts))
    return commands


def _child(parent, name, **attrs):
    node = OxmlElement("a:" + name)
    for key, val in attrs.items():
        node.set(key, str(val))
    parent.append(node)
    return node


def _freeform(canvas, name, commands, point, paint):
    """Use one native path per SVG element so holes and joins stay together."""
    paths = [(op, [point(x, y) for x, y in pts]) for op, pts in commands]
    if [op for op, _ in paths] == ["M", "L"]:
        if paint["stroke"] is None:
            return None
        return canvas.arrow(name, [pts[0] for _, pts in paths], head=False,
                            width=paint["width"], color=paint["stroke"])
    xs, ys = zip(*(pt for _, pts in paths for pt in pts))
    x, y = min(xs), min(ys)
    w, h = max(xs)-x, max(ys)-y
    # For degenerate axes use a nonzero local coordinate system.
    obj = canvas.shape(name, x, y, max(w, .0001), max(h, .0001), **paint)
    geom = OxmlElement("a:custGeom")
    for field in ("avLst", "gdLst", "ahLst", "cxnLst"):
        _child(geom, field)
    _child(geom, "rect", l="l", t="t", r="r", b="b")
    path_w, path_h = obj.width, obj.height
    path = _child(_child(geom, "pathLst"), "path", w=path_w, h=path_h)
    tags = dict(M="moveTo", L="lnTo", Q="quadBezTo", C="cubicBezTo", Z="close")
    for op, pts in paths:
        node = _child(path, tags[op])
        for a, b in pts:
            _child(node, "pt", x=round((a-x)*path_w/w) if w else 0,
                   y=round((b-y)*path_h/h) if h else 0)
    props = obj._element.spPr
    props.replace(props.prstGeom, geom)
    return obj


def _line_style(obj, style, width):
    line = obj._element.spPr.get_or_add_ln()
    cap = style.get("stroke-linecap", "butt")
    join = style.get("stroke-linejoin", "miter")
    if cap not in ("butt", "round", "square") or join not in ("round", "miter", "bevel"):
        raise ValueError(f"Unsupported line cap or join {cap!r}, {join!r}")
    line.set("cap", {"butt": "flat", "round": "rnd", "square": "sq"}[cap])
    dash = style.get("stroke-dasharray", "none")
    if dash != "none":
        values = _tokens(dash)
        if not values or min(values) <= 0:
            raise ValueError(f"Expected positive dash lengths, got {dash!r}")
        if len(values) % 2:
            values *= 2
        pattern = _child(line, "custDash")
        for d, sp in zip(values[::2], values[1::2]):
            _child(pattern, "ds", d=round(100000*d/width), sp=round(100000*sp/width))
    _child(line, join, **({"lim": "400000"} if join == "miter" else {}))


def _inline(elem):
    """Only accept the flat, relative script runs emitted by AF.paper."""
    if elem.text:
        raise ValueError("Use a tspan for each inline run")
    parts = []
    for child in elem:
        kind = child.get("data-af-kind")
        if (child.tag not in ("tspan", "{http://www.w3.org/2000/svg}tspan")
                or len(child) or child.tail or not child.text
                or kind not in ("v", "math", "plain", "sub", "sup")):
            raise ValueError("Unsupported nested text")
        font = "Arial" if kind == "plain" else "Times New Roman"
        family = "Arial,Microsoft YaHei,sans-serif" if kind == "plain" else "Times New Roman,serif"
        italic = child.get("font-style") == "italic"
        expected = {"data-af-kind": kind, "font-family": family,
                    "font-style": "italic" if italic else "normal"}
        shift = {"sub": -22500, "sup": 30000}.get(kind, 0)
        if shift:
            expected.update({"font-size": "75%", "baseline-shift": "-46%" if shift < 0 else "23%"})
        if child.attrib != expected or (not shift and italic != (kind == "v")):
            raise ValueError("Use AF.paper inline styles without positioning or custom CSS")
        parts.append((child.text, font, italic, shift))
    return parts


def _text(canvas, name, value, x, y, scale, style, paint, parts=None, *, vertical=False):
    if paint["stroke"]:
        raise ValueError("Outlined text is not supported")
    if not value or not paint["fill"]:
        return None
    em = scale * _length(style.get("font-size", "16"))
    size = round(em * _PT_MM * 100)
    if not 100 <= size <= 400000:
        raise ValueError(f"Font outside PowerPoint's 1–4000 pt range for {value!r}")
    anchor = style.get("text-anchor", "start")
    aligns = {"start": PP_ALIGN.LEFT, "middle": PP_ALIGN.CENTER, "end": PP_ALIGN.RIGHT}
    baseline = style.get("dominant-baseline", "auto")
    if anchor not in aligns or baseline not in ("central", "middle", "alphabetic", "auto"):
        raise ValueError(f"Unsupported text alignment {anchor!r}, {baseline!r}")
    if baseline in ("auto", "alphabetic"):
        y -= .35 * em
    weight = style.get("font-weight", "400")
    font_style = style.get("font-style", "normal")
    if not re.fullmatch(r"normal|bold|[1-9]00", weight) or font_style not in ("normal", "italic"):
        raise ValueError(f"Unsupported text style {weight!r}, {font_style!r}")
    fonts = [f.strip(" '\"") for f in style.get("font-family", "Arial").split(",")]
    aliases = {"sans-serif": "Arial", "serif": "Times New Roman", "monospace": "Courier New"}
    latin = aliases.get(fonts[0], fonts[0])
    east_asian = next((f for f in fonts if re.search(
        r"[\u3400-\u9fff]|YaHei|SimSun|SimHei|CJK|Songti|PingFang|Source Han", f, re.I
    )), canvas.east_asian)
    # No wrapping or text-fit scaling. Only estimate the selectable textbox,
    # keeping the actual anchor fixed even at the boundary of the slide.
    w = em * (.35 + sum(1 if unicodedata.east_asian_width(c) in "WF" else .65 for c in value))
    if vertical:
        # Validate the visible bounds first. The unrotated width can extend
        # beyond the left edge even though the full vertical title fits.
        w = min(w, 2*y, 2*(canvas.height-y))
        h = min(em * 1.25, 2*x, 2*(canvas.width-x))
        bounds = x-h/2, y-w/2, h, w
    else:
        w = min(w, {"start": canvas.width-x, "end": x, "middle": 2*min(x, canvas.width-x)}[anchor])
        h = min(em * 1.25, 2*y, 2*(canvas.height-y))
        bounds = x - w * {"start": 0, "middle": .5, "end": 1}[anchor], y-h/2, w, h
    obj = canvas.text(name, *bounds, value, size=size/100,
                      align=aligns[anchor], font=latin, color=paint["fill"],
                      bold=weight in ("bold", "600", "700", "800", "900"),
                      italic=font_style == "italic")
    if vertical:
        obj.width, obj.height = Mm(w), Mm(h)
        obj.left, obj.top = Mm(x-w/2), Mm(y-h/2)
        obj.rotation = 270
    for run in obj._element.xpath(".//a:rPr"):
        run.set("sz", str(size))
    for font in obj._element.xpath(".//a:ea"):
        font.set("typeface", east_asian)
    if parts:
        # Keep a mixed label in one editable textbox. DrawingML baseline is
        # measured in thousandths of a percent of the parent font size.
        runs = obj._element.xpath(".//a:r")
        if len(runs) != 1:
            raise ValueError("Inline labels must fit on a single line")
        original = runs[0]
        for content, face, italic, shift in parts:
            child = deepcopy(original)
            child.t.text = content
            props = child.get_or_add_rPr()
            props.set("i", "1" if italic else "0")
            props.find("{*}latin").set("typeface", face)
            if face == "Times New Roman":
                props.find("{*}ea").set("typeface", face)
            if shift:
                # The tested Impress reader reduces shifted text to 58%.
                # Match SVG's 75% script height; keep the absolute baseline shift.
                script_size = round(size * 75 / 58)
                if script_size > 400000:
                    raise ValueError("Script size outside PowerPoint range")
                props.set("sz", str(script_size))
                props.set("baseline", str(round(shift * size / script_size)))
            original.addprevious(child)
        original.getparent().remove(original)
    return obj


def _draw(canvas, elem, tag, name, style, transform, *, vertical=False):
    scale, tx, ty = transform

    def length(key, default="0"):
        return _length(elem.get(key, default))

    def point(x, y):
        return x*scale + tx, y*scale + ty

    width = _length(style.get("stroke-width", "1"))
    if width < 0:
        raise ValueError("Negative stroke width")
    paint = dict(fill=_rgb(style.get("fill", "black"), style),
                 stroke=_rgb(style.get("stroke", "none"), style) if width else None,
                 width=width*scale*_PT_MM)
    if tag == "text":
        x, y = point(length("x")+length("dx"), length("y")+length("dy"))
        parts = _inline(elem) if len(elem) else None
        value = "".join(p[0] for p in parts) if parts else elem.text or ""
        return _text(canvas, name, value, x, y, scale, style, paint, parts, vertical=vertical)
    if tag == "rect":
        x, y = point(length("x"), length("y"))
        w, h = length("width")*scale, length("height")*scale
        rx = length("rx", elem.get("ry", "0")) * scale
        ry = length("ry", elem.get("rx", "0")) * scale
        if rx != ry or rx < 0:
            raise ValueError("Rounded rectangles require equal nonnegative radii")
        kind = MSO_SHAPE.ROUNDED_RECTANGLE if rx else MSO_SHAPE.RECTANGLE
        obj = canvas.shape(name, x, y, w, h, kind=kind, **paint)
        if rx:
            obj.adjustments[0] = min(rx / min(w, h), .5)
    elif tag in ("circle", "ellipse"):
        x, y = point(length("cx"), length("cy"))
        rx, ry = ((length("r")*scale,)*2 if tag == "circle"
                  else (length("rx")*scale, length("ry")*scale))
        obj = canvas.shape(name, x-rx, y-ry, 2*rx, 2*ry, kind=MSO_SHAPE.OVAL, **paint)
    else:
        if tag == "path":
            commands = _path(elem.get("d", ""))
        else:
            coords = ([length(k) for k in ("x1", "y1", "x2", "y2")] if tag == "line"
                      else _tokens(elem.get("points", "")))
            if len(coords) < 4 or len(coords) % 2:
                raise ValueError(f"Invalid {tag} coordinate list")
            commands = [("L" if i else "M", [(coords[i], coords[i+1])])
                        for i in range(0, len(coords), 2)]
            if tag == "polygon":
                commands.append(("Z", []))
        obj = _freeform(canvas, name, commands, point, paint)
    if obj is not None and paint["stroke"]:
        _line_style(obj, style, width)
    return obj


def _canvas(root):
    box = _tokens(root.get("viewBox", ""))
    if box and (len(box) != 4 or min(box[2:]) <= 0):
        raise ValueError("Expected viewBox='minX minY positiveWidth positiveHeight'")
    if root.get("preserveAspectRatio", "xMidYMid meet") not in ("xMidYMid", "xMidYMid meet"):
        raise ValueError("Use the default preserveAspectRatio")
    width = _length(root.get("width", str(box[2]) if box else "0"))
    height = _length(root.get("height", str(box[3]) if box else "0"))
    x, y, w, h = box or (0, 0, width, height)
    width, height = round(width*25.4/96, 9), round(height*25.4/96, 9)
    if not 25.4 <= min(width, height) <= max(width, height) <= 1422.4:
        raise ValueError("Specify both slide dimensions within PowerPoint's 25.4–1422.4 mm range")
    scale = min(width/w, height/h)
    offset = (scale, (width-w*scale)/2-x*scale, (height-h*scale)/2-y*scale)
    return _SvgCanvas(width, height), offset


def convert(svg_path, pptx_path):
    """Write a new PPTX with native geometry and groups. Return its Path."""
    dest = Path(pptx_path)
    if dest.exists():
        raise FileExistsError(f"Refusing to overwrite {dest}")
    root = xml.parse(svg_path, forbid_dtd=True).getroot()
    prefix = "{http://www.w3.org/2000/svg}"
    if root.tag not in ("svg", prefix + "svg"):
        raise ValueError("Expected an SVG root")
    ids = [e.get("id") for e in root.iter() if "id" in e.attrib]
    reserved = set(ids)
    if len(reserved) != len(ids) or any(not i.strip() for i in ids):
        raise ValueError("Missing or duplicate SVG id")
    canvas, base = _canvas(root)

    def visit(elem, parent, transform, *, vertical=False):
        tag = elem.tag.removeprefix(prefix)
        if tag in ("title", "desc", "metadata"):
            return None
        if tag not in _ATTRS or (tag == "svg" and elem is not root):
            raise ValueError(f"Unsupported element {tag!r}; use basic SVG shapes")
        style = _style(elem, tag, parent)
        value = elem.get("transform", "").strip()
        axis = tag == "g" and value.startswith("rotate")
        if axis:
            _check_axis_rotation(elem, value, style)
        else:
            transform = _transform(transform, value)
        name = elem.get("id")
        if not name:
            number = len(canvas.objects) + 1
            while f"{tag}-{number}" in reserved:
                number += 1
            name = f"{tag}-{number}"
            reserved.add(name)
        if tag in ("svg", "g"):
            children = [visit(child, style, transform, vertical=axis) for child in elem]
            children = [obj for obj in children if obj is not None]
            if tag == "g" and children:
                return canvas._add(name, canvas.slide.shapes.add_group_shape, children)
            return None
        if len(elem) and tag != "text":
            raise ValueError(f"Nested content in {tag} {name!r} is not supported")
        try:
            return _draw(canvas, elem, tag, name, style, transform, vertical=vertical)
        except ValueError as exc:
            raise ValueError(f"{tag} {name!r}: {exc}") from exc

    visit(root, {}, base)
    if not canvas.objects:
        raise ValueError("No drawable objects")
    shape_ids = canvas.slide.element.xpath(".//p:cNvPr/@id")
    if len(shape_ids) != len(set(shape_ids)):
        raise ValueError("Duplicate PowerPoint shape IDs")
    return canvas.save(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg_path", type=Path)
    parser.add_argument("pptx_path", type=Path)
    args = parser.parse_args()
    try:
        print(convert(args.svg_path, args.pptx_path))
    except (ValueError, OSError, xml.ParseError) as exc:
        parser.error(str(exc))
