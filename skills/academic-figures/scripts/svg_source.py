"""Static SVG parsing shared by the PowerPoint and draw.io exporters."""
from math import isfinite
import re

from defusedxml import ElementTree as xml
from PIL import ImageColor

_NUMBER = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[Ee][+-]?\d+)?"
ATTRS = {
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


def _number(value):
    n = float(value)
    if not isfinite(n):
        raise ValueError(f"Non-finite value {value!r}")
    return n


def length(value):
    """Return CSS lengths in user units (96 px/in before viewBox scaling)."""
    match = re.fullmatch(f"({_NUMBER})(px|pt|mm|cm|in)?", value.strip())
    if not match:
        raise ValueError(f"Invalid or unsupported SVG length {value!r}")
    return _number(match[1]) * {None: 1, "px": 1, "pt": 96/72, "mm": 96/25.4,
                                "cm": 96/2.54, "in": 96}[match[2]]


def tokens(value, commands=False):
    pattern = _NUMBER + (r"|[A-Za-z]" if commands else "")
    if re.sub(pattern, "", value).strip(", \t\r\n"):
        raise ValueError(f"Unsupported data near {value[:80]!r}")
    return [s if s.isalpha() else _number(s) for s in re.findall(pattern, value)]


def transform(parent, value):
    s, x, y = parent
    while value.strip():
        match = re.match(r"\s*(translate|scale)\s*\(([^()]*)\)[,\s]*", value)
        if not match:
            raise ValueError(f"Unsupported transform {value!r}")
        args = tokens(match[2])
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


def check_axis_rotation(group, value, style):
    """Only plots.series' one centered label can rotate about its own anchor."""
    match = re.fullmatch(r"rotate\s*\(([^()]*)\)", value)
    if not match or len(group) != 1 or group[0].tag not in (
            "text", "{http://www.w3.org/2000/svg}text"):
        raise ValueError("Unsupported rotation: expected one centered axis label")
    label = group[0]
    attrs = style_of(label, "text", style)
    pivot = [length(label.get(k, "0")) for k in ("x", "y")]
    if (tokens(match[1]) != [-90, *pivot] or label.get("transform")
            or any(length(label.get(k, "0")) for k in ("dx", "dy"))
            or attrs.get("text-anchor") != "middle"
            or attrs.get("dominant-baseline") != "central"):
        raise ValueError("Unsupported rotation: use rotate(-90 x y) centered on the axis label")


def style_of(elem, tag, parent):
    attrs = elem.attrib
    unknown = set(attrs) - set(ATTRS[tag].split()) - _STYLE - {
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


def rgb(value, style):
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
    parts = tokens(data, commands=True)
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


def inline(elem):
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


def commands(elem, tag):
    """Normalize paths, polygons, polylines and lines to absolute SVG commands."""
    def coord(key):
        return length(elem.get(key, "0"))

    if tag == "path":
        return _path(elem.get("d", ""))
    coords = ([coord(k) for k in ("x1", "y1", "x2", "y2")] if tag == "line"
              else tokens(elem.get("points", "")))
    if len(coords) < 4 or len(coords) % 2:
        raise ValueError(f"Invalid {tag} coordinate list")
    commands = [("L" if i else "M", [(coords[i], coords[i+1])])
                for i in range(0, len(coords), 2)]
    if tag == "polygon":
        commands.append(("Z", []))
    return commands


def viewport(root):
    box = tokens(root.get("viewBox", ""))
    if box and (len(box) != 4 or min(box[2:]) <= 0):
        raise ValueError("Expected viewBox='minX minY positiveWidth positiveHeight'")
    if root.get("preserveAspectRatio", "xMidYMid meet") not in ("xMidYMid", "xMidYMid meet"):
        raise ValueError("Use the default preserveAspectRatio")
    width = length(root.get("width", str(box[2]) if box else "0"))
    height = length(root.get("height", str(box[3]) if box else "0"))
    x, y, w, h = box or (0, 0, width, height)
    if min(width, height) <= 0:
        raise ValueError("Expected a positive SVG viewport")
    return width, height, (x, y, w, h)


def read(svg_path):
    root = xml.parse(svg_path, forbid_dtd=True).getroot()
    prefix = "{http://www.w3.org/2000/svg}"
    if root.tag not in ("svg", prefix + "svg"):
        raise ValueError("Expected an SVG root")
    ids = [e.get("id") for e in root.iter() if "id" in e.attrib]
    reserved = set(ids)
    if len(reserved) != len(ids) or any(not i.strip() for i in ids):
        raise ValueError("Missing or duplicate SVG id")
    return root, reserved
