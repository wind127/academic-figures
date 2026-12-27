"""Exercise the local review workflow with two small diagrams and no model calls."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import studio


def put(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf8")


class StudioTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name) / "job"
        # Replace only the randomness, not the sheet composer or the verifier.
        with patch.object(studio.secrets, "randbelow", side_effect=[106041, 231584]):
            self.job = studio.start(self.work, ["concept", "framework"])
        self.plan = {
            "paper": "synthetic",
            "roles": {"vessel": "Vessel"},
            "example": {"tag": "Amber", "units": 7},
            "concept": {
                "proof": "206041", "lesson": "Align the before and after quantities.",
                "question": "Which sample remains?", "source": "Teaching example A",
                "layout": "Horizontal comparison", "alternative": "Two rows",
                "reason": "Compare the quantities at the same height."
            },
            "framework": {
                "proof": "331584", "lesson": "Keep the same vessel through the branch.",
                "question": "Where does the mixture go?", "source": "Teaching example B",
                "layout": "Vertical sequence", "alternative": "Two columns",
                "reason": "Keep the input and output on the same axis."
            }
        }
        self.brief = self.work / "plan.json"
        self.decisions = self.work / "decisions.json"
        put(self.brief, self.plan)

    def test_width_and_sample_identity(self):
        for width in (49.99, 400.1, float("nan")):
            with self.assertRaisesRegex(ValueError, "between 50 and 400"):
                studio.start(self.work.parent / "bad-width", ["concept"], width)
        job = studio.read(self.work / "job.json")
        job["guides"]["concept"]["original"] = job["guides"]["framework"]["original"]
        put(self.work / "job.json", job)
        with self.assertRaisesRegex(ValueError, "Sample changed"):
            studio.design(self.work)

    def test_sample_receipts_and_observation(self):
        spec = studio.read(self.work / "job.json")
        self.assertEqual(set(self.job["open_images"]), {"concept-guide.png", "framework-guide.png"})
        for kind, item in spec["guides"].items():
            self.assertEqual(item["original"], studio.digest(
                studio.HERE / "assets" / "standards" / studio.SAMPLES[kind]))
            self.assertEqual(item["sha256"], studio.digest(self.work / item["file"]))
        for bad in [None, self.plan["framework"]["proof"], "not a receipt"]:
            broken = studio.read(self.brief)
            if bad is None:
                del broken["concept"]["proof"]
            else:
                broken["concept"]["proof"] = bad
            put(self.brief, broken)
            with self.assertRaisesRegex(ValueError, "concept-guide.png"):
                studio.design(self.work)
        self.plan["concept"]["lesson"] = "   "
        put(self.brief, self.plan)
        with self.assertRaisesRegex(ValueError, "lesson"):
            studio.design(self.work)
        self.assertFalse((self.work / "input").exists())

    def test_replaced_sample_and_existing_job(self):
        with self.assertRaises(FileExistsError):
            studio.start(self.work, ["step"])
        (self.work / "concept-guide.png").write_bytes((self.work / "framework-guide.png").read_bytes())
        with self.assertRaisesRegex(ValueError, "sheet changed"):
            studio.design(self.work)

    def test_unsupported_drawio_is_a_warning(self):
        report = {"native": {}, "typography": {"issues": {}}, "paths": {"status": "pass"},
                  "drawio_error": "Unsupported image",
                  "visual": {"warnings": [], "issues": []}}
        blocked, _, warnings, _ = studio.problems(self.work, report)
        self.assertFalse(blocked)
        self.assertEqual(warnings, [["drawio_error", "Unsupported image"]])

    def test_reject_duplicate_plans_and_invalid_conditions(self):
        for attr in ("layout", "question"):
            broken = studio.read(self.brief)
            broken["framework"][attr] = "  " + self.plan["concept"][attr]
            put(self.brief, broken)
            with self.assertRaisesRegex(ValueError, attr):
                studio.design(self.work)
        broken = self.plan["concept"]
        broken["alternative"] = broken["layout"]
        put(self.brief, self.plan)
        with self.assertRaisesRegex(ValueError, "distinct layout"):
            studio.design(self.work)
        broken["alternative"] = "Split rows"
        self.plan["example"] = {"bad": [1, 2]}
        put(self.brief, self.plan)
        with self.assertRaisesRegex(ValueError, "scalar"):
            studio.design(self.work)
        del self.plan["example"]
        put(self.brief, self.plan)
        with self.assertRaisesRegex(ValueError, "separate"):
            studio.design(self.work)
        self.plan["separate"] = "Different applications need different samples."
        put(self.brief, self.plan)
        studio.design(self.work)
        self.plan["roles"]["vessel"] = "Pump"
        put(self.brief, self.plan)
        with self.assertRaisesRegex(ValueError, "registered roles"):
            studio.design(self.work)

    def test_divider_requires_a_reason_for_each_current_candidate(self):
        work = self.work.parent / "interface"
        with patch.object(studio.secrets, "randbelow", return_value=106041):
            studio.start(work, ["concept"])
        put(work / "plan.json", {"paper": "synthetic", "concept": dict(
            self.plan["concept"], question="Which phase contains the sample?",
            layout="Layers", alternative="Separate panels",
            reason="Keep both phases adjacent at their interface.")})
        src = work / "concept.js"
        src.write_text("""
