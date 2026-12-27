"""Audit plots.series/heat exports against the original keyed data.csv."""
import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path

from defusedxml import ElementTree as xml


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def number(s):
    n = float(s)
    require(math.isfinite(n), "Non-finite number")
    return n


def close(actual, expected):
    return len(actual) == len(expected) and all(
        (a is b if a is None or b is None else math.isclose(number(a), b, abs_tol=1e-6))
        for a, b in zip(actual, expected))


def pos(node, keys):
    return [number(node.attrib[k]) for k in keys.split()]


def center(marker, shape):
    """Recover visual coordinates from the actual marker, not its link."""
    require(len(marker) > 0, "Missing bound marker. Keep the built-in nested markers for ties.")
    require(not marker.get("transform") and not any(child.get("transform") for child in marker), "Transformed marker")
    tag = marker[0].tag.split("}")[-1]
    item = marker[0]
    if shape == "circle" and tag == "circle":
        return pos(item, "cx cy")
    if shape == "square" and tag == "rect":
        x, y, w, h = pos(item, "x y width height")
        return x+w/2, y+h/2
    if shape == "cross" and tag == "line" and len(marker) == 2:
        x, y, u, v = pos(item, "x1 y1 x2 y2")
        require(close(pos(marker[1], "x1 y1 x2 y2"), [u, y, x, v]), "Broken cross")
        return (x+u)/2, (y+v)/2
    if shape in ("triangle", "diamond") and tag == "path":
        coords = re.split("[ l]", item.attrib["d"][1:], maxsplit=3)
        x, y, r = map(number, coords[:3])
        return x, y+r
    raise ValueError("Unknown marker geometry")


def heat_color(value, ticks):
    if value is None:
        return "#EDEDED"
    t = (value-ticks[0])/(ticks[-1]-ticks[0])
    require(0 <= t <= 1, "Heat value outside scale")
    a, b, r = ((255,255,220), (45,165,170), 2*t) if t <= .5 else ((45,165,170), (13,36,87), 2*t-1)
    return "rgb(" + ",".join(str(math.floor(v+(w-v)*r+.5)) for v, w in zip(a, b)) + ")"


