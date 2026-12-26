"""Create a shared, read-only figure style or check several exports against it."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re

from defusedxml import ElementTree as xml

NAME = "paper-style.json"
TYPE = dict(panel=9.6, part=10.13, module=8, note=7.47, system=10.93)
PALETTE = [
    ("#2776A5", "#DAEAF7", "circle", "none"),
    ("#BD5B12", "#FBE2C1", "triangle", "5 3"),
    ("#007E83", "#CDEDE8", "square", "2 2"),
    ("#A93370", "#F8DDEB", "diamond", "7 2 1 2"),
    ("#514988", "#E7E2FB", "cross", "9 4"),
    ("#4B741F", "#E2F0CF", "diamond", "5 2"),
    ("#8C382E", "#F9D8D3", "square", "7 3"),
    ("#536C84", "#DCE6EF", "circle", "2 3"),
]
# High-contrast equivalents of magenta, orange and cyan for a white chart.
CLASSIC = [
    ("#CE1975", "#FCE1EE", "triangle", "7 3 1.5 3"),
    ("#D55C00", "#FCE2C7", "circle", "none"),
    ("#008996", "#D2F2F3", "square", "6 3"),
    ("#285ABC", "#E0ECFF", "diamond", "2 2"),
    ("#563D8F", "#ECE5FA", "cross", "8 3"),
]
MARKERS = {p[2] for p in PALETTE}
NEUTRAL = {"none", "#000000", "#FFFFFF", "#172637", "#364D61", "#8BA3B9"}
SHAPES = {"rect", "circle", "ellipse", "line", "path", "polygon", "polyline"}


def _pairs(items):
    obj = {}
    for key, value in items:
        if key in obj:
            raise ValueError(f"Duplicate key: {key}")
        obj[key] = value
    return obj


def _name(value):
    return isinstance(value, str) and value and value.strip() == value and value.isprintable()


def validate(style):
    """Check exact field names and return an independent, fully resolved profile."""
    if (not isinstance(style, dict) or set(style) - {"schema", "paper", "roles", "type"}
            or type(style.get("schema")) is not int or style["schema"] != 1
            or not _name(style.get("paper")) or not isinstance(style.get("roles"), dict)):
        raise ValueError("Expected schema 1, a paper ID and a roles object")
    sizes = style.get("type", {})
    if not isinstance(sizes, dict) or any(
            k not in TYPE or type(v) not in (float, int) or not 0 < v <= 100 for k, v in sizes.items()):
        raise ValueError("Use known type roles and positive print sizes in pt (up to 100)")
    roles, owners = {}, {}
    for key, role in style["roles"].items():
        if (not _name(key) or not isinstance(role, dict) or not _name(role.get("label"))
                or set(role) != {"label", "color", "fill", "marker", "dash"}
                or not isinstance(role["marker"], str) or role["marker"] not in MARKERS
                or not isinstance(role["dash"], str)
                or not re.fullmatch(r"none|[0-9]+(?:\.[0-9]+)?(?: +[0-9]+(?:\.[0-9]+)?)*", role["dash"])
                or role["dash"] != "none" and not all(0 < float(x) < math.inf for x in role["dash"].split())):
            raise ValueError(f"Check role {key!r}: label, color, fill, marker and dash")
        roles[key] = role.copy()
        for field in ("color", "fill"):
            value = role[field]
            if not isinstance(value, str) or not re.fullmatch("#[0-9a-fA-F]{6}", value):
                raise ValueError(f"Expected #RRGGBB for {key}.{field}")
            color = roles[key][field] = value.upper()
            if color in NEUTRAL or owners.setdefault(color, key) != key:
                raise ValueError(f"Reserved or conflicting paint {color} for {key}")
    return dict(schema=1, paper=style["paper"], roles=roles, type={**TYPE, **sizes})


def make_style(paper, labels, series=(), series_preset="default"):
    """Reserve distinct markers for data series before allocating object colors."""
    if isinstance(series, str):
        raise ValueError("Pass series as a sequence of names")
    series = list(series)
    if (len(series) > len(MARKERS) or not all(map(_name, series))
            or len(set(series)) != len(series) or set(series).intersection(labels)):
        raise ValueError("Use up to five distinct series names, separate from object keys")
    if len(labels) + len(series) > len(PALETTE):
        raise ValueError("Use --from-json with explicit colors for more than eight roles")
    ordered = {name: name for name in sorted(series)}
    ordered.update(labels if series else sorted(labels.items()))
    if series_preset not in ("classic", "default"):
        raise ValueError("Unknown series preset")
    colors = list(PALETTE)
    if series_preset == "classic":
        colors[:len(series)] = CLASSIC[:len(series)]
    roles = {}
    for (key, label), (color, fill, marker, dash) in zip(ordered.items(), colors):
        roles[key] = dict(label=label, color=color, fill=fill, marker=marker, dash=dash)
    return validate(dict(schema=1, paper=paper, roles=roles))


def load_style(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.resolve().parent != path.parent.resolve():
        raise ValueError(f"Expected a regular local file: {path.name}")
    raw = path.read_bytes()
    return validate(json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_pairs)), hashlib.sha256(raw).hexdigest()


def write_style(path, style):
    path = Path(path)
    style = validate(style)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf8", newline="\n") as stream:
            json.dump(style, stream, sort_keys=True, ensure_ascii=False, indent=2)
            stream.write("\n")
    except FileExistsError:
        if load_style(path)[0] != style:
            raise ValueError("Conflicting paper style. Keep the existing file or choose a new version.")
    return load_style(path)[1]


def inject(style):
    literal = json.dumps(json.dumps(style, ensure_ascii=True))
    return f"""
