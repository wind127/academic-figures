"""Editable PPTX primitives at print size. Importing this module writes nothing."""
from io import BytesIO
from math import isfinite
from pathlib import Path
from zipfile import ZipFile

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Mm, Pt


def _rgb(value):
    code = value.removeprefix("#")
    if len(code) != 6 or any(c not in "0123456789ABCDEFabcdef" for c in code):
        raise ValueError(f"Expected six-digit RGB, got {value!r}")
    return RGBColor.from_string(code.upper())


def _write_new(path, data):
    dest = Path(path)
    if dest.suffix.lower() != ".pptx":
        raise ValueError("Expected .pptx")
    with dest.open("xb") as stream:
        stream.write(data)
    return dest


def _line(shape, color, width, dashed):
    shape.shadow.inherit = False
    if color is None:
        shape.line.fill.background()
        return
    if not isfinite(width) or width <= 0:
        raise ValueError("Line width must be positive")
    shape.line.color.rgb = _rgb(color)
    shape.line.width = Pt(width)
    if dashed:
        shape.line.dash_style = MSO_LINE_DASH_STYLE.DASH


class Canvas:
    """One new slide. Positions and dimensions in mm, strokes and type in pt."""

    def __init__(self, width_mm, height_mm, *, latin="Arial", east_asian="Microsoft YaHei"):
        self.deck = Presentation()
        self.deck.slide_width = Mm(width_mm)
        self.deck.slide_height = Mm(height_mm)
        self.slide = self.deck.slides.add_slide(self.deck.slide_layouts[6])
        fill = self.slide.background.fill
        fill.solid()
        fill.fore_color.rgb = _rgb("FFFFFF")
        self.width, self.height = width_mm, height_mm
        self.latin, self.east_asian = latin, east_asian
        self.objects = {}

    def _point(self, x, y):
        if not (0 <= x <= self.width and 0 <= y <= self.height):
            raise ValueError(f"Outside slide: {(x, y)}")
        return Mm(x), Mm(y)

    def _box(self, x, y, w, h):
        self._point(x + w, y + h)
        if w <= 0 or h <= 0:
            raise ValueError("Expected positive dimensions")
        return *self._point(x, y), Mm(w), Mm(h)

    def _add(self, name, create, *args):
        if not isinstance(name, str) or not name.strip() or name in self.objects:
            raise ValueError(f"Missing or duplicate object name: {name!r}")
        obj = create(*args)
        obj.name = name
        self.objects[name] = obj
        return obj

    def shape(self, name, x, y, w, h, *, kind=MSO_SHAPE.RECTANGLE, fill="FFFFFF",
              stroke="000000", width=0.6, dashed=False):
        obj = self._add(name, self.slide.shapes.add_shape, kind, *self._box(x, y, w, h))
        if fill is None:
            obj.fill.background()
        else:
            obj.fill.solid()
            obj.fill.fore_color.rgb = _rgb(fill)
        _line(obj, stroke, width, dashed)
        return obj

    def text(self, name, x, y, w, h, value, *, size=8, bold=False, italic=False,
             font=None, align=PP_ALIGN.CENTER, color="000000"):
        obj = self._add(name, self.slide.shapes.add_textbox, *self._box(x, y, w, h))
        frame = obj.text_frame
        frame.auto_size = MSO_AUTO_SIZE.NONE
        frame.word_wrap = False
        frame.margin_left = frame.margin_right = 0
        frame.margin_top = frame.margin_bottom = 0
        frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        frame.text = str(value)
        for p in frame.paragraphs:
            p.alignment = align
            p.space_before = p.space_after = Pt(0)
            for run in p.runs:
                f = run.font
                f.name, f.size, f.bold, f.italic = font or self.latin, Pt(size), bold, italic
                f.color.rgb = _rgb(color)
                ea = OxmlElement("a:ea")
                ea.set("typeface", self.east_asian)
                run._r.get_or_add_rPr().append(ea)
        return obj

    def panel(self, name, x, y, w, h, title, *, fill="F5F8EE", header=7, pad=1.5, size=9):
        """Group a backdrop, title and white inset. Return the usable inset box."""
        inner = (x + pad, y + header, w - 2 * pad, h - header - pad)
        if pad <= 0 or header <= 0:
            raise ValueError("Expected positive header and padding")
        self._box(*inner)
        parts = [
            self.shape(name + ".outer", x, y, w, h, fill=fill, dashed=True),
            self.text(name + ".title", x, y, w, header, title, size=size, bold=True),
            self.shape(name + ".inner", *inner, kind=MSO_SHAPE.ROUNDED_RECTANGLE, stroke=None),
        ]
        parts[-1].adjustments[0] = min(0.15, pad / min(inner[2:]))
        self._add(name, self.slide.shapes.add_group_shape, parts)
        return inner

    def matrix(self, name, x, y, cell, colors, *, stroke="000000", width=0.4):
        rows = [list(row) for row in colors]
        if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
            raise ValueError("Expected a nonempty rectangular color array")
        self._box(x, y, cell * len(rows[0]), cell * len(rows))
        cells = [
            self.shape(f"{name}.{i}.{j}", x + j * cell, y + i * cell, cell, cell,
                       fill=color, stroke=stroke, width=width)
            for i, row in enumerate(rows) for j, color in enumerate(row)
        ]
        return self._add(name, self.slide.shapes.add_group_shape, cells)

    def arrow(self, name, points, *, color="000000", width=0.7, dashed=False, head=True):
        """Use ordered free endpoints. Place the arrowhead only on the last segment."""
        pts = [self._point(*p) for p in points]
        if len(pts) < 2 or any(a == b for a, b in zip(pts, pts[1:])):
            raise ValueError("Expected at least one segment and no zero-length segments")
        lines = []
        for i, (start, end) in enumerate(zip(pts, pts[1:])):
            key = name if len(pts) == 2 else f"{name}.{i}"
            line = self._add(key, self.slide.shapes.add_connector, MSO_CONNECTOR.STRAIGHT,
                             *start, *end)
            _line(line, color, width, dashed)
            lines.append(line)
        if head:
            tip = OxmlElement("a:tailEnd")
            tip.set("type", "triangle")
            lines[-1]._element.spPr.get_or_add_ln().append(tip)
        if len(lines) == 1:
            return lines[0]
        return self._add(name, self.slide.shapes.add_group_shape, lines)

    def save(self, path):
        # Some readers apply the theme shadow even with an empty effect list.
        # This Canvas creates a new flat illustration, never a user's existing deck.
        for ref in self.slide.element.xpath(".//p:style/a:effectRef"):
            ref.set("idx", "0")
        data = BytesIO()
        self.deck.save(data)
        return _write_new(path, data.getvalue())


