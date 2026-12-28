"""Rebuild both original SAM illustrations from this checkout. No inference or downloads."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import framework


def build(target, language):
    target.mkdir(exist_ok=False, parents=True)
    for kind, height in (("concept", 804), ("framework", 1070)):
        source = (
            "const sharedExample = AF.example('shared', "
            '{"eyeX": 118, "eyeY": -79, "secondX": -79, "secondY": -48});\n'
            f"const W=1800,H={height};\nAF.paper();\n"
            f"const chinese={str(language == 'zh').lower()};\n"
            + (HERE / "butterfly.js").read_text(encoding="utf8")
            + (HERE / (kind + ".js")).read_text(encoding="utf8")
        )
        folder = target / kind
        report = framework.build(source, HERE / "input", folder, 182)
        review = report["review"]
        if (framework.style_issues(review) or "native_error" in review or
                "drawio_error" in review or review["paths"]["status"] != "pass" or
                report["outside"] or report["text_pairs_to_review"]):
            raise SystemExit(f"Inspect {folder / 'review.json'} before use.")
        print(f"{kind}  {review['paths']['checked']} checked connections  {folder}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="New directory for drafts and review files")
    parser.add_argument("--language", choices=["en", "zh"], default="en")
    args = parser.parse_args()
    build(args.target, args.language)
