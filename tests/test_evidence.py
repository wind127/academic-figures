"""Synthetic coordinate fixtures, never measurements."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import compose
import evidence
import framework

CSV = "id,series,x,y\na,A,0,2\nb,A,1,NA\nc,A,3,4\nd,B,0,3\ne,B,3,1\n"
JS = """const W=860,H=420;
plots.series({id:'test',x:108,y:25,w:510,h:310,kind:'line',keys:['A','B'],data:rows,
 xTicks:[0,1,2,3],yTicks:[0,1,2,3,4],xLabel:'时长（秒）',yLabel:'距离（米）',legend:[677,40]});"""


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.data = self.home/"data.csv"
        self.data.write_text(CSV, encoding="utf8")
        self.axes = self.home/"axes.json"
        self.axes.write_text(json.dumps({"test":["时长（秒）","距离（米）"]}),encoding="utf8")
        self.out = self.home/"out"

    def fixture(self, code=JS):
        svg, meta = compose.run(code, self.home, 182)
        self.out.mkdir()
        for f, content in [("figure.svg",svg), ("draw.js",code), ("figure.png",""), ("figure.pdf","")]:
            (self.out/f).write_bytes(content.encode())
        meta["outputs"] = {n:hashlib.sha256((self.out/n).read_bytes()).hexdigest()
                           for n in ["figure.svg","figure.pdf","figure.png"]}
        (self.out/"mapping.json").write_text(json.dumps(meta), encoding="utf8")

    def test_no_source_no_export(self):
        empty = self.home/"empty"
        empty.mkdir()
        with self.assertRaisesRegex(ValueError, "verified data.csv"):
            compose.build(JS.replace("data:rows", "data:[{id:'1',series:'A',x:0,y:0},{id:'2',series:'B',x:1,y:1}]"),
                          empty, self.out, 182)
        self.assertFalse((self.out/"figure.svg").exists())

    def test_ties_keep_coordinates(self):
        self.data.write_text(CSV.replace("B,0,3", "B,0,2"), encoding="utf8")
        self.fixture(JS)
        self.assertEqual(evidence.check(self.home, self.out)["records"], 5)
        nodes = {n.get("id"): n for n in evidence.xml.parse(self.out/"figure.svg").iter()}
        circle = nodes["test-s0-r0"][0]
        triangle = nodes["test-s1-r0"][0]
        self.assertGreater(float(circle.get("r")), float(triangle.get("d").split("l")[1].split()[0]))

    def test_gaps(self):
        self.fixture()
        self.assertEqual(evidence.check(self.home, self.out)["records"], 5)
        self.axes.write_text(json.dumps({"test":["时长","距离"]}),encoding="utf8")
        with self.assertRaisesRegex(ValueError, "unit"):
            evidence.check(self.home, self.out)

    def test_series_dropped(self):
        self.fixture(JS.replace(",'B'", "").replace("data:rows","data:rows.slice(0,3)"))
        with self.assertRaisesRegex(ValueError, "Missing 2"):
            evidence.check(self.home, self.out)

    def test_shift_point(self):
        self.fixture(JS.replace("data:rows","data:rows.map(d=>d.id=='a'?{...d,y:3}:d)"))
        with self.assertRaisesRegex(ValueError,"mapping"):
            evidence.check(self.home, self.out)

    def test_heat(self):
        self.data.write_text("id,row,col,value\na,X,Y,79\nb,X,Z,NA\n",encoding="utf8")
        self.axes.write_text(json.dumps({"heat":["行","列","%"]}),encoding="utf8")
        code = """const W=840,H=420;
plots.heat({id:'heat',x:120,y:45,w:530,h:285,data:rows,rowKeys:['X'],colKeys:['Y','Z'],
 rowTitle:'行',colTitle:'列',unit:'%',ticks:[0,25,50,75,100]});"""
        export = framework.build(code, self.home, self.out)
        self.assertEqual(export["evidence"]["records"], 2)
        self.assertFalse(export["review"].get("native_error"), export["review"])
        self.assertNotIn("nonblack", export["review"]["typography"]["issues"])
        self.assertNotIn("pdf-nonblack", export["review"]["typography"]["issues"])
        drawing = self.out/"figure.drawio"
        drawing.write_bytes(drawing.read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "figure.drawio"):
            evidence.check(self.home, self.out)

    def test_interval(self):
        self.data.write_text("id,series,x,y,lo,hi\na,A,1,1,0,2\nb,B,2,2,1,3\n",encoding="utf8")
        self.fixture(JS.replace("'line'","'interval'"))
        self.assertEqual(evidence.check(self.home, self.out)["records"], 2)

    def test_wrong_series(self):
        self.fixture(JS.replace("data:rows","data:rows.map(d=>({...d,series:d.series=='A'?'B':'A'}))"))
        with self.assertRaisesRegex(ValueError, "wrong series"):
            evidence.check(self.home, self.out)


if __name__ == "__main__":
    unittest.main()
