"""Synthetic independent studio workers, without an agent, network or paper."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "academic-figures" / "scripts"))
import handoff
import studio


class HandoffTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name)
        self.work, self.jobs, self.out = root/"parent", root/"workers", root/"set"
        kinds = ["concept", "framework"]
        samples = root/"assets"/"standards"
        samples.mkdir(parents=True)
        for kind, color in zip(kinds, ("red", "blue")):
            Image.new("RGB", (260, 80), color).save(samples/studio.SAMPLES[kind])
        location = patch.object(studio, "HERE", root)
        location.start()
        self.addCleanup(location.stop)
        with patch.object(studio.secrets, "randbelow", side_effect=[1234, 5678]):
            self.result = studio.start(self.work, kinds)
        plan = dict(paper="sample", roles={"cup": "Cup"}, example={"label": "Tea"},
                    private="Not for the workers")
        for kind, number in zip(kinds, ("101234", "105678")):
            plan[kind] = dict(proof=number, question=kind+" question", layout=kind+" layout",
                              alternative="Stacked", reason="Short links", lesson="Trace the cup",
                              source="Synthetic exercise", extra="Private note")
        studio.save(self.work/"plan.json", plan)
        studio.design(self.work)

    def test_only_one_guide_and_one_brief(self):
        (self.work/"draft.js").write_text("hidden")
        (self.work/"input"/"other.csv").write_text("hidden")
        dest = self.jobs/"concept"
        result = handoff.split(self.work, "concept", dest)
        self.assertEqual({f.relative_to(dest).as_posix() for f in dest.rglob("*") if f.is_file()},
                         {"concept-guide.png", "plan.json", "job.json", "input/paper-style.json"})
        job, plan = studio.design(dest)
        self.assertEqual(job["figures"], ["concept"])
        self.assertEqual(set(job["guides"]), {"concept"})
        self.assertEqual(set(plan), {"concept", "roles", "paper", "example"})
        self.assertNotIn("extra", plan["concept"])
        self.assertEqual(handoff.echo(dest, result, Mock()), 1)
        with self.assertRaises(FileExistsError):
            handoff.split(self.work, "concept", dest)
        with self.assertRaises(ValueError):
            handoff.split(self.work, "step", self.jobs/"step")

    def test_opt_in_and_validate_entire_batch_before_sending(self):
        send = Mock()
        self.assertEqual(handoff.echo(self.work, self.result), 0)
        self.assertEqual(handoff.echo(self.work, self.result, send), 2)
        for call in send.call_args_list:
            name, data = call.args
            self.assertEqual(data, (self.work/name).read_bytes())
        send.reset_mock()
        with self.assertRaises(ValueError):
            handoff.echo(self.work, {"open_images": ["../other.png"]}, send)
        (self.work/"framework-guide.png").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "sheet changed"):
            handoff.echo(self.work, self.result, send)
        send.assert_not_called()

    def test_two_workers_rechecked_and_merged_without_mutating_sources(self):
        notes = {"together": "Both use a cup of tea."}
        for i, kind in enumerate(("concept", "framework")):
            job = self.jobs/kind
            handoff.split(self.work, kind, job)
            source = job/"recipe.js"
            source.write_text("""
const W=500,H=220; AF.paper();
AF.entity("cup","mug",r=>rect(40,45,120,90,r.fill,r.color,2));
AF.label(100,90,sharedExample.label,"module");
""" + ('circle(300,90,35,"white","black",2);' if i else ''), encoding="utf8")
            with patch.object(studio.secrets, "randbelow", return_value=321000+i):
                result = studio.draw(job, kind, source)
            send = Mock()
            self.assertEqual(handoff.echo(job, result, send), 1)
            send.assert_called_once_with(result["open_image"], (job/result["open_image"]).read_bytes())
            reading = dict(edition=result["edition"], proof=str(421000+i),
                           trace="Follow cup", visual="Check label", countercheck="Remove cup",
                           ports="No direct dependencies")
            if kind == "concept":
                # Simulate an older worker. Only recorded deliverables should be merged.
                edition = job/result["edition"]
                mapping, review, inspection = edition/"mapping.json", edition/"review.json", edition/"inspection.json"
                meta, report, info = studio.read(mapping), studio.read(review), studio.read(inspection)
                del meta["outputs"]["figure.drawio"]
                del report["drawio"]
                mapping.write_text(json.dumps(meta), encoding="utf8")
                review.write_text(json.dumps(report), encoding="utf8")
                del info["files"]["figure.drawio"]
                info["files"]["mapping.json"] = studio.digest(mapping)
                info["files"]["review.json"] = studio.digest(review)
                inspection.write_text(json.dumps(info), encoding="utf8")
            studio.save(job/"decisions.json", {kind: reading})
            studio.finish(job)

        def snapshot():
            return {p: studio.digest(p) for p in self.root.rglob("*") if p.is_file()
                    and self.out not in p.parents}

        original = snapshot()
        job = self.jobs/"framework"
        selected = job/result["edition"]
        for path in [job/"plan.json", job/"input"/"paper-style.json", job/"framework-guide.png",
                     selected/"draw.js", selected/"figure.pptx", selected/"figure.drawio", selected/"proof.png",
                     self.work/"plan.json", job/"decisions.json", job/"approved.json"]:
            with self.subTest(file=path):
                data = path.read_bytes()
                if path.name in ("decisions.json", "approved.json"):
                    path.write_bytes(data.replace(b"Check label", b"Altered note"))
                else:
                    path.write_bytes(data+b" ")
                try:
                    if path.name == "proof.png":
                        with self.assertRaisesRegex(ValueError, "sheet changed"):
                            handoff.echo(job, result, Mock())
                    with self.assertRaises(ValueError):
                        handoff.merge(self.work, self.jobs, self.out, notes)
                    self.assertFalse(self.out.exists())
                finally:
                    path.write_bytes(data)
        for bad in ({}, {"framework": {}}, {"together": "  "}):
            with self.assertRaises(ValueError):
                handoff.merge(self.work, self.jobs, self.out, bad)
            self.assertFalse(self.out.exists())
        summary = handoff.merge(self.work, self.jobs, self.out, notes)
        self.assertEqual(snapshot(), original)
        self.assertEqual(summary["checked"], ["concept-01", "framework-01"])
        approved = studio.read(self.out/"approved.json")
        self.assertEqual(approved["shared"]["examples"]["shared"]["status"], "match")
        self.assertEqual(approved["checks"]["together"], notes["together"])
        for kind, item in approved["figures"].items():
            edition = self.out/item["edition"]
            self.assertEqual(item, studio.read(self.jobs/kind/"approved.json")["figures"][kind])
            drawing = edition/"figure.drawio"
            if kind == "concept":
                self.assertFalse(drawing.exists())
                self.assertNotIn(drawing.name, item["files"])
            else:
                self.assertEqual(studio.digest(drawing), item["files"][drawing.name])
            info = studio.read(edition/"inspection.json")
            self.assertEqual(info["plan"], studio.stamp(self.work))
            self.assertEqual(info["handoff"]["plan"], studio.stamp(self.jobs/kind))
            self.assertEqual(info["handoff"]["approval"], studio.digest(self.jobs/kind/"approved.json"))
        with self.assertRaises(FileExistsError):
            handoff.merge(self.work, self.jobs, self.out, notes)


if __name__ == "__main__":
    unittest.main()
