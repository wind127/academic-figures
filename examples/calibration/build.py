"""Rebuild the synthetic teaching example with the keyed heatmap input schema."""
import argparse
import csv
import subprocess
import sys
from collections import Counter
from pathlib import Path


def build(output):
    here = Path(__file__).resolve().parent
    scripts = here.parents[1] / "skills" / "academic-figures" / "scripts"
    with (here / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.DictReader(stream, strict=True))

    totals = Counter()
    for r in records:
        totals[r["stage"], r["actual"]] += int(r["count"])
    if not totals or min(totals.values()) <= 0:
        raise ValueError("Each stage and actual class needs a positive row total")

    output.mkdir(parents=True, exist_ok=False)
    table = output / "input"
    table.mkdir()
    with (table / "data.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, [*records[0], "row", "col", "value"])
        writer.writeheader()
        for r in records:
            total = totals[r["stage"], r["actual"]]
            writer.writerow(dict(r, row=r["actual"], col=r["predicted"],
                                 value=100 * int(r["count"]) / total))

    # The original recipe separately recomputes percentages from the counts.
    subprocess.run([sys.executable, scripts / "compose.py", here / "draw.js",
                    table, output / "result", "182"], check=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path, help="New output directory")
    build(cli.parse_args().output)
