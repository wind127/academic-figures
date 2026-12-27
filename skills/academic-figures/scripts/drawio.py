"""Export an Academic Figures SVG to an editable, offline draw.io document."""
import argparse
from base64 import b64decode, b64encode
from dataclasses import dataclass
from html import escape
from io import BytesIO
import math
from pathlib import Path
import re
import unicodedata
from urllib.parse import quote
import xml.etree.ElementTree as ET
import zlib

from defusedxml.common import DefusedXmlException
from PIL import Image

if __package__:
    from . import library, svg_source as svg
else:
    import library
    import svg_source as svg


def _num(n):
    if not math.isfinite(n):
        raise ValueError("Non-finite drawing coordinate")
    return f"{n:.5f}".rstrip("0").rstrip(".") or "0"


def _bounds(points):
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


@dataclass
class _Cell:
    box: tuple
    style: dict
    value: str = ""
    children: tuple = ()
    points: tuple = ()  # absolute coordinates of a native connector
    triangle: tuple = ()

    def corners(self):
        x, y, w, h = self.box
        if self.style.get("rotation") == 270:
            x, y, w, h = x+(w-h)/2, y+(h-w)/2, h, w
        return (x, y), (x+w, y+h)


def _connect(edge, node, shapes):
    """Attach an arrow only where both endpoints match unique sibling ports."""
    ends = []
    for point in (edge.points[0], edge.points[-1]):
        matches = []
        for shape, key in shapes:
            x, y, w, h = shape.box
            for u, v in ((0, .5), (1, .5), (.5, 0), (.5, 1)):
                if math.dist(point, (x+u*w, y+v*h)) < .001:
                    matches.append((key, u, v))
        if len(matches) != 1:
            return
        ends.append(matches[0])
    if ends[0][0] == ends[1][0]:
        return
    for (key, u, v), terminal, port in zip(ends, ("source", "target"), ("exit", "entry")):
        node.set(terminal, key)
        node.set("style", node.get("style") + f"{port}X={u};{port}Y={v};{port}Perimeter=0;")


def _write_cells(root, cells, parent="1", origin=(0, 0)):
    """mxGraph stores a flat list, with child geometry local to each group."""
    ox, oy = origin
    shapes, arrows = [], []
    for item in cells:
        style = "group;" if item.children else "".join(f"{k}={v};" for k, v in item.style.items())
        node = ET.SubElement(root, "mxCell", id=str(len(root)), parent=parent,
                             value=item.value, style=style)
        geo = ET.SubElement(node, "mxGeometry", {"as": "geometry"})
        if item.points:
            if item.style["endArrow"] != "none":
                arrows.append((item, node))
            node.set("edge", "1")
            geo.set("relative", "1")
            for key, (x, y) in zip(("sourcePoint", "targetPoint"), (item.points[0], item.points[-1])):
                ET.SubElement(geo, "mxPoint", {"as": key}, x=_num(x-ox), y=_num(y-oy))
            if len(item.points) > 2:
                waypoints = ET.SubElement(geo, "Array", {"as": "points"})
                for x, y in item.points[1:-1]:
                    ET.SubElement(waypoints, "mxPoint", x=_num(x-ox), y=_num(y-oy))
        else:
            node.set("vertex", "1")
            if item.style.get("shape") in ("rectangle", "ellipse"):
                shapes.append((item, node.get("id")))
            x, y, w, h = item.box
            geo.attrib.update(x=_num(x-ox), y=_num(y-oy), width=_num(max(w, .001)),
                              height=_num(max(h, .001)))
            if item.children:
                node.set("connectable", "0")
                _write_cells(root, item.children, node.get("id"), (x, y))
    for edge, node in arrows:
        _connect(edge, node, shapes)


