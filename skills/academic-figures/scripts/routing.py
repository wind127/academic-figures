"""Inspect declared connector paths in group-local coordinates, without rerouting.

Only arrow() and AF routes retain their identity. Raw strokes, obstacles, visual
crossings and transformed distances still need a rendered-page review.
"""
from math import hypot, isfinite


def _bends(points):
    """Ignore collinear subdivisions but keep reversals, including diagonal ones."""
    turns, issues = [], {}
    for a, b, c in zip(points, points[1:], points[2:]):
        x, y = b[0] - a[0], b[1] - a[1]
        u, v = c[0] - b[0], c[1] - b[1]
        eps = 1e-6 * hypot(x, y) * hypot(u, v)
        dot = x*u + y*v
        if abs(x*v - y*u) <= eps:
            if dot >= 0:
                continue
            issues.setdefault("backtrack", b)
        elif abs(dot) > eps:
            issues.setdefault("non-orthogonal", b)
        turns.append(b)
    start, end = points[0], points[-1]
    if len(turns) >= 2 and any(abs(a-b) < 1e-6 for a, b in zip(start, end)):
        issues["same-axis-detour"] = turns[0]
    if len(turns) > 2:
        issues["many-bends"] = turns[2]
    return len(turns), issues


def inspect_routes(meta):
    """Return advisory findings for mapping.json. Path indices start at 1."""
    paths = meta.get("routes") or []
    coverage = "primitives-only" if paths else ("none-recorded" if "routes" in meta else "missing")
    out = dict(coverage=coverage, total=len(paths), arrows=0, straight=0, bent=0,
               warnings=[], review=[])
    for index, route in enumerate(paths, 1):
        item = dict(index=index, group=route.get("group", []))
        points = []
        try:
            tip = float(route["tip"])
            for x, y in route["points"]:
                p = [float(x), float(y)]
                if not all(map(isfinite, p)):
                    raise ValueError
                if not points or p != points[-1]:
                    points.append(p)
            if len(points) < 2 or not isfinite(tip) or tip < 0:
                raise ValueError
        except (KeyError, TypeError, ValueError, OverflowError):
            out["warnings"].append(dict(item, issues=["invalid-route"], at=points[:1]))
            continue
        bends, issues = _bends(points)
        out["arrows"] += int(tip > 0)
        out["bent" if bends else "straight"] += 1
        # AF.route caps its arrowhead at 80% of the actual final segment.
        # arrow() uses the full tip. Leave room for the shaft in both cases.
        a, b = points[-2:]
        if tip > 0.8 * hypot(b[0]-a[0], b[1]-a[1]) + 1e-6:
            issues["short-tip"] = b
        purpose = route.get("purpose")
        if bends and purpose in ("residual", "feedback", "avoidance"):
            review = {k: issues.pop(k) for k in list(issues)
                      if k not in ("backtrack", "short-tip")}
            out["review"].append(dict(item, purpose=purpose, reason=route.get("reason", ""),
                                      issues=list(review), at=[points[0], points[-1]]))
        if issues:
            out["warnings"].append(dict(item, issues=list(issues), at=list(issues.values())))
    return out
