"""Check native draw.io objects, geometry, safe inputs and export bookkeeping."""
import base64
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from urllib.parse import unquote
import zlib

from defusedxml import ElementTree as xml
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import compose
import drawio
import editable


class DrawioTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.source = self.work / "figure.svg"
        self.dest = self.work / "figure.drawio"

    def convert(self, body):
        self.source.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="10 20 400 300">'
            + body + '</svg>', encoding="utf8")
        self.assertEqual(editable.convert(self.source, self.dest), self.dest)
        root = xml.parse(self.dest).getroot()
        self.assertEqual(root.tag, "mxfile")
        model = root.find("./diagram/mxGraphModel")
        self.assertEqual((model.get("pageWidth"), model.get("pageHeight")), ("400", "300"))
        cells = model.findall("./root/mxCell")
        ids = [c.get("id") for c in cells]
        self.assertEqual(ids[:2], ["0", "1"])
        self.assertEqual(len(ids), len(set(ids)))
        for cell in cells[1:]:
            self.assertIn(cell.get("parent"), ids)
        return cells[2:]

    def test_groups_waypoints_and_attached_arrow(self):
        body, _ = compose.run("""const W=400,H=300;
            group('io',()=>{
              rect(0,0,40,20,'white','#002233',1,4);
              circle(105,50,15,'#fdc');
              AF.route([[40,10],[70,10],[70,50],[90,50]], {tip:8,sw:2,dash:'6 4'});
            },'translate(30 40) scale(2)');""", self.work, 182)
        group, box, circle, edge = self.convert(body.split(">", 1)[1].rsplit("</svg>", 1)[0])
        self.assertEqual(group.get("style"), "group;")
        self.assertEqual(group[0].get("x"), "20")
        self.assertEqual(group[0].get("y"), "20")
        self.assertEqual(box[0].get("width"), "80")
        self.assertIn("rounded=1", box.get("style"))
        self.assertIn("shape=ellipse", circle.get("style"))
        self.assertEqual(edge.get("parent"), group.get("id"))
        self.assertEqual(edge.get("edge"), "1")
        self.assertEqual(edge.get("source"), box.get("id"))
        self.assertEqual(edge.get("target"), circle.get("id"))
        self.assertIn("endArrow=block", edge.get("style"))
        self.assertIn("dashPattern=3 2", edge.get("style"))
        waypoints = edge.findall("mxGeometry/Array/mxPoint")
        self.assertEqual([(p.get("x"), p.get("y")) for p in waypoints], [("140","20"),("140","100")])

    def test_text_math_and_axis(self):
        label, group, axis, math = self.convert("""
          <text x="42" y="55" font-weight="bold">A &amp; B &lt; C</text>
          <g transform="rotate(-90 32 180)"><text x="32" y="180"
             text-anchor="middle" dominant-baseline="central">用时 (ms)</text></g>
          <text x="105" y="66"><tspan data-af-kind="v" font-family="Times New Roman,serif"
             font-style="italic">x&lt;b&gt;</tspan><tspan data-af-kind="sub"
             font-family="Times New Roman,serif" font-size="75%" font-style="normal"
             baseline-shift="-46%">2</tspan></text>""")
        self.assertEqual(label.get("value"), "A & B < C")
        self.assertIn("html=0", label.get("style"))
        self.assertIn("fontStyle=1", label.get("style"))
        self.assertEqual(axis.get("parent"), group.get("id"))
        self.assertEqual(axis.get("value"), "用时 (ms)")
        self.assertIn("rotation=270", axis.get("style"))
        self.assertIn("<i>x&lt;b&gt;</i>", math.get("value"))
        self.assertIn("<sub>2</sub>", math.get("value"))

    def test_bezier_is_one_custom_shape(self):
        shape, = self.convert('<path fill="#abcd12" d="M10 20 q20 30 40 50 C60 40 70 30 90 20Z"/>')
        self.assertEqual(shape.get("vertex"), "1")
        data = re.search(r"shape=stencil\(([^)]+)\)", shape.get("style"))[1]
        definition = xml.fromstring(unquote(zlib.decompress(base64.b64decode(data), -15).decode()))
        ops = definition.find("foreground/path")
        self.assertEqual([o.tag for o in ops], ["move", "quad", "curve", "close"])
        self.assertEqual(ops[2].get("x3"), "100")
        self.assertIn("fillColor=#ABCD12", shape.get("style"))

    def test_local_images_are_individual_objects(self):
        Image.new("RGB", (4, 4), "white").save(self.work / "frame.png")
        source, _ = compose.run("const W=400,H=300; frame(10,20,16,16);", self.work, 182)
        image = source.split(">", 1)[1].rsplit("</svg>", 1)[0]
        frame, icon = self.convert(image + """
            <svg data-asset="012" viewBox="0 0 10 10" x="100" y="100" width="90" height="90">
            <circle r="5" cx="5" cy="5" fill="#123"/></svg>""")
        self.assertIn("image=data:image/png,", frame.get("style"))
        self.assertIn("image=data:image/svg+xml,", icon.get("style"))

    def test_unsupported_input_is_not_published(self):
        for body in ('<image href="https://example.org/x" width="10" height="10"/>',
                     '<script/>', '<path d="M10 10 A2 2 0 0 0 40 40"/>',
                     '<text font-family="A;link=bad">bad</text>',
                     '<rect id="x"/><rect id="x"/>'):
            with self.subTest(body=body), self.assertRaises(ValueError):
                self.convert(body)
            self.assertFalse(self.dest.exists())
        self.dest.write_bytes(b"original")
        with self.assertRaises(FileExistsError):
            drawio.convert(self.source, self.dest)
        self.assertEqual(self.dest.read_bytes(), b"original")

    def test_existing_examples(self):
        for source in sorted((ROOT / "examples").glob("*/figure*.svg")):
            with self.subTest(example=source):
                dest = self.work / (source.parent.name + "-" + source.stem + ".drawio")
                drawio.convert(source, dest)
                doc = xml.parse(dest)
                labels = [c for c in doc.iter("mxCell") if c.get("value")]
                self.assertEqual(len(labels), len(xml.parse(source).findall(".//{*}text")))
                self.assertFalse(any("shape=image" in c.get("style", "") for c in doc.iter("mxCell")))
                self.assertGreater(len(labels), 0)

    def test_export_and_unsupported_effect(self):
        for name, effect in [("supported", ""), ("unsupported", ' opacity="0.5"')]:
            out = self.work / name
            src = f"""const W=400,H=300; raw('<rect width="60" height="20"{effect}/>');"""
            report = compose.build(src, self.work, out, 100)
            meta = json.loads((out/"mapping.json").read_text("utf8"))
            for ext in ("png", "pdf", "svg"):
                self.assertTrue((out/f"figure.{ext}").is_file())
            file = out / "figure.drawio"
            if effect:
                self.assertFalse(file.exists())
                self.assertIn("opacity", meta["drawio_error"])
                self.assertEqual(report["drawio_error"], meta["drawio_error"])
            else:
                self.assertEqual(meta["outputs"][file.name], hashlib.sha256(file.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