const paperStyle=JSON.parse({literal});
for (const entry of Object.values(paperStyle.roles)) Object.freeze(entry);
Object.freeze(paperStyle.roles);
Object.freeze(paperStyle.type);
Object.freeze(paperStyle);
Object.defineProperty(result,'paperStyle',{{value:paperStyle}});
"""


def _paint(value):
    value = value.strip().lower()
    if value in ("none", "white", "black"):
        return dict(none="none", white="#FFFFFF", black="#000000")[value]
    if re.fullmatch("#[0-9a-f]{3}", value):
        value = "#" + "".join(x*2 for x in value[1:])
    rgb = re.fullmatch(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", value)
    if rgb:
        value = "#%02x%02x%02x" % tuple(map(int, rgb.groups()))
    return value.upper()


def brief(audit):
    # Keep limited previews useful even with hundreds of bound groups.
    return dict(issues=audit['issues'][:5], total_issues=len(audit['issues']),
                roles=sorted(audit['roles']), groups=len(audit['groups']))



def _symbol_ok(node, role):
    """Check geometry from roleMark and the stroke emitted by roleLine."""
    kind = node.get("data-af-symbol")
    tags = [child.tag.split("}")[-1] for child in node]
    def coord(el, *keys):
        return tuple(float(el.get(k)) for k in keys)
    try:
        if not tags or any(c.get("stroke", "").upper() != role["color"] or c.get("transform")
                           or c.get("style") or not float(c.get("stroke-width", "0")) > 0 for c in node):
            return False
        shape = node[0]
        if kind == "line":
            return (tags == ["path"] and shape.get("stroke-dasharray", "none") == role["dash"]
                    and shape.get("fill") == "none" and " L" in shape.get("d", ""))
        if kind != "mark" or any(c.get("stroke-dasharray", "none") != "none" for c in node):
            return False
        marker = role["marker"]
        if marker == "circle":
            return tags == ["circle"] and float(shape.get("r")) > 0
        if marker == "square":
            w, h = coord(shape, "width", "height")
            return tags == ["rect"] and w == h and w > 0 and float(shape.get("rx", 0)) == 0
        if marker == "cross":
            if tags != ["line", "line"]:
                return False
            x, y, u, v = coord(shape, "x1", "y1", "x2", "y2")
            return (u > x and math.isclose(u-x, v-y)
                    and coord(node[1], "x1", "y1", "x2", "y2") == (u,y,x,v))
        if tags != ["path"] or not re.fullmatch(r"M[^MLZ]+(?: L[^MLZ]+){2,3} Z", shape.get("d","")):
            return False
        pts = [tuple(map(float, token.split())) for token in shape.get("d")[1:-2].split(" L")]
        x, top = pts[0]
        right, y = pts[1]
        radius = right-x
        if radius <= 0:
            return False
        if marker == "triangle":
            target = [(x,top),(right,top+2*radius),(x-radius,top+2*radius)]
        else:
            target = [(x,top),(right,top+radius),(x,top+2*radius),(x-radius,top+radius)]
        return (len(pts) == len(target) and all(len(a) == 2 and
                all(math.isclose(u, v, abs_tol=1e-7) for u,v in zip(a,b))
                for a,b in zip(pts,target)))
    except (TypeError, ValueError, IndexError):
        return False


def inspect_svg(root, style, sha256):
    """Read actual SVG attributes and inherited paint, independently of the recipe."""
    roles = style["roles"]
    owners = {r[k]: key for key, r in roles.items() for k in ("color", "fill")}
    groups, issues, charts = {}, [], set()
    label_owners = {}
    for key, spec in roles.items():
        label_owners.setdefault(spec["label"], set()).add(key)
    pt = float(root.get("width").removesuffix("mm")) * 72 / 25.4 / float(root.get("viewBox").split()[2])

    def flag(kind, where, detail):
        issues.append([kind, where, detail])

    def visit(node, parent, owner=None, chart=None, scale=1.0):
        tag = node.tag.split("}")[-1]
        props = {**parent, **node.attrib}
        if node.get("style"):
            for prop in node.get("style").split(";"):
                k, _, v = prop.partition(":")
                if k.strip():
                    props[k.strip().lower()] = v.strip()
        if tag == "g" and node.get("data-af-chart") in ("series", "heat"):
            chart = node.get("data-af-chart")
            charts.add(chart)
        if "data-af-entity" in node.attrib:
            key, ident = node.get("data-af-entity"), node.get("id")
            if tag != "g" or not ident or ident in groups or key not in roles:
                flag("invalid-binding", ident, key)
                return
            owner = ident
            groups[owner] = dict(key=key, marks=0)
            if "data-af-symbol" in node.attrib and not _symbol_ok(node, roles[key]):
                flag("symbol-mismatch", ident, key)
        where = owner or props.get("id", tag)
        transform = node.get("transform", "")
        if "matrix" in transform:
            scale = math.nan
        for args in re.findall(r"scale\s*\(([^)]*)\)", transform):
            try:
                factors = {float(n) for n in args.replace(",", " ").split()}
                scale *= factors.pop() if len(factors) == 1 else math.nan
            except ValueError:
                scale = math.nan
        def paint(field, default):
            value = props.get(field, default)
            if value.lower() == "currentcolor":
                value = props.get("color", "black")
            return _paint(value)

        fill, stroke = paint("fill", "black"), paint("stroke", "none")
        if tag in ("text", "tspan"):
            label = "".join(node.itertext()).strip()
            name = label[:60]
            if (tag == "text" and owner and label in label_owners
                    and groups[owner]["key"] not in label_owners[label]):
                flag("label-mismatch", where, name)
            if (fill != "#000000" and not (chart == "heat" and fill == "#FFFFFF")) or stroke not in ("none", "#000000"):
                flag("nonblack-text", name, fill)
            kind = node.get("data-af-kind", "plain")
            body, math_font = "Arial,Microsoft YaHei,sans-serif", "Times New Roman,serif"
            fonts = (body, math_font) if chart else (body if kind == "plain" else math_font,)
            if props.get("font-family") not in fonts:
                flag("font", name, " or ".join(fonts))
            if kind in ("sub", "sup"):
                if props.get("font-size") != "75%":
                    flag("script-size", name, "75%")
            else:
                tier = props.get("data-af-role")
                try:
                    size = float(props.get("font-size", "0")) * pt * scale
                except ValueError:
                    size = 0
                if chart:
                    if not 7.46 - .001 <= size <= 9.6 + .001 and not math.isclose(
                            size, style["type"]["module"], abs_tol=.01):
                        flag("chart-size", name, "Use the module size or 7.46–9.6 pt")
                elif tier not in style["type"] or not math.isclose(size, style["type"][tier], abs_tol=.01):
                    flag("type-size", name, tier)
        elif tag in SHAPES:
            match = False
            for field, color in (("fill", fill), ("stroke", stroke)):
                if field == "fill" and tag == "line":
                    continue
                if not owner:
                    if color in owners and chart != "heat":
                        flag("unbound-paint", where, owners[color])
                    continue
                entry = groups[owner]
                key = entry["key"]
                if color in NEUTRAL or (color not in owners and re.fullmatch(r"#(..)\1\1", color)):
                    continue
                if owners.get(color) != key or (field == "stroke" and color != roles[key]["color"]):
                    flag("paint-mismatch", where, f"{field} {color} for {key}")
                elif field == "fill" or not re.fullmatch(r"0+(?:\.0+)?", props.get("stroke-width", "1")):
                    match = True
            if match:
                if (props.get("display") == "none" or props.get("visibility") == "hidden"
                        or any(re.fullmatch(r"0+(?:\.0+)?", props.get(k,"1"))
                               for k in ("opacity", "stroke-opacity", "fill-opacity"))):
                    flag("hidden-paint", where, tag)
                else:
                    groups[owner]["marks"] += 1
        for child in node:
            visit(child, props, owner, chart, scale)

    visit(root, {})
    if roles and not groups and charts != {"heat"}:
        flag("missing-entities", "svg", "Use AF.entity for shared roles")
    for name, info in groups.items():
        if not info["marks"]:
            flag("missing-paint", name, info["key"])
    used = sorted({item["key"] for item in groups.values()})
    return dict(paper=style["paper"], sha256=sha256, type=style["type"],
                roles={k: roles[k] for k in used}, groups=groups, issues=issues)


def _examples(root):
    seen = set()
    for node in root:
        if node.tag.rsplit("}", 1)[-1] != "metadata" or "data-af-example" not in node.attrib:
            continue
        key, fields = json.loads(node.attrib["data-af-example"], object_pairs_hook=_pairs)
        if (not isinstance(key, str) or not key.strip() or len(key) > 48 or key in seen
                or not isinstance(fields, dict) or not 1 <= len(fields) <= 24):
            raise ValueError("Invalid or duplicate example declaration")
        for name, value in fields.items():
            if (not name.strip() or len(name) > 48 or
                    not ((isinstance(value, str) and 0 < len(value) <= 48)
                         or (isinstance(value, (bool, int, float)) and math.isfinite(value)))):
                raise ValueError("Example parameters must be short scalars")
        seen.add(key)
        yield key, fields


def _compare_examples(examples):
    result = {}
    for key, specs in examples.items():
        # Rely on the actual serialized fields, never infer measurements from artwork.
        fields = set().union(*(params for _, params in specs))
        different = sorted(field for field in fields
                           if len({json.dumps(params.get(field), ensure_ascii=False)
                                   for _, params in specs}) > 1)
        status = "unpaired" if len(specs) < 2 else "mismatch" if different else "match"
        result[key] = dict(status=status, figures=[name for name, _ in specs], fields_in_conflict=different)
    return result


def check(path, folders):
    style, digest = load_style(path)
    found, reports, examples = set(), [], {}
    for folder in folders:
        folder = Path(folder)
        meta = json.loads((folder/"mapping.json").read_text(encoding="utf8"))
        svg = (folder/"figure.svg").read_bytes()
        root = xml.fromstring(svg, forbid_dtd=True)
        audit = inspect_svg(root, style, digest)
        if (meta.get("source", {}).get(NAME) != digest or audit != meta.get("paper_style")
                or hashlib.sha256(svg).hexdigest() != meta.get("outputs", {}).get("figure.svg")):
            raise ValueError(f"{folder.name}: style, mapping or SVG changed")
        if audit["issues"]:
            raise ValueError(f"{folder.name}: {audit['issues'][:5]}")
        for key, params in _examples(root):
            examples.setdefault(key, []).append((folder.name, params))
        found.update(audit["roles"])
        reports.append(dict(figure=folder.name, roles=sorted(audit["roles"]), groups=len(audit["groups"])))
    return dict(paper=style["paper"], sha256=digest, figures=reports, unused=sorted(set(style["roles"]) - found),
                examples=_compare_examples(examples) if examples else "no-contract")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init")
    init.add_argument("--paper")
    init.add_argument("--role", action="append", default=[], metavar="KEY=LABEL")
    init.add_argument("--series", action="append", default=[], metavar="NAME")
    init.add_argument("--series-preset", choices=("default", "classic"), default=None)
    init.add_argument("--from-json", type=Path)
    init.add_argument("--out", required=True, type=Path)
    verify = commands.add_parser("check")
    verify.add_argument("style", type=Path)
    verify.add_argument("folders", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "check":
            result = check(args.style, args.folders)
        else:
            if args.from_json:
                if args.paper or args.role or args.series or args.series_preset:
                    parser.error("Use --from-json alone or --paper with --role and/or --series")
                style = load_style(args.from_json)[0]
            else:
                if not args.paper or any("=" not in r for r in args.role):
                    parser.error("Use --paper ID and --role KEY=LABEL")
                style = make_style(args.paper, _pairs(r.split("=", 1) for r in args.role), args.series, args.series_preset or "default")
            result = dict(paper=style["paper"], sha256=write_style(args.out, style))
        print(json.dumps(result, ensure_ascii=False))
    except (ValueError, OSError, xml.ParseError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
