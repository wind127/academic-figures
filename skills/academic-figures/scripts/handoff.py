"""Optional host hooks for studio. The host owns session and filesystem isolation."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import studio
from studio import read, require, save

STYLE = "input/" + studio.paper_style.NAME


def _local(root, name):
    path = root / name
    require(path.resolve(strict=True) == root.resolve() / name and not path.is_symlink(),
            "Expected an independent local file or directory: " + name)
    return path


def _edition(job, tag):
    require(isinstance(tag, str) and re.fullmatch(r"[a-z]+-[0-9]+", tag), "Invalid edition")
    kind = tag.split("-")[0]
    require(kind in studio.SAMPLES and kind in job["figures"], "Wrong edition kind")
    return kind


def echo(work, result, send=None):
    """Opt in with send(relative_name, png_bytes) after start, split or draw."""
    if send is None:
        return 0
    work = Path(work)
    job = read(_local(work, "job.json"))
    if "open_images" in result:
        require(set(job["figures"]) <= set(studio.SAMPLES), "Unknown guide")
        sheets = {k+"-guide.png": job["guides"][k] for k in job["figures"]}
        require(result["open_images"] == list(sheets), "Guide list changed")
    else:
        tag = result["edition"]
        kind = _edition(job, tag)
        info = read(_local(work, tag+"/inspection.json"))
        require(info["kind"] == kind and result["open_image"] == tag+"/proof.png",
                "Wrong proof")
        sheets = {result["open_image"]: info["sheet"]}
    images = {}
    for name, sheet in sheets.items():
        data = _local(work, name).read_bytes()
        require(sheet["file"] == Path(name).name and
                hashlib.sha256(data).hexdigest() == sheet["sha256"], "Inspection sheet changed")
        images[name] = data
    for name, data in images.items():
        send(name, data)
    return len(images)


def _parent(work):
    # Require an initialized style so that design never initializes the parent.
    for name in ("job.json", "plan.json", STYLE):
        require(_local(work, name).is_file(), "Run studio plan first")
    job, plan = studio.design(work)
    for kind in job["figures"]:
        require(job["guides"][kind]["file"] == kind+"-guide.png", "Unexpected guide")
    return job, plan, studio.stamp(work)


def _packet(work, parent, kind, dest):
    job, plan, stamp = parent
    require(kind in job["figures"], "Kind missing from parent")
    guide = job["guides"][kind]
    fields = ("proof", "lesson", "question", "layout", "alternative", "reason", "source")
    brief = {key: plan[key] for key in ("paper", "roles", "example") if key in plan}
    brief[kind] = {key: plan[kind][key] for key in fields}
    selected = {key: guide[key] for key in ("file", "sha256", "receipt", "source", "original")}
    dest.mkdir(parents=True, exist_ok=False)
    (dest/"input").mkdir()
    for name in (STYLE, guide["file"]):
        shutil.copyfile(_local(work, name), dest/name)
    save(dest/"job.json", dict(width=job["width"], figures=[kind], guides={kind: selected},
                               origin=studio.string_hash(stamp)))
    save(dest/"plan.json", brief)
    studio.design(dest)
    require(studio.stamp(work) == stamp, "Parent changed during handoff")
    return {"open_images": [guide["file"]], "kind": kind}


def split(work, kind, dest):
    """Create one fresh packet. Mount only dest for the corresponding worker."""
    work, dest = Path(work), Path(dest)
    return _packet(work, _parent(work), kind, dest)


def _verify(child, unit, kind, merged):
    # Re-run finish on an exact projection of the parent, using only selected files.
    for name in ("job.json", "plan.json", STYLE, kind+"-guide.png"):
        require(studio.digest(_local(child, name)) == studio.digest(unit/name),
                f"{kind}/{name} differs from parent")
    decisions = read(_local(child, "decisions.json"))
    require(set(decisions) == {kind}, "Expected one decision")
    tag = decisions[kind]["edition"]
    _edition(read(unit/"job.json"), tag)
    save(unit/"decisions.json", decisions)
    folder = unit/tag
    folder.mkdir()
    shutil.copyfile(_local(child, tag+"/inspection.json"), folder/"inspection.json")
    info = read(folder/"inspection.json")
    require(info["kind"] == kind and info["sheet"]["file"] == "proof.png", "Wrong proof")
    files = [*studio.edition_files(info["files"]), "proof.png"]
    for name in files:
        shutil.copyfile(_local(child, tag+"/"+name), folder/name)
    studio.finish(unit)
    approved = _local(child, "approved.json")
    require(read(approved) == read(unit/"approved.json"), f"{kind} approval changed")
    # Rebind only the inspection record. Retain the original in the worker's job.
    target = merged/tag
    target.mkdir()
    for name in files:
        (folder/name).rename(target/name)
    info["handoff"] = dict(plan=info["plan"], approval=studio.digest(approved))
    info["plan"] = studio.stamp(merged)
    save(target/"inspection.json", info)
    return decisions[kind]


def merge(work, jobs, dest, checks):
    """Revalidate jobs/<kind> individually and as a set. Never replace a job."""
    work, jobs, dest = Path(work), Path(jobs), Path(dest)
    require(isinstance(checks, dict) and set(checks) <= {"together", "distinct", "roles"},
            "Provide only group review notes")
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(dest)
    parent = _parent(work)
    job, _, stamp = parent
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        merged = Path(tmp)/"merged"
        (merged/"input").mkdir(parents=True)
        for name in ["job.json", "plan.json", STYLE, *(k+"-guide.png" for k in job["figures"])]:
            shutil.copyfile(_local(work, name), merged/name)
        decisions = dict(checks)
        for kind in job["figures"]:
            unit = Path(tmp)/kind
            _packet(work, parent, kind, unit)
            decisions[kind] = _verify(_local(jobs, kind), unit, kind, merged)
        save(merged/"decisions.json", decisions)
        require(studio.stamp(merged) == stamp == studio.stamp(work), "Parent changed")
        result = studio.finish(merged)
        merged.rename(dest)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for action in ("split", "merge"):
        cmd = commands.add_parser(action)
        cmd.add_argument("work", type=Path)
        if action == "split":
            cmd.add_argument("kind", choices=studio.SAMPLES)
        else:
            cmd.add_argument("jobs", type=Path)
        cmd.add_argument("dest", type=Path)
        if action == "merge":
            cmd.add_argument("checks", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "split":
            result = split(args.work, args.kind, args.dest)
        else:
            result = merge(args.work, args.jobs, args.dest, read(args.checks))
        print(json.dumps(result, ensure_ascii=False))
    except Exception as exc:
        parser.exit(1, f"{type(exc).__name__}: {str(exc)[:1300]}\n")


if __name__ == "__main__":
    main()