def recolor_copy(source, output, page, object_id, expected, replacement):
    """Edit one direct solid RGB shape fill in a trusted unsigned .pptx copy."""
    if Path(source).suffix.lower() != ".pptx":
        raise ValueError("Expected .pptx source")
    data = BytesIO(Path(source).read_bytes())
    deck = Presentation(data)
    # Access by relationship before deck.slides can rename parts by display order.
    ids = deck._element.sldIdLst
    if type(page) is not int or ids is None or not 1 <= page <= len(ids):
        raise ValueError("Expected an existing one-based page number")
    slide = deck.part.related_slide(ids[page - 1].rId)
    target = str(slide.part.partname).lstrip("/")
    matches = [n for n in slide.element.xpath(".//p:cNvPr") if n.get("id") == str(object_id)]
    if len(matches) != 1:
        raise ValueError("Missing or ambiguous shape ID")
    shape = matches[0].getparent().getparent()
    colors = shape.xpath("self::p:sp/p:spPr/a:solidFill/a:srgbClr")
    if len(colors) != 1 or len(colors[0]) or colors[0].get("val", "").upper() != str(_rgb(expected)):
        raise ValueError("Expected an explicit, unmodified, matching RGB shape fill")
    colors[0].set("val", str(_rgb(replacement)))
    out = BytesIO()
    with ZipFile(data) as src, ZipFile(out, "w") as dst:
        names = src.namelist()
        if target not in names or len(names) != len(set(names)) or any(
            n.lower().startswith("_xmlsignatures/") for n in names
        ):
            raise ValueError("Unsupported or signed package")
        dst.comment = src.comment
        for part in src.infolist():
            dst.writestr(part, slide.part.blob if part.filename == target else src.read(part))
    return _write_new(output, out.getvalue())
