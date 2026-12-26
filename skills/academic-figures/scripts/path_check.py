"""Check explicitly declared directed handoffs against the generated SVG.

Nodes are viewBox [x, y, width, height], [cx, cy, radius] or SVG ids.
Trace contiguous arrow() and AF.route() strokes and their actual triangle.
This does not infer dependencies, inspect hidden overlaps or resolve shared
trunks. Review those visually. Inputs are data, only explicit Path objects
are read from disk.
"""
import argparse
import json
from math import dist, hypot, isfinite
from pathlib import Path

from defusedxml import ElementTree as xml

if __package__:
    from .editable import _path, _transform
else:
    from editable import _path, _transform


def _tag(el):
    return el.tag.rsplit("}", 1)[-1]


def _distance(shape, point):
    """Signed distance from a rectangle or circle, negative inside."""
    x, y = point
    if len(shape) == 3:
        return hypot(x - shape[0], y - shape[1]) - shape[2]
    a, b, w, h = shape
    dx, dy = max(a-x, x-a-w), max(b-y, y-b-h)
    return hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0)


def _port(shape, p, q, tol):
    # Moving away from the port along the shaft should leave the node.
    d = _distance(shape, p)
    if abs(d) > tol or dist(p, q) < 1e-7:
        return False
    t = min(1.0, 0.1 / dist(p, q))
    return _distance(shape, (p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1]))) > d + 1e-8


def _tip(el, start, end, color):
    if _tag(el) != "path" or el.get("fill") != color or el.get("transform"):
        return None
    commands = _path(el.get("d", ""))
    if [c[0] for c in commands] != ["M", "L", "L", "Z"]:
        return None
    # vector.js and structure.js both terminate the shaft 80% behind the
    # point, measured from tip to base. Reject detached and reversed heads.
    tip, a, b = [cmd[1][0] for cmd in commands[:3]]
    base = tuple((u+v)/2 for u, v in zip(a, b))
    if dist(a, b) < 1e-6 or dist(end, [(u+4*v)/5 for u, v in zip(tip, base)]) > 1e-4:
        return None
    if abs(dist(start, tip) - dist(start, end) - dist(end, tip)) > 1e-4:
        return None
    return tip


def _envelope(shapes):
    if len(shapes) == 1:
        return shapes[0]
    boxes = [s if len(s) == 4 else (s[0]-s[2], s[1]-s[2], 2*s[2], 2*s[2]) for s in shapes]
    x, y = (min(b[i] for b in boxes) for i in (0, 1))
    return x, y, max(b[0]+b[2] for b in boxes)-x, max(b[1]+b[3] for b in boxes)-y


def _scan(root):
    shapes, arrows = {}, []

    def walk(el, parent):
        if (el.get("display") == "none" or el.get("visibility") == "hidden"
                or float(el.get("opacity", 1)) <= 0):
            return []
        tag = _tag(el)
        if tag not in ("svg", "g", "rect", "circle"):
            return []
        if tag == "g" and all(_tag(child) == "text" for child in el):
            return []
        s, dx, dy = _transform(parent, el.get("transform", ""))

        def point(x, y):
            return dx+s*x, dy+s*y

        def n(key):
            return float(el.get(key, 0))

        bounds = []
        if tag == "rect":
            bounds.append((*point(n("x"), n("y")), s*n("width"), s*n("height")))
        elif tag == "circle":
            bounds.append((*point(n("cx"), n("cy")), s*n("r")))
        chain, color = [], None
        for child in el:
            if (child.get("display") == "none" or child.get("visibility") == "hidden"
                    or float(child.get("opacity", 1)) <= 0):
                chain = []
                continue
            if _tag(child) == "line" and not child.get("transform"):
                ink = child.get("stroke", "none")
                if ink in ("none", "transparent") or float(child.get("stroke-width", 1)) <= 0:
                    chain = []
                    continue
                a, b = [(float(child.get("x"+i, 0)), float(child.get("y"+i, 0))) for i in "12"]
                if not chain or color != ink or dist(chain[-1], a) > 1e-5:
                    chain = [a]
                chain.append(b)
                color = ink
                continue
            if chain:
                tip = _tip(child, chain[-2], chain[-1], color)
                if tip is not None:
                    arrows.append((point(*chain[0]), point(*chain[1]), point(*chain[-2]), point(*tip)))
                chain = []
            bounds.extend(walk(child, (s, dx, dy)))
        if bounds and el.get("id"):
            name = el.get("id")
            if name in shapes:
                raise ValueError("duplicate node id " + name)
            shapes[name] = _envelope(bounds)
        return bounds

    walk(root, (1, 0, 0))
    return shapes, arrows