def _stencil(commands, box):
    """Keep a complete Bezier/compound path in one resizable custom shape."""
    x, y, w, h = box
    shape = ET.Element("shape", name="Path", w="100", h="100", aspect="variable",
                       strokewidth="inherit")
    fg = ET.SubElement(shape, "foreground")
    path = ET.SubElement(fg, "path")
    tags = dict(M="move", L="line", Q="quad", C="curve", Z="close")
    for op, pts in commands:
        step = ET.SubElement(path, tags[op])
        for i, (a, b) in enumerate(pts, 1):
            suffix = str(i) if len(pts) > 1 else ""
            step.set("x"+suffix, _num((a-x)*100/w if w else 0))
            step.set("y"+suffix, _num((b-y)*100/h if h else 0))
    ET.SubElement(fg, "fillstroke")
    # draw.io's Graph.compress uses encodeURIComponent followed by raw DEFLATE.
    payload = quote(ET.tostring(shape, encoding="unicode"), safe="").encode("ascii")
    compressor = zlib.compressobj(wbits=-15)
    data = compressor.compress(payload) + compressor.flush()
    return "stencil(" + b64encode(data).decode("ascii") + ")"


def _arrow(edge, head, siblings):
    """Recognize only the shaft/triangle pairs emitted by vector.js and ET-BERT."""
    if not edge.points or not head.triangle or edge.style["strokeColor"] != head.style["fillColor"]:
        return False
    (x, y), (a, b), (c, d) = head.triangle
    dx, dy = x - (a+c)/2, y - (b+d)/2
    size = math.hypot(dx, dy)
    sx, sy = edge.points[-2]
    ex, ey = edge.points[-1]
    if (not size or math.dist((ex, ey), (x-.8*dx, y-.8*dy)) > .001
            or abs((ex-sx)*dy - (ey-sy)*dx) > .001*size
            or (ex-sx)*dx + (ey-sy)*dy <= 0
            or not .85 < math.hypot(a-c, b-d)/size < .89
            or abs((a-c)*dx + (b-d)*dy) > .001*size):
        return False
    # AF.route emits one line per leg. Preserve the bends as editable waypoints.
    while (siblings and siblings[-1].points and siblings[-1].style == edge.style
           and siblings[-1].points[-1] == edge.points[0]):
        edge.points = siblings.pop().points[:-1] + edge.points
    edge.points = (*edge.points[:-1], (x, y))
    edge.box = _bounds(edge.points)
    edge.style.update(endArrow="block", endFill=1,
                      endSize=_num(max(1, size-float(edge.style["strokeWidth"]))))
    return True


def _label(elem, style, transform, fill, vertical, page):
    s, tx, ty = transform
    em = s * svg.length(style.get("font-size", "16"))
    x = tx + s * (svg.length(elem.get("x", "0")) + svg.length(elem.get("dx", "0")))
    y = ty + s * (svg.length(elem.get("y", "0")) + svg.length(elem.get("dy", "0")))
    anchor = style.get("text-anchor", "start")
    align = {"middle": "center", "start": "left", "end": "right"}
    baseline = style.get("dominant-baseline", "auto")
    if em <= 0 or anchor not in align or baseline not in ("central", "middle", "auto", "alphabetic"):
        raise ValueError("Unsupported font size or text alignment")
    if baseline in ("auto", "alphabetic"):
        y -= .35*em
    family = style.get("font-family", "Arial").split(",")[0].strip(" '\"")
    if not re.fullmatch(r"[\w .-]+", family):
        raise ValueError("Invalid font family")
    weight = style.get("font-weight", "400")
    italic = style.get("font-style", "normal")
    if not re.fullmatch(r"normal|bold|[1-9]00", weight) or italic not in ("normal", "italic"):
        raise ValueError("Unsupported text style")
    flags = int(weight in ("bold", "600", "700", "800", "900")) + 2*(italic == "italic")
    runs = svg.inline(elem) if len(elem) else []
    text = "".join(elem.itertext())
    if not text or fill == "none":
        return None
    value = text
    if runs:
        fragments = []
        for part, face, slant, shift in runs:
            part = escape(part)
            if slant:
                part = f"<i>{part}</i>"
            if shift:
                tag = "sup" if shift > 0 else "sub"
                part = f"<{tag}>{part}</{tag}>"
            fragments.append(f'<font face="{face}">{part}</font>')
        value = "".join(fragments)
    w = em * (.35 + sum(1 if unicodedata.east_asian_width(c) in "WF" else .65 for c in text))
    h = em * 1.25
    # Constrain the selectable box, not the type size. Keep the SVG anchor.
    pw, ph = page
    if vertical:
        w, h = min(w, 2*y, 2*(ph-y)), min(h, 2*x, 2*(pw-x))
    else:
        w = min(w, {"start": pw-x, "end": x, "middle": 2*min(x, pw-x)}[anchor])
        h = min(h, 2*y, 2*(ph-y))
    w, h = max(w, .001), max(h, .001)
    left = x - w * {"start": 0, "middle": .5, "end": 1}[anchor]
    attrs = dict(shape="text", html=int(bool(runs)), align=align[anchor], verticalAlign="middle",
                 spacing=0, whiteSpace="nowrap", overflow="visible", fillColor="none",
                 strokeColor="none", fontColor=fill, fontFamily=family, fontSize=_num(em),
                 fontStyle=flags)
    if vertical:
        attrs.update(rotation=270)
    return _Cell((left, y-h/2, w, h), attrs, value)