def check(inp, folder):
    """Use a complete plotted table; optional axes.json maps panel IDs to exact labels."""
    inp, folder = Path(inp), Path(folder)
    data = inp / "data.csv"
    meta = json.loads((folder / "mapping.json").read_text("utf8"))
    require(meta["source"].get("data.csv") == digest(data), "Changed data.csv")
    for name in ("figure.svg", "figure.pdf", "figure.png", "figure.drawio"):
        if name == "figure.drawio" and name not in meta["outputs"]:
            continue
        path = folder/name
        require(path.is_file() and not path.is_symlink() and digest(path) == meta["outputs"].get(name),
                f"Changed or missing {name}")
    require(digest(folder / "draw.js") == meta["recipe_sha256"], "Changed recipe")
    with data.open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.DictReader(stream, strict=True))
    rows = {r["id"]: r for r in records}
    require(rows and len(rows) == len(records) and all(k.strip() for k in rows), "Nonunique or blank source key")
    root = xml.parse(folder/"figure.svg", forbid_dtd=True).getroot()
    nodes = {n.get("id"): n for n in root.iter() if n.get("id")}
    panels = {k: n for k, n in nodes.items() if n.get("data-af-chart")}
    require(panels, "No built-in chart; audit custom plots separately")
    labels = {k: json.loads(n.attrib["data-af-labels"]) for k,n in panels.items()}
    axes = inp / "axes.json"
    if axes.exists():
        require(labels == json.loads(axes.read_text("utf-8-sig")), "Panel, axis, unit or key mismatch")
    for key, names in labels.items():
        shown = {"".join(e.itertext()).strip() for e in panels[key].iter() if e.tag.endswith("}text")}
        # Heat scales can be shared. Require the unit to appear in at least one panel.
        if len(names) == 3:
            require(names[2] in {"".join(e.itertext()).strip() for e in root.iter() if e.tag.endswith("}text")},
                    f"{key}: missing color scale unit")
        require(all(s.strip() and s.strip() in shown for s in names[:2]), f"{key}: missing axis label")
    seen, marks, previous, lines, counts = set(), set(), {}, {}, {}
    for link in meta["links"]:
        path = link["group"]
        parents = [g for g in path if g in panels]
        if not parents:
            continue
        require(len(parents) == len(link["keys"]) == 1, "Ambiguous record or nested plot")
        panel = panels[parents[0]]
        key, tag = link["keys"][0], link["id"]
        require(key in rows and key not in seen and tag not in marks, f"Unknown or repeated key/mark: {key}")
        seen.add(key)
        marks.add(tag)
        row = rows[key]
        x, y, w, h, *limits = json.loads(panel.attrib["data-af-axis"])
        if panel.attrib["data-af-chart"] == "heat":
            rs, cs, ticks = limits
            i, j = rs.index(row["row"]), cs.index(row["col"])
            dw, dh = w/len(cs), h/len(rs)
            px, py = x+j*dw, y+i*dh
            value = None if row["value"] in ("", "NA") else number(row["value"])
            cell = nodes[tag][0]
            require(close(pos(cell, "x y width height"), [px, py, dw, dh]) and
                    cell.attrib["fill"] == heat_color(value, ticks), f"{key}: cell rectangle or color")
            require(link["value"] == dict(row=rs[i], col=cs[j], value=value) and
                    close(link["xy"], [px+dw/2, py+dh/2]), f"{key}: heat mapping")
            continue
        group = nodes[path[-1]]
        require(group.get("data-af-series") == row["series"], f"{key}: wrong series")
        a, b, c, d = limits
        u = number(row["x"])
        px = x + (u-a)*w/(b-a)
        name = path[-1]
        counts[name] = counts.get(name, 0)+1
        kind = panel.attrib["data-af-kind"]
        if row["y"] in ("", "NA"):
            require(tag not in nodes and link["value"] is None and close(link["xy"], [px, None]), f"{key}: gap filled")
            previous.pop(name, None)
            continue
        v = number(row["y"])
        py = y + (d-v)*h/(d-c)
        value = dict(x=u, y=v)
        if kind == "interval":
            lo, hi = number(row["lo"]), number(row["hi"])
            value.update(lo=lo, hi=hi)
            require(any(close(pos(n, "x1 y1 x2 y2"), [px, y+(d-lo)*h/(d-c), px, y+(d-hi)*h/(d-c)])
                        for n in group if n.tag.endswith("}line")), f"{key}: interval")
        if kind == "line":
            expected = lines.setdefault(name, [])
            if name in previous:
                expected.append([*previous[name], px, py])
            previous[name] = [px,py]
        require(link["value"] == value and close(link["xy"], [px,py]), f"{key}: point mapping")
        require(nodes[tag] in list(group) and close(center(nodes[tag], group.attrib["data-af-marker"]), [px,py]),
                f"{key}: marker position")
    for key, expected in lines.items():
        actual = [pos(n, "x1 y1 x2 y2") for n in nodes[key] if n.tag.endswith("}line")]
        require(len(actual) == len(expected) and all(close(a,b) for a,b in zip(actual,expected)), f"{key}: line segments or gaps")
    require(seen == set(rows), f"Missing {len(set(rows)-seen)} record(s)")
    return dict(records=len(seen), panels=len(panels), series=len(counts), labels=labels,
                units_checked_against_spec=axes.is_file())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("inp", type=Path)
    cli.add_argument("folder", type=Path)
    args = cli.parse_args()
    try:
        print(json.dumps(check(args.inp, args.folder), ensure_ascii=False, indent=2))
    except (OSError, KeyError, TypeError, ValueError, IndexError, ZeroDivisionError) as exc:
        cli.exit(1, f"Evidence check failed: {exc}\n")
