"""Find possible layout rules in AF method drawings. Never edit an SVG.

Only standalone strokes between two sets of content are candidates. Use
viewBox units throughout, including inside translated and scaled groups.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
from statistics import median

from defusedxml import ElementTree as xml

if __package__:
    from .editable import _length, _path, _tokens, _transform
else:
    from editable import _length, _path, _tokens, _transform


def _tag(node):
    return node.tag.rsplit("}", 1)[-1]


def _points(tag, a):
    if tag == "line":
        return [(_length(a.get("x"+i, "0")), _length(a.get("y"+i, "0"))) for i in "12"]
    if tag == "path":
        ops = _path(a["d"])
        if any(op != "L" for op, pts in ops[1:] if op != "Z"):
            return []
        return [p for op, pts in ops for p in pts]
    values = _tokens(a["points"])
    return list(zip(values[::2], values[1::2]))


def _scene(root):
    strokes, boxes, labels, heads, frames = [], [], [], [], []

    def visit(el, matrix, inherited):
        tag = _tag(el)
        a = dict(el.attrib)
        for prop in a.get("style", "").split(";"):
            key, sep, value = prop.partition(":")
            if sep:
                a[key.strip()] = value.strip()
        if (tag in {"metadata", "defs", "marker", "clipPath", "symbol", "mask"}
                or a.get("display") == "none" or a.get("visibility") in ("hidden", "collapse")
                or float(a.get("opacity", 1)) <= 0):
            return
        # Plot metadata is a direct child of the plot group. Its siblings
        # outside that group still need the same checks as any other drawing.
        if tag == "g" and ("data-af-entity" in a or "data-af-chart" in a or any(
                _tag(c) == "metadata" and "data-af-chart" in c.attrib for c in el)):
            return
        style = inherited | {k: a[k] for k in (
            "stroke", "stroke-width", "stroke-opacity", "fill", "fill-opacity",
            "font-size", "marker", "marker-start", "marker-end", "marker-mid") if k in a}
        # plots.series can rotate the y title about its own anchor.
        if (tag == "g" and len(el) == 1 and _tag(el[0]) == "text"
                and a.get("transform", "").startswith("rotate(")):
            return
        s, dx, dy = _transform(matrix, a.get("transform", ""))
        if tag in ("svg", "g"):
            for child in el:
                visit(child, (s, dx, dy), style)
            return

        def size(key):
            return s * _length(a.get(key, "0"))

        def visible(key, default):
            return (style.get(key, default).lower() not in ("none", "transparent")
                    and float(style.get(key+"-opacity", 1)) > 0)

        fill = visible("fill", "black")
        pen = s * _length(style.get("stroke-width", "1")) if visible("stroke", "none") else 0
        if not (fill or pen > 0):
            return
        if tag == "text":
            if "".join(el.itertext()).strip():
                math = any(t.get("data-af-kind") in ("math", "v", "sub", "sup")
                           for t in el.iter())
                labels.append((dx+size("x"), dy+size("y"),
                               s*_length(style.get("font-size", "16")), math))
            return
        if tag in ("circle", "ellipse"):
            x, y = dx+size("cx"), dy+size("cy")
            rx, ry = (size("r"),)*2 if tag == "circle" else (size("rx"), size("ry"))
            boxes.append((x-rx, y-ry, x+rx, y+ry))
            return
        if tag == "rect":
            x, y, w, h = dx+size("x"), dy+size("y"), size("width"), size("height")
            if min(w, h) <= 0:
                return
            if max(w, h) < 30*min(w, h):
                boxes.append((x, y, x+w, y+h))
                if pen > 0:
                    frames.append(boxes[-1])
                return
            # Some writers draw a hairline as a narrow, solid rectangle.
            pen += min(w, h)
            points = ([(x, y+h/2), (x+w, y+h/2)] if w > h
                      else [(x+w/2, y), (x+w/2, y+h)])
        elif tag in ("line", "polyline", "polygon", "path"):
            points = [(dx+s*x, dy+s*y) for x, y in _points(tag, a)]
            if len(points) < 2:
                return
            if len(points) == 3 and fill and tag != "line":
                xs, ys = zip(*points)
                if min(max(xs)-min(xs), max(ys)-min(ys)) > 0:
                    heads.append((min(xs), min(ys), max(xs), max(ys)))
                    return
            if tag == "polygon" or pen <= 0:
                return
        else:
            return
        if any(v != "none" for k, v in style.items() if k.startswith("marker")):
            return
        for k in (0, 1):  # 0 along x, 1 along y
            lo, hi = min(p[k] for p in points), max(p[k] for p in points)
            cross = [p[1-k] for p in points]
            if hi > lo and max(cross)-min(cross) <= .01:
                strokes.append((k, lo, hi, cross[0], pen))
                return

    visit(root, (1, 0, 0), {})
    return strokes, boxes, labels, heads, frames


def _project(box, k):
    return box[k], box[k+2], box[1-k], box[3-k]


def _cell_grid(strokes, labels, k, lo, hi, c, d, tol):
    # A stroked rectangle can supply both edges of a table. Require regular
    # full-width cuts and occupied cells, not just a line inside a frame.
    cuts = sorted({y for axis, a, b, y, width in strokes
                   if axis == k and abs(a-lo) <= tol and abs(b-hi) <= tol and c+tol < y < d-tol})
    if len(cuts) < 2:
        return False
    pitch = (d-c)/(len(cuts)+1)
    return all(abs(v-u-pitch) <= tol and any(
        lo <= p[k] <= hi and u < p[1-k] < v for p in labels)
        for u, v in zip([c, *cuts], [*cuts, d]))


def _candidate(stroke, scene, dims, em):
    strokes, boxes, labels, heads, frames = scene
    k, lo, hi, y, pen = stroke
    span, depth = dims[k], dims[1-k]
    length = hi-lo
    if length < 4*em or pen > .25*em or length < 24*pen:
        return False
    tol = max(pen, .08*em)
    for head in heads:
        a, b, c, d = _project(head, k)
        if c-tol <= y <= d+tol and any(a-tol <= x <= b+tol for x in (lo, hi)):
            return False
    # Joined elbows, tick marks, grids and outlines. A lone through-crossing
    # does not turn a pair of intersecting layout rules into a data plot.
    ticks = set()
    for axis, a, b, x, width in strokes:
        if axis == k or not (lo-tol <= x <= hi+tol and a-tol <= y <= b+tol):
            continue
        if min(abs(x-lo), abs(x-hi)) <= tol or min(abs(y-a), abs(y-b)) <= tol:
            return False
        ticks.add(x)
        if len(ticks) >= 2:
            return False

    support = set()
    sides = set()
    for box in boxes:
        a, b, c, d = _project(box, k)
        if c-tol <= y <= d+tol:
            if a-tol <= lo and hi <= b+tol:
                if min(abs(y-c), abs(y-d)) <= tol:
                    return False  # coincident frame edge
                span, depth = min(span, b-a), min(depth, d-c)
                if (abs(a-lo) <= tol and abs(b-hi) <= tol and box in frames
                        and _cell_grid(strokes, labels, k, lo, hi, c, d, tol)):
                    return False
            if abs(b-lo) <= tol:
                support.add(0)
            if abs(a-hi) <= tol:
                support.add(1)
        # Substantial objects on either side can delineate groups even if
        # there is no nearby text. A surrounding panel supplies neither side.
        if min(b, hi)-max(a, lo) >= em and d-c >= em:
            if 0 < c-y <= 6*em:
                sides.add(1)
            if 0 < y-d <= 6*em:
                sides.add(-1)
    if len(support) == 2 or length < min(.48*span, 8*em):
        return False
    # Inset lines occupying only a small part of a scene often mark
    # features of the object. End labels alone are weak evidence of grouping.
    inset = length < .48*span
    if inset:
        sides.clear()
    margin = .18*length if inset else -em
    # Branch labels can sit far from the centre of a tall vertical rule.
    reach = max(8*em, .35*depth) if length >= .75*span else 8*em
    math_sides = set()
    for p in labels:
        distance = p[1-k]-y
        if (k == 0 and p[3] and abs(p[0]-(lo+hi)/2) <= .5*em
                and .3*em < abs(distance) <= 1.6*em):
            math_sides.add(1 if distance > 0 else -1)
        if lo+margin <= p[k] <= hi-margin and .3*em < abs(distance) <= reach:
            sides.add(1 if distance > 0 else -1)
    return len(sides) == 2 and len(math_sides) != 2


def inspect_root(root):
    _, _, w, h = _tokens(root.get("viewBox", ""))
    scene = _scene(root)
    strokes, _, labels, _, _ = scene
    em = median([p[2] for p in labels if p[2] > 0] or [min(w, h)/30])
    rows = []
    for i, stroke in enumerate(strokes):
        k, lo, hi, y, pen = stroke
        if _candidate(stroke, scene, (w, h), em):
            coords = [lo, y, hi, y] if not k else [y, lo, y, hi]
            key = hashlib.sha256(repr((i, stroke)).encode()).hexdigest()[:12]
            rows.append(dict(id="rule-"+key, orientation=("horizontal", "vertical")[k],
                             endpoints=[round(n, 3) for n in coords], width=round(pen, 3)))
    return rows


def inspect_svg(path):
    return inspect_root(xml.parse(Path(path), forbid_dtd=True).getroot())


def verify(rows, reasons):
    """A general visual exception cannot waive individual line decisions."""
    expected = {r["id"] for r in rows}
    if not isinstance(reasons, dict) or set(reasons) != expected:
        raise ValueError("Remove decorative rules and render again, or give divider_reasons "
                         "for exactly the retained semantic lines: " + ", ".join(sorted(expected)))
    for key, reason in reasons.items():
        if (not isinstance(reason, str) or len(re.findall(r"[^\W_]", reason)) < 6
                or re.fullmatch(r"(?:approved|semantic|keep this|no change|for (?:visual )?(?:spacing|decoration|layout)|"
                                r"(?:仅|只是|只)?(?:用于|为了)?(?:视觉|排版|装饰性?)?(?:分隔|分割|美观|装饰)(?:线|作用)?)",
                                reason.strip().strip("。.!！"), re.I)):
            raise ValueError(f"Explain what {key} encodes in divider_reasons")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("svg", type=Path)
    print(json.dumps(inspect_svg(ap.parse_args().svg), indent=2))