const W=720,H=420; AF.paper();
AF.label(360,30,"Air","panel");
line(24,56,696,56,"#91a7bb",1.5);
AF.label(170,82,"Water","module");
AF.label(550,82,"Sample","module");
circle(550,122,12,"#ddd","black",1);
""", encoding="utf8")
        with patch.object(studio.secrets, "randbelow", return_value=432100):
            render = studio.draw(work, "concept", src)
        self.assertEqual(render["blocked"], [])
        rows = render["dividers"]
        self.assertIsInstance(rows, list)
        self.assertEqual([r["orientation"] for r in rows], ["horizontal"])
        folder = work / render["edition"]
        self.assertEqual(studio.read(folder / "inspection.json")["dividers"], rows)
        self.assertEqual(studio.read(folder / "review.json")["visual"]["dividers"], rows)

        answer = {"edition": render["edition"], "proof": "532100",
                  "trace": "The sample lies below the surface, in water.",
                  "countercheck": "Moving it above the surface puts it in air.",
                  "visual": "The sample mark is clear of the labels.",
                  "ports": "The scene has no directional transfers."}
        key = rows[0]["id"]
        reason = "The line marks the air-water interface used to locate the sample."
        for invalid in ({}, {"exception": reason}, {"divider_reasons": {"old": reason}},
                        {"divider_reasons": {key: reason, "old": reason}},
                        {"divider_reasons": {key: "ok"}}):
            with self.subTest(invalid=invalid):
                put(work / "decisions.json", {"concept": {**answer, **invalid}})
                with self.assertRaisesRegex(ValueError, "divider"):
                    studio.finish(work)
                self.assertFalse((work / "approved.json").exists())

        answer["divider_reasons"] = {key: reason}
        put(work / "decisions.json", {"concept": answer})
        studio.finish(work)
        approved = studio.read(work / "approved.json")["figures"]["concept"]
        self.assertEqual(approved["dividers"], rows)
        self.assertEqual(approved["reading"], answer)

    def test_two_renders_bind_receipts_example_and_files(self):
        start = """
const W=600,H=350; AF.paper();
AF.entity("vessel","container",r=>rect(60,40,130,55,r.fill,r.color,2));
AF.label(125,67,sharedExample.tag,"module");
"""
        sources = [start + """
