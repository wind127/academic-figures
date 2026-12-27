"""Versioned paper-to-diagram workflow. No network or model calls.

Run with the installed skill interpreter. A review sheet identifies the exact
render viewed. A matching receipt is not evidence of scientific correctness.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import secrets
import shutil
import sys

import pymupdf as fitz
from PIL import Image
from defusedxml import ElementTree as XML

import dividers
import framework
import paper_style
import visual_review

HERE = Path(__file__).resolve().parent.parent
SAMPLES = {"concept": "scene.png", "framework": "plate.png", "step": "concept.png"}
FILES = ["figure.svg", "figure.pdf", "figure.png", "figure.pptx", "figure.drawio", "draw.js",
         "review.json", "mapping.json", "figure-proof.json", "figure-gray.png",
         "figure-protan.png", "figure-deutan.png", "figure-view.png"]


def edition_files(recorded):
    """Older editions and unsupported drawings have no draw.io file."""
    return [name for name in FILES if name != "figure.drawio" or name in recorded]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def string_hash(value):
    return hashlib.sha256(str(value).strip().encode()).hexdigest()


def read(path):
    return json.loads(path.read_text("utf-8-sig"), object_pairs_hook=paper_style._pairs)


def save(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def note(obj, key, scope=""):
    text = obj.get(key)
    require(isinstance(text, str) and len(text.strip()) >= 4, f"Describe {scope}{key}")
    return text.strip()


def receipt(images, dst):
    """Put the mark outside original artwork, only on the inspection sheet."""
    number = str(100000 + secrets.randbelow(900000))
    with fitz.open() as doc:
        width = 1420
        frames = []
        y = 0
        for i, path in enumerate(images):
            with Image.open(path) as image:
                iw, ih = image.size
            scale = min(1, width / iw, (930 if i == 0 else 360) / ih)
            w, h = iw * scale, ih * scale
            frames.append((fitz.Rect((width-w)/2, y, (width+w)/2, y+h), path))
            y += h + 10
        page = doc.new_page(width=width, height=y+48)
        for box, path in frames:
            page.insert_image(box, stream=path.read_bytes())
        page.insert_text((16, y+29), "PROOF    " + number, fontsize=28, fontname="hebo")
        page.get_pixmap().save(dst)
    return {"file": dst.name, "sha256": digest(dst), "receipt": string_hash(number)}


def seen(folder, spec, number):
    name = spec["file"]
    require(Path(name).name == name and digest(folder/name) == spec["sha256"],
            "Inspection sheet changed")
    require(string_hash(number) == spec["receipt"],
            f"Open {folder.name}/{name} as an image and read the six digits below the artwork")


def start(work, kinds, width=182):
    require(len(set(kinds)) == len(kinds) and kinds and set(kinds) <= set(SAMPLES),
            "Use each of concept, framework or step once per job")
    require(math.isfinite(width) and 50 <= width <= 400, "Width must be between 50 and 400 mm")
    work.mkdir(parents=True, exist_ok=False)
    guide = {"width": width, "figures": kinds, "guides": {}}
    for kind in kinds:
        src = HERE / "assets" / "standards" / SAMPLES[kind]
        guide["guides"][kind] = dict(receipt([src], work/(kind+"-guide.png")),
                                     source=SAMPLES[kind], original=digest(src))
    save(work/"job.json", guide)
    return {"open_images": [r["file"] for r in guide["guides"].values()],
            "next": "Read the guides and inspect the sheets, then write plan.json. See references/studio.md."}


def design(work):
    spec, plan = read(work/"job.json"), read(work/"plan.json")
    kinds = spec["figures"]
    require(set(kinds) <= set(SAMPLES), "Unrecognized kind")
    for kind in kinds:
        brief = plan[kind]
        sample = HERE / "assets" / "standards" / SAMPLES[kind]
        require(spec["guides"][kind].get("original") == digest(sample),
                "Sample changed. Open the current version in a fresh job.")
        seen(work, spec["guides"][kind], brief.get("proof"))
        for key in ("lesson", "question", "layout", "alternative", "reason", "source"):
            note(brief, key, kind+".")
        require(brief["layout"].strip() != brief["alternative"].strip(), "Compare two distinct layouts")
    if len(kinds) > 1:
        for key in ("question", "layout"):
            require(len({plan[k][key].strip() for k in kinds}) == len(kinds),
                    f"Choose a distinct {key} per figure")
        if not plan.get("example"):
            note(plan, "separate")
    shared = plan.get("example", {})
    require(isinstance(shared, dict) and len(shared) <= 24, "Use a short object for example")
    for key, value in shared.items():
        require(0 < len(key.strip()) <= 48 and (
            isinstance(value, str) and 0 < len(value) <= 48 or
            isinstance(value, (int, float)) and math.isfinite(value)), "Use named scalar conditions")
    directory = work/"input"
    profile = directory/paper_style.NAME
    roles = plan.get("roles", {})
    require(isinstance(roles, dict) and (roles or len(kinds) == 1), "Name the shared roles")
    if roles and not profile.exists():
        paper_style.write_style(profile, paper_style.make_style(plan["paper"], roles))
    directory.mkdir(exist_ok=True)
    if profile.exists():
        sheet, _ = paper_style.load_style(profile)
        require(sheet["paper"] == plan["paper"] and
                {k:v["label"] for k,v in sheet["roles"].items()} == roles,
                "Keep the registered roles or use a fresh work folder")
    return spec, plan


def stamp(work):
    files = [work/"plan.json", work/"job.json", work/"input"/paper_style.NAME]
    return [digest(path) if path.exists() else None for path in files]


def versions(work, kind):
    return sorted((p for p in work.glob(kind+"-*") if p.is_dir() and
                   re.fullmatch(kind+r"-\d+", p.name)), key=lambda p: int(p.name.split("-")[-1]))


def problems(folder, report):
    blocking = []
    if "native" not in report:
        blocking.append(report.get("native_error", "Missing native objects"))
    for section, key in [("typography", "issues"), ("paper_style", "issues"),
                         ("paths", "issues"), ("routes", "warnings")]:
        items = report.get(section, {}).get(key)
        if items:
            blocking.append([section, items])
    if not report.get("typography"):
        blocking.append("Missing typography inspection")
    if report.get("check_outside"):
        blocking.append(["outside", report["check_outside"][:6]])
    visual = report.get("visual") or visual_review.inspect_svg(folder/"figure.svg")
    warnings = list(visual["warnings"])
    if report.get("drawio_error"):
        warnings.append(["drawio_error", report["drawio_error"]])
    if report.get("paths", {}).get("status") != "pass":
        warnings.append("No checked direct dependencies. Inspect the actual ports.")
    for key in ("check_text_pairs", "check_line_through_label", "glyph_pairs", "check_below_7pt"):
        if report.get(key):
            warnings.append([key, report[key][:4]])
    return blocking, visual["issues"], warnings, visual.get("stats", {})


def draw(work, kind, source, after=None, icons=()):
    spec, plan = design(work)
    require(kind in spec["figures"], "Figure not in this job")
    code = source.read_text("utf-8-sig")
    require(re.search(r"\bAF\.paper\s*\(", code), "Call AF.paper() immediately after W,H")
    drafts = versions(work, kind)
    reviewed = [v for v in drafts if (v/"inspection.json").is_file()]
    if reviewed:
        last = reviewed[-1]
        seen(last, read(last/"inspection.json")["sheet"], after)
    if (work/"approved.json").exists():
        raise ValueError("Finished job. Start a new job for changes.")
    i = int(drafts[-1].name.split("-")[-1]) + 1 if drafts else 1
    folder = work/f"{kind}-{i:02d}"
    # Inject only fixed public conditions. The archived draw.js replays standalone.
    if plan.get("example"):
        js = json.dumps(plan["example"], ensure_ascii=False, allow_nan=False)
        code = "const sharedExample = AF.example('shared', " + js + ");\n" + code
    framework.build(code, work/"input", folder, spec["width"], set(icons))
    report = read(folder/"review.json")
    blocked, issues, warnings, stats = problems(folder, report)
    sheet = receipt([folder/"figure.png", folder/"figure-gray.png"], folder/"proof.png")
    candidates = report.get("visual", {}).get("dividers")
    if candidates is None:
        candidates = dividers.inspect_svg(folder/"figure.svg")
    info = dict(sheet=sheet, plan=stamp(work), kind=kind, blocked=blocked,
                dividers=candidates,
                issues=issues, warnings=warnings, stats=stats,
                previous=reviewed[-1].name if reviewed else None,
                files={f:digest(folder/f) for f in FILES if (folder/f).is_file()})
    save(folder/"inspection.json", info)
    return dict(edition=folder.name, open_image=folder.name+"/proof.png",
                blocked=blocked, issues=issues, warnings=warnings, dividers=candidates,
                paths=report.get("paths", {}).get("checked", 0),
                next="Inspect this proof. Revise with --after CODE or write decisions.json and finish.")

def similarity(folders):
    """Flag likely duplication for review. Common object geometry is expected."""
    from difflib import SequenceMatcher
    from itertools import combinations
    matches = []
    for left, right in combinations(folders, 2):
        a, b = [XML.fromstring((p/"figure.svg").read_bytes(), forbid_dtd=True) for p in (left, right)]
        def boxes(svg):
            return [(e.get("x"), e.get("y"), e.get("width"), e.get("height"))
                    for e in svg.iter() if e.tag.endswith("}rect")]
        def labels(svg):
            return {"".join(e.itertext()).strip() for e in svg.iter() if e.tag.endswith("}text")
                    and len("".join(e.itertext()).strip()) >= 4}
        x, y = boxes(a), boxes(b)
        m, n = labels(a), labels(b)
        if (min(len(x),len(y)) >= 8 and SequenceMatcher(None,x,y,autojunk=False).ratio() > .7
                or len(m & n) >= 4 and len(m & n) / len(m | n) > .6):
            matches.append([left.name, right.name])
    return matches


def finish(work):
    spec, plan = design(work)
    decisions = read(work/"decisions.json")
    sheets = []
    verdicts = {}
    for kind in spec["figures"]:
        answer = decisions[kind]
        tag = answer["edition"]
        require(isinstance(tag, str) and re.fullmatch(kind+r"-\d+", tag), "Use the printed edition name")
        folder = work/tag
        info = read(folder/"inspection.json")
        seen(folder, info["sheet"], answer.get("proof"))
        require(info["plan"] == stamp(work), "Plan or input changed. Render again.")
        files = edition_files(info["files"])
        for name in files:
            path = folder/name
            require(name in info["files"] and path.is_file() and not path.is_symlink()
                    and digest(path) == info["files"][name],
                    f"{tag}/{name} changed or absent")
        review = read(folder/"review.json")
        mapping = read(folder/"mapping.json")
        require(info.get("kind") == kind and mapping.get("recipe_sha256") == digest(folder/"draw.js"),
                "Selected recipe does not match this drawing")
        outputs = mapping.get("outputs", {})
        require(set(edition_files(outputs)) == set(info["files"]) and
                all(outputs.get(name) == info["files"][name]
                    for name in ("figure.svg", "figure.pdf", "figure.png", "figure.drawio") if name in files),
                "Drawing does not match its export")
        require(review.get("drawio", {}).get("sha256") == outputs.get("figure.drawio"),
                "draw.io file does not match its review")
        blocked, issues, warnings, _ = problems(folder, review)
        require(not blocked, f"{tag}: repair before approval: {str(blocked)[:900]}")
        require(review["native"]["sha256"] == digest(folder/"figure.pptx"), "Native file changed")
        # Recheck the selected SVG, including jobs with older inspection records.
        candidates = dividers.inspect_svg(folder/"figure.svg")
        dividers.verify(candidates, answer.get("divider_reasons", {}))
        for key in ("trace", "countercheck", "visual"):
            note(answer, key, tag+".")
        if issues:
            note(answer, "exception", tag+". Document the user, venue or geometry reason for ")
        if not review.get("paths", {}).get("checked"):
            note(answer, "ports", tag+". Manually account for all non-direct ")
        if plan.get("example"):
            source = (folder/"draw.js").read_text("utf8").partition("\n")[2]
            require(re.search(r"\bsharedExample\b", source),
                    "Derive the illustrated case from sharedExample in the recipe")
        sheets.append(folder)
        verdicts[kind] = dict(edition=tag, warnings=warnings, exceptions=issues,
                              dividers=candidates, files=info["files"], reading=answer)
    require(len({digest(folder/"draw.js") for folder in sheets}) == len(sheets),
            "Use independent recipes for distinct questions")
    shared = {}
    pairs = similarity(sheets)
    if plan.get("roles"):
        shared = paper_style.check(work/"input"/paper_style.NAME, sheets)
        if plan.get("example") and len(sheets)>1:
            ex = shared["examples"]
            require(isinstance(ex, dict) and ex.get("shared", {}).get("status") == "match",
                    "Shared conditions not paired")
            require(not any(q["status"] == "mismatch" for q in ex.values()),
                    "Different parameters for the same named example")
        if len(sheets)>1:
            note(decisions, "together")
            if pairs:
                note(decisions, "distinct")
            if shared["unused"] or not set.intersection(*(set(f["roles"]) for f in shared["figures"])):
                note(decisions, "roles")
    manifest = dict(figures=verdicts, shared=shared, similar_layouts=pairs, checks=decisions,
                    brief=plan, status="self-reviewed",
                    scope="Geometry and recorded visual observations. No independent scientific or aesthetic rating.")
    save(work/"approved.json", manifest)
    return {"checked": [f.name for f in sheets], "record":"approved.json",
            "similar_layouts": pairs, "unused_roles":shared.get("unused", []),
            "scope":manifest["scope"]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="op", required=True)
    for name in ("start", "plan", "draw", "finish"):
        c = commands.add_parser(name)
        c.add_argument("work", type=Path)
        if name == "start":
            c.add_argument("kinds", nargs="+", choices=SAMPLES)
            c.add_argument("--width", type=float, default=182)
        if name == "draw":
            c.add_argument("kind", choices=SAMPLES)
            c.add_argument("source", type=Path)
            c.add_argument("--after")
            c.add_argument("--icon", action="append", default=[])
    args = cli.parse_args()
    try:
        if args.op == "start":
            result = start(args.work, args.kinds, args.width)
        elif args.op == "plan":
            _, plan = design(args.work)
            result = {"ok": True, "roles": read(args.work/"input"/paper_style.NAME)["roles"]
                      if plan.get("roles") else {}, "sharedExample": plan.get("example")}
        elif args.op == "draw":
            result = draw(args.work, args.kind, args.source, args.after, args.icon)
        else:
            result = finish(args.work)
        print(json.dumps(result, ensure_ascii=False))
    except Exception as exc:
        cli.exit(1, f"{type(exc).__name__}: {str(exc)[:1300]}\n")


if __name__ == "__main__":
    main()
