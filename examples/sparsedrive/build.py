"""Build both SparseDrive figures from the same vector drawing."""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills" / "academic-figures" / "scripts"))
import framework


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for both language versions")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    drawing = (HERE / "draw.js").read_text(encoding="utf-8")
    for lang in ("en", "zh"):
        dest = args.output / lang
        source = f"const language = '{lang}';\n" + drawing
        review = framework.build(source, HERE, dest, 182.0)["review"]
        if "native_error" in review:
            raise SystemExit(f"PowerPoint export failed. See {dest / 'review.json'}")


if __name__ == "__main__":
    main()
