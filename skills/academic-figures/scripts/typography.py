"""Proof the exported method diagram. Keep the source untouched."""
from collections import Counter, defaultdict
import re

from defusedxml import ElementTree as xml
import pymupdf

# A cue for manual interpretation, not a parser. Single letters can be IDs.
_FORMULA = re.compile(r"[₀-₉⁰¹²³⁴-⁹]|[A-Za-z][_^]|(?<![A-Za-z])[A-Za-z](?:\u0302)?\s*[=×+−→]|[=×+−→]\s*[A-Za-z](?![A-Za-z])")


def inspect_type(svg, pdf, slide):
    """Check physical native sizes, OOXML runs and the fonts actually in the PDF."""
    labels = [e for e in xml.parse(svg, forbid_dtd=True).iter()
              if e.tag.rsplit("}", 1)[-1] == "text" and "".join(e.itertext()).strip()]
    reverse = Counter("".join(e.itertext()).strip() for g in xml.parse(svg, forbid_dtd=True).iter()
                      if g.get("data-af-chart") == "heat" for e in g.iter()
                      if e.get("data-af-reverse") == "true" and e.get("fill") == "white")
    native = [e for e in slide.xpath(".//p:sp/p:txBody") if "".join(e.xpath(".//a:t/text()")).strip()]
    issues = []
    sizes = defaultdict(set)
    script_count = 0
    typed = 0

    def flag(kind, label=""):
        issues.append([kind, label[:48]])

    if not labels or len(labels) != len(native):
        flag("check-label-count", f"SVG {len(labels)}, PPTX {len(native)}")
    for node, body in zip(labels, native):
        label = "".join(node.itertext())
        role = node.get("data-af-role")
        typed += bool(role)
        children = list(node) or [node]
        runs = body.xpath(".//a:r")
        if len(runs) != len(children):
            flag("check-inline-runs", label)
            continue
        base_sizes = []
        script_sizes = []
        for part, run in zip(children, runs):
            content = run.findtext("{*}t", "")
            kind = part.get("data-af-kind", "plain")
            pr = run.find("{*}rPr")
            if pr is None or content != part.text:
                flag("check-native-content", label)
                continue
            size = int(pr.get("sz", "0")) / 100
            if kind not in ("sub", "sup"):
                base_sizes.append(size)
                sizes[role or "untyped"].add(size)
                if size < 7:
                    flag("small-base", label)
            required = "FFFFFF" if label in reverse and node.get("data-af-reverse") == "true" else "000000"
            if pr.xpath("./a:solidFill/a:srgbClr/@val") != [required]:
                flag("nonblack", label)
            latin = "Arial" if kind == "plain" else "Times New Roman"
            asian = "Microsoft YaHei" if kind == "plain" else latin
            if (pr.xpath("./a:latin/@typeface") != [latin] or pr.xpath("./a:ea/@typeface") != [asian]):
                flag("check-font", label)
            shift = int(pr.get("baseline", "0"))
            italic = pr.get("i") in ("1", "true")
            if kind in ("sub", "sup"):
                script_count += 1
                script_sizes.append(size)
                if (shift if kind == "sub" else -shift) >= 0:
                    flag("check-baseline", label)
            elif italic != (kind == "v") or shift:
                flag("check-italic-or-baseline", label)
            if kind == "plain" and _FORMULA.search(content):
                flag("use-inline-math", label)
            if kind == "v" and re.search(r"[0-9=×+−]", content):
                flag("split-variable-and-operator", label)
            if role == "part" and pr.get("b") not in ("1", "true"):
                flag("check-part-weight", label)
        if script_sizes and (not base_sizes or any(
                abs(size * .58 - base_sizes[0] * .75) > .02 for size in script_sizes)):
            flag("check-script-size", label)
    for name, values in sizes.items():
        if name != "untyped" and len(values) > 1:
            flag("inconsistent-role-size", name)
    if typed != len(labels):
        issues.insert(0, ["missing-role", "Use AF.paper() before drawing. Check raw labels."])
    with pymupdf.open(pdf) as document:
        page = document[0]
        spans = [span for block in page.get_text("dict", flags=pymupdf.TEXTFLAGS_TEXT)["blocks"]
                 for line in block.get("lines", []) for span in line["spans"] if span["text"].strip()]
        if labels and not spans:
            flag("no-extractable-text")
        for span in spans:
            if span["color"] == 0xFFFFFF and reverse[span["text"].strip()] > 0:
                reverse[span["text"].strip()] -= 1
                continue
            if span["color"] != 0:
                flag("pdf-nonblack", span["text"])
        for face in sorted({s["font"] for s in spans}):
            if not face.startswith(("MicrosoftYaHei", "Arial", "TimesNewRoman")):
                flag("check-pdf-substitution", face)
        for font in page.get_fonts():
            if font[1] == "n/a" or font[2] == "Type3":
                flag("check-pdf-embedding", font[3])
    return dict(labels=len(labels), typed=typed, scripts=script_count,
                base_pt={k: sorted(v) for k, v in sizes.items()},
                issues=dict(Counter(i[0] for i in issues)), warnings=issues)