def _match(spec, root, result):
    nodes, edges = spec["nodes"], spec["edges"]
    if not isinstance(nodes, dict) or not isinstance(edges, list) or not 1 <= len(edges) <= 128:
        raise ValueError("expected named nodes and 1..128 directed edges")
    width = float(root.get("viewBox", "0 0 800 400").replace(",", " ").split()[2])
    tol = float(spec.get("tolerance", min(10, max(2, width * .005))))
    if not isfinite(tol) or tol < 0:
        raise ValueError("invalid tolerance")
    shapes, arrows = _scan(root)
    geometry = {}
    for name, value in nodes.items():
        shape = shapes[value] if isinstance(value, str) else value
        if (not isinstance(shape, (list, tuple)) or len(shape) not in (3, 4)
                or any(type(v) not in (int, float) or not isfinite(v) for v in shape)
                or min(shape[2:]) <= 0):
            raise ValueError("invalid node " + str(name))
        geometry[name] = tuple(shape)

    def candidates(src, dst):
        # Identical or overpainted tips count as one incoming port.
        return {tuple(round(v, 4) for v in tip) for a, b, z, tip in arrows
                if _port(src, a, b, tol) and _port(dst, tip, z, tol)}

    # One incoming arrow may fit overlapping source bounds. Reserve a
    # distinct port per handoff, independent of declaration order.
    owner, options, seen = {}, {}, set()

    def reserve(key, visited):
        for tip in options[key]:
            if tip not in visited:
                visited.add(tip)
                if tip not in owner or reserve(owner[tip], visited):
                    owner[tip] = key
                    return True
        return False

    for index, edge in enumerate(edges):
        if not isinstance(edge, list) or len(edge) != 2 or not all(isinstance(v, str) for v in edge):
            raise ValueError("each edge needs two node names")
        a, b = edge
        src, dst = geometry[a], geometry[b]
        result["checked"] += 1
        label = f"{a} -> {b}"
        if (src, dst) in seen:
            result["issues"].append("duplicate handoff " + label)
            continue
        seen.add((src, dst))
        options[index] = candidates(src, dst)
        if not options[index]:
            reason = "reversed" if candidates(dst, src) else "missing"
            result["issues"].append(f"{reason} arrow {label}")
        elif not reserve(index, set()):
            result["issues"].append("reused arrow tip " + label)


def check(svg, manifest=None):
    """Return advisory geometry findings. Strings are SVG / JSON, not filenames."""
    result = dict(status="skipped", checked=0, issues=[])
    if manifest is None:
        return result
    try:
        if isinstance(manifest, Path):
            manifest = manifest.read_bytes()
        if isinstance(manifest, (str, bytes)):
            manifest = json.loads(manifest)
        if isinstance(svg, Path):
            svg = svg.read_bytes()
        root = xml.fromstring(svg, forbid_dtd=True)
        _match(manifest, root, result)
    except (KeyError, IndexError, ValueError, TypeError, OverflowError,
            OSError, xml.ParseError, RecursionError) as exc:
        result["issues"].append(f"invalid handoff check: {exc}"[:180])
    result["status"] = "fail" if result["issues"] else "pass"
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg", type=Path)
    parser.add_argument("manifest", nargs="?", type=Path)
    args = parser.parse_args()
    report = check(args.svg, args.manifest)
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(int(report["status"] == "fail"))