def _image(elem, tag, transform):
    """Only the existing, self-contained frame and library icon formats are allowed."""
    s, tx, ty = transform
    x, y, w, h = [s*svg.length(elem.get(k, "0")) for k in ("x", "y", "width", "height")]
    if min(w, h) <= 0:
        raise ValueError("Image needs positive dimensions")
    if tag == "svg" and elem.get("data-asset"):
        data = ET.tostring(elem, encoding="utf-8")
        library.inspect_svg(data)
        mime = "svg+xml"
    else:
        uri = elem.get("href", "")
        if (len(elem) or not uri.startswith("data:image/png;base64,")
                or set(elem.attrib) - {"href", "x", "y", "width", "height", "preserveAspectRatio", "id"}):
            raise ValueError("Only embedded PNG frames and local library icons are supported")
        data = b64decode(uri.partition(",")[2], validate=True)
        try:
            with Image.open(BytesIO(data), formats=["PNG"]) as im:
                im.verify()
        except (OSError, SyntaxError, Image.DecompressionBombError) as exc:
            raise ValueError("Invalid inline PNG") from exc
        mime = "png"
    image = "data:image/" + mime + "," + b64encode(data).decode("ascii")
    return _Cell((tx+x, ty+y, w, h), dict(shape="image", image=image, imageAspect=1,
                                         fillColor="none", strokeColor="none"))


def _shape(elem, tag, style, transform, vertical, page):
    s, tx, ty = transform

    def length(key, default="0"):
        return s * svg.length(elem.get(key, default))

    def color(key, default):
        rgb = svg.rgb(style.get(key, default), style)
        return "#" + rgb if rgb else "none"

    width = svg.length(style.get("stroke-width", "1"))
    if width < 0:
        raise ValueError("Negative stroke width")
    stroke = color("stroke", "none") if width else "none"
    fill = color("fill", "black") if tag != "line" else "none"
    if tag == "text":
        if stroke != "none":
            raise ValueError("Outlined text is not supported")
        return _label(elem, style, transform, fill, vertical, page)
    paint = dict(strokeColor=stroke, fillColor=fill, strokeWidth=_num(width*s))
    dash = style.get("stroke-dasharray", "none")
    if dash != "none" and stroke != "none":
        lengths = svg.tokens(dash)
        if not lengths or min(lengths) <= 0:
            raise ValueError("Invalid dash pattern")
        paint.update(dashed=1, dashPattern=" ".join(_num(d/width) for d in lengths))
    if tag == "rect":
        x, y, w, h = tx+length("x"), ty+length("y"), length("width"), length("height")
        radius = length("rx", elem.get("ry", "0"))
        if radius < 0 or radius != length("ry", elem.get("rx", "0")) or min(w, h) < 0:
            raise ValueError("Invalid rectangle dimensions or unequal corner radii")
        if radius:
            paint.update(rounded=1, absoluteArcSize=1, arcSize=_num(min(2*radius, w, h)))
        return _Cell((x, y, w, h), dict(shape="rectangle", **paint)) if w and h else None
    if tag in ("circle", "ellipse"):
        x, y = tx+length("cx"), ty+length("cy")
        a, b = (length("r"),)*2 if tag == "circle" else (length("rx"), length("ry"))
        if min(a, b) < 0:
            raise ValueError("Invalid ellipse radii")
        return _Cell((x-a, y-b, 2*a, 2*b), dict(shape="ellipse", **paint)) if a and b else None
    commands = [(op, [(s*x+tx, s*y+ty) for x, y in pts]) for op, pts in svg.commands(elem, tag)]
    points = tuple(pt for _, pts in commands for pt in pts)
    ops = "".join(op for op, _ in commands)
    if re.fullmatch("ML+", ops) and (fill == "none" or len(points) == 2):
        if stroke == "none":
            return None
        return _Cell(_bounds(points), dict(edgeStyle="none", noEdgeStyle=1, rounded=0,
                                           endArrow="none", startArrow="none", **paint), points=points)
    box = _bounds(points)
    triangle = points if ops == "MLLZ" and stroke == "none" else ()
    return _Cell(box, dict(shape=_stencil(commands, box), **paint), triangle=triangle)