rect(375,40,130,55,"white","black",2);
AF.label(440,67,sharedExample.units+" units","module");
arrow(190,67,375,67);
AF.checkPaths({nodes:{a:[60,40,130,55],b:[375,40,130,55]},edges:[["a","b"]]});
""", start + """
circle(125,245,45,"white","black",2);
AF.label(125,245,"Bin "+sharedExample.units,"module");
arrow(125,95,125,200);
AF.checkPaths({nodes:{a:[60,40,130,55],b:[125,245,45]},edges:[["a","b"]]});
"""]
        answers = {"together": "Amber is carried through both sequences."}
        for i, kind in enumerate(("concept", "framework")):
            src = self.work / (kind + ".js")
            src.write_text(sources[i], encoding="utf8")
            with patch.object(studio.secrets, "randbelow", return_value=432100+i):
                render = studio.draw(self.work, kind, src)
            tag = render["edition"]
            self.assertEqual(render["blocked"], [])
            self.assertEqual(render["paths"], 1)
            svg = (self.work / tag / "figure.svg").read_text("utf8")
            self.assertIn("Amber", svg)
            self.assertIn("7 units" if i == 0 else "Bin 7", svg)
            answers[kind] = {
                "edition": tag, "proof": str(532100+i),
                "trace": "Vessel to result via one arrow.",
                "countercheck": "A different amount changes the destination label.",
                "visual": "Both number and item label can be read."
            }
            for after in [None, self.plan[kind]["proof"]]:
                with self.assertRaisesRegex(ValueError, "proof.png"):
                    studio.draw(self.work, kind, src, after=after)
            self.assertEqual(len(studio.versions(self.work, kind)), 1)
        put(self.decisions, answers)

        # A valid observation and code for one proof cannot approve the other.
        for field in ("proof", "trace", "countercheck", "visual", "together"):
            bad = studio.read(self.decisions)
            if field == "together":
                del bad[field]
            elif field == "proof":
                bad["concept"]["proof"] = bad["framework"]["proof"]
            else:
                bad["concept"][field] = " "
            put(self.decisions, bad)
            with self.assertRaisesRegex(ValueError, field):
                studio.finish(self.work)
            put(self.decisions, answers)

        original = self.brief.read_bytes()
        self.plan["example"]["units"] += 1
        put(self.brief, self.plan)
        with self.assertRaisesRegex(ValueError, "Plan or input"):
            studio.finish(self.work)
        self.brief.write_bytes(original)

        folder = self.work / answers["concept"]["edition"]
        for name in ["proof.png", "figure.pptx", "figure.svg", "figure.drawio", "review.json", "draw.js"]:
            with self.subTest(name=name):
                f = folder / name
                original = f.read_bytes()
                f.write_bytes(original + b"changed")
                try:
                    with self.assertRaisesRegex(ValueError, "changed"):
                        studio.finish(self.work)
                    self.assertFalse((self.work / "approved.json").exists())
                finally:
                    f.write_bytes(original)

        # A mistaken re-indexing must not attach a different recipe to the same export.
        ins = folder / "inspection.json"
        saved = ins.read_bytes()
        src = folder / "draw.js"
        original = src.read_bytes()
        src.write_bytes(original + b"\n")
        rec = studio.read(ins)
        rec["files"]["draw.js"] = studio.digest(src)
        put(ins, rec)
        with self.assertRaisesRegex(ValueError, "Selected recipe"):
            studio.finish(self.work)
        src.write_bytes(original)
        ins.write_bytes(saved)
        # Re-indexing a changed draw.io file must still fail against mapping.json.
        drawing = folder / "figure.drawio"
        original = drawing.read_bytes()
        drawing.write_bytes(original + b" ")
        rec = studio.read(ins)
        rec["files"][drawing.name] = studio.digest(drawing)
        put(ins, rec)
        with self.assertRaisesRegex(ValueError, "does not match its export"):
            studio.finish(self.work)
        drawing.write_bytes(original)
        del rec["files"][drawing.name]
        put(ins, rec)
        with self.assertRaisesRegex(ValueError, "does not match its export"):
            studio.finish(self.work)
        ins.write_bytes(saved)
        summary = studio.finish(self.work)
        approved = studio.read(self.work / summary["record"])
        self.assertEqual(approved["status"], "self-reviewed")
        self.assertEqual(approved["shared"]["examples"]["shared"]["status"], "match")
        self.assertEqual(approved["shared"]["unused"], [])
        for kind, entry in approved["figures"].items():
            self.assertEqual(entry["reading"], answers[kind])
            self.assertEqual(set(entry["files"]), set(studio.FILES))
            self.assertIn("figure.drawio", entry["files"])
            for name, sha in entry["files"].items():
                self.assertEqual(studio.digest(self.work / entry["edition"] / name), sha)


if __name__ == "__main__":
    unittest.main()
