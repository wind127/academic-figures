"""Review new AF method figures in viewBox space before the human reading pass.

Scope: plain vector.js shapes and translations / positive uniform scales. Only
unambiguous multi-column framing defects block. Readability signals are prompts
to look at the preview, not a score and not proof of a semantic error.
"""
import json
import re
from collections import Counter, defaultdict
from math import isfinite
from pathlib import Path

from defusedxml import ElementTree as xml
from defusedxml.common import DefusedXmlException

if __package__:
    from . import dividers
    from .editable import _transform
    from .path_check import _scan
else:
    import dividers
    from editable import _transform
    from path_check import _scan


# AF.panel's paper tints and the additional pale blue allowed in profiles.md.
TINTS = {"#F5F8EE", "#FBE5D6", "#F8F2FE", "#E9F4FC", "#C4E9EE", "#FFF3F1", "#F7FAFC"}
WHITE = {"WHITE", "#FFF", "#FFFFFF"}
CLEAR = {"NONE", "TRANSPARENT"}


def _tag(el):
    return el.tag.rsplit("}", 1)[-1]


def _dashed(el):
    color = el.get("stroke", "none").lower()
    if color != "black":
        if not re.fullmatch(r"#[0-9a-f]{3}(?:[0-9a-f]{3})?", color):
            return False
        if len(color) == 4:
            color = "#" + "".join(c * 2 for c in color[1:])
        if max(bytes.fromhex(color[1:])) > 112:
            return False
    dash = el.get("stroke-dasharray", "none").replace(",", " ").split()
    return (dash and dash != ["none"] and float(el.get("stroke-width", 1)) > 0
            and all(0 < float(v) < 30 for v in dash))


def _segment(a, b):
    return tuple(sorted(tuple(round(k, 2) for k in point) for point in (a, b)))


def _geometry(root):
    """Collect consistently positioned marks, skipping hidden or unsupported subtrees."""
    boxes, labels, strokes = [], [], set()
    group_texts, echoes = Counter(), defaultdict(set)
    skipped = 0

    def visit(el, transform, groups=()):
        nonlocal skipped
        if (el.get("display") == "none" or el.get("visibility") == "hidden"
                or float(el.get("opacity", 1)) <= 0):
            return
        try:
            scale, dx, dy = _transform(transform, el.get("transform", ""))
        except ValueError:
            skipped += 1
            return
        tag = _tag(el)
        if tag in ("svg", "g"):
            if tag == "g":
                groups += (el,)
                key = el.get("data-af-entity")
                if key:
                    # A changed label on the same kind of glyph can be intentional.
                    # Check only compound glyphs; an ordinary colored token is fine.
                    marks = tuple((_tag(n), n.get("fill"), n.get("stroke"))
                                  for n in el if _tag(n) in ("rect", "circle"))
                    text = "".join(el.itertext()).strip()
                    if len(marks) >= 4 and text:
                        echoes[key, marks].add(text)
            for child in el:
                visit(child, (scale, dx, dy), groups)
        elif tag == "text":
            labels.append((el, dx + scale*float(el.get("x", 0)), dy + scale*float(el.get("y", 0))))
            group_texts.update(groups)
        elif tag == "rect":
            x, y = dx + scale*float(el.get("x", 0)), dy + scale*float(el.get("y", 0))
            w, h = scale*float(el.get("width", 0)), scale*float(el.get("height", 0))
            boxes.append((el, x, y, w, h))
            if _dashed(el) and not float(el.get("rx", 0)) and not float(el.get("ry", 0)):
                strokes.update(_sides(x, y, w, h))
        elif tag == "line" and _dashed(el):
            strokes.add(_segment(*[(dx + scale*float(el.get("x"+i, 0)),
                                   dy + scale*float(el.get("y"+i, 0))) for i in "12"]))

    visit(root, (1, 0, 0))
    return boxes, labels, group_texts, echoes, skipped, strokes


def _sides(x, y, w, h):
    corners = [(x, y), (x+w, y), (x+w, y+h), (x, y+h)]
    return {_segment(a, b) for a, b in zip(corners, corners[1:]+corners[:1])}


def _fill(el):
    return el.get("fill", "none").upper()


def _columns(boxes, labels, width, height):
    """Require large tinted upright frames, inset white bodies and nearby titles.

    A timeline with a shared state strip, a row of small cards or a scene split
    only by whitespace has no obligation to masquerade as an AF.panel layout.
    """
    panels = []
    for box in boxes:
        el, x, y, w, h = box
        if not (.12*width < w < .85*width and h > .62*height and _fill(el) not in CLEAR | WHITE):
            continue
        body = next((b for child, a, b, u, v in boxes if
                    _fill(child) in WHITE and 0 < a-x < .12*w and .8*w < u < w
                    and 0 < x+w-a-u < .12*w and 0 < b-y < .29*h
                    and v > .63*h and -.01 <= y+h-b-v < .12*h), None)
        if body is None:
            continue
        if any(x <= cx <= x+w and y < cy < body and
               (t.get("data-af-role") == "panel" or re.match(r"^\s*[(（][a-zA-Z0-9][)）]", "".join(t.itertext())))
               for t, cx, cy in labels):
            panels.append(box)
    return sorted([box for box in panels if any(
        abs(box[2]-b) < .05*height and (box[1]+box[3] <= a or a+u <= box[1])
        for _, a, b, u, _ in panels)], key=lambda box: box[1])