def _visit(elem, parent, transform, page, *, root=False, vertical=False):
    tag = elem.tag.removeprefix("{http://www.w3.org/2000/svg}")
    if tag in ("title", "desc", "metadata"):
        return None
    if tag == "image" or (tag == "svg" and not root):
        return _image(elem, tag, transform)
    if tag not in svg.ATTRS:
        raise ValueError(f"Unsupported element {tag!r}")
    style = svg.style_of(elem, tag, parent)
    value = elem.get("transform", "").strip()
    axis = tag == "g" and value.startswith("rotate")
    if axis:
        svg.check_axis_rotation(elem, value, style)
    else:
        transform = svg.transform(transform, value)
    if tag not in ("g", "svg"):
        if len(elem) and tag != "text":
            raise ValueError(f"Nested content in {tag}")
        return _shape(elem, tag, style, transform, vertical, page)
    children = []
    for child in elem:
        item = _visit(child, style, transform, page, vertical=axis)
        if item is None:
            continue
        if children and (item.triangle or item.points):
            previous = children.pop()
            if _arrow(previous, item, children):
                item = previous
            elif not _arrow(item, previous, children):
                children.append(previous)
        children.append(item)
    if not children:
        return None
    bounds = _bounds(p for c in children for p in c.corners())
    return _Cell(bounds, {}, children=tuple(children))


def convert(svg_path, drawio_path):
    """Write a fresh, uncompressed single-page mxfile. Never overwrite a file."""
    dest = Path(drawio_path)
    if dest.exists():
        raise FileExistsError(f"Refusing to overwrite {dest}")
    source, _ = svg.read(svg_path)
    width, height, (x, y, w, h) = svg.viewport(source)
    scale = min(width/w, height/h)
    pw, ph = max(1, round(width/scale)), max(1, round(height/scale))
    scene = _visit(source, {}, (1, (pw-w)/2-x, (ph-h)/2-y), (pw, ph), root=True)
    if not scene:
        raise ValueError("No drawable objects")
    doc = ET.Element("mxfile", host="app.diagrams.net")
    page = ET.SubElement(doc, "diagram", id="figure", name="Figure")
    model = ET.SubElement(page, "mxGraphModel", grid="0", page="1", pageScale="1",
                          pageWidth=_num(pw), pageHeight=_num(ph), background="#ffffff")
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    _write_cells(root, scene.children)
    ET.indent(doc)
    with dest.open("xb") as output:
        ET.ElementTree(doc).write(output, encoding="utf-8")
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg_path", type=Path)
    parser.add_argument("drawio_path", type=Path)
    args = parser.parse_args()
    try:
        print(convert(args.svg_path, args.drawio_path))
    except (ValueError, OSError, DefusedXmlException, ET.ParseError) as exc:
        parser.error(str(exc))