def _review(root, result):
    stats, issues, warnings = result["stats"], result["issues"], result["warnings"]
    _, _, width, height = map(float, root.get("viewBox", "").replace(",", " ").split())
    if not all(isfinite(n) and n > 0 for n in (width, height)):
        raise ValueError("expected a finite positive viewBox")
    result["dividers"] = dividers.inspect_root(root)
    stats["possible_dividers"] = len(result["dividers"])
    if result["dividers"]:
        warnings.append("Check dividers by ID. Remove decorative rules and redraw. "
                        "For semantic lines record divider_reasons before finish.")
    boxes, labels, counts, echoes, skipped, strokes = _geometry(root)
    columns = _columns(boxes, labels, width, height)
    titles = [t for t, _, _ in labels if t.get("data-af-role") == "panel"]
    stats.update(columns=len(columns), labels=len(labels), title_roles=len(titles), skipped=skipped)
    if skipped:
        warnings.append(f"Inspect {skipped} transformed region(s) manually.")
    for index, (el, x, y, w, h) in enumerate(columns, 1):
        missing = []
        if _fill(el) not in TINTS:
            missing.append("paper tint")
        if not _sides(x, y, w, h) <= strokes:
            missing.append("four dark dashed sides")
        if missing:
            # Legacy sources can have their own typography and tints.
            sink = issues if titles else warnings
            sink.append(f"Column {index} needs " + " and ".join(missing) + ". Use AF.panel or document the exception.")
    if columns and len(titles) > len(columns) + 2:
        warnings.append(f"{len(titles)} panel labels for {len(columns)} columns. Check module and note sizes, including math.")
    dense = [(el.get("id", "unnamed"), n) for el, n in counts.items()
             if n >= max(16, .4*len(labels)) and n < .9*len(labels)]
    if dense:
        name, n = min(dense, key=lambda item: item[1])
        warnings.append(f"{name[:64]} holds {n}/{len(labels)} labels. Can a visible change replace the lookup?")
    for key in sorted({key for (key, shape), text in echoes.items() if len(text) >= 3})[:3]:
        warnings.append(f"{key[:64]} repeats the same mark and color sequence under different labels. Check the change visually.")

    shapes, arrows = _scan(root)
    metadata = [el.attrib["data-af-paths"] for el in root
                if _tag(el) == "metadata" and "data-af-paths" in el.attrib]
    spec = json.loads(metadata[0]) if metadata else {"nodes": {}, "edges": []}
    edges = spec["edges"]
    stats.update(arrows=len(arrows), declared_edges=len(edges))
    if arrows and not edges:
        warnings.append("No declared handoffs. Trace each decision input and output. Use AF.checkPaths for direct arrows.")
    if not columns:
        return
    directions = []
    for _, x, y, w, h in columns:
        vertical = [b[1]-a[1] for a, _, _, b in arrows
                    if x <= a[0] <= x+w and x <= b[0] <= x+w
                    and abs(b[1]-a[1]) > abs(b[0]-a[0])]
        net = sum(1 if n > 0 else -1 for n in vertical)
        directions.append("down" if net > 0 else "up" if net < 0 else "mixed")
    stats["column_directions"] = directions
    clear = [d for d in directions if d != "mixed"]
    if sum(a != b for a, b in zip(clear, clear[1:])) >= 2:
        warnings.append("Column directions reverse twice or more. Trace the main flow across column boundaries.")
    covered = set()
    for edge in edges:
        for key in edge:
            box = spec["nodes"][key]
            if isinstance(box, str):
                box = shapes[box]
            cx = box[0] if len(box) == 3 else box[0] + box[2]/2
            covered.update(i for i, (_, x, _, w, _) in enumerate(columns) if x <= cx <= x+w)
    stats["columns_with_endpoints"] = len(covered)
    if edges and len(covered) < len(columns):
        warnings.append(f"Declared endpoints touch {len(covered)}/{len(columns)} columns. Trace the remaining handoffs.")


def inspect_svg(svg_path):
    """Inspect one local SVG file. Issues require repair or an explicit exception."""
    report = {"issues": [], "warnings": [], "stats": {}}
    try:
        _review(xml.parse(Path(svg_path), forbid_dtd=True).getroot(), report)
    except (OSError, KeyError, TypeError, ValueError, IndexError, OverflowError,
            DefusedXmlException, xml.ParseError, RecursionError) as exc:
        report["issues"].append(f"Cannot verify SVG geometry ({type(exc).__name__}). Inspect the source.")
    return report
