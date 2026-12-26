"""Rendering geometry regressions. Inputs exercise the API only."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import compose
import evidence
import framework


CODE = """const W=800,H=480;
plots.series({id:'plot',data:rows,keys:['A','B'],kind:'line',
 x:100,y:30,w:650,h:360,xRange:[-1,3],xTicks:[0,1,2,3],yTicks:[0,1,2,3,4],
 xLabel:'输入',yLabel:'输出',caption:'(a) 对照',inward:true,legend:'inside',tickFont:'times'});"""


class ChartLayout(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        (self.base/"data.csv").write_text(
            "id,series,x,y\na,A,0,4\nb,A,3,0\nc,B,0,3\nd,B,3,1\n", encoding="utf8")

    def test_print_options(self):
        folder = self.base/"out"
        export = framework.build(CODE, self.base, folder)
        self.assertEqual(evidence.check(self.base, folder)["records"], 4)
        self.assertFalse(export["review"].get("native_error"))
        self.assertFalse(export["review"]["typography"]["issues"])
        nodes = {n.get("id"): n for n in evidence.xml.parse(folder/"figure.svg").iter()}
        self.assertAlmostEqual(float(nodes["plot-s0-r0"][0].get("cx")), 262.5)
        # The line crosses the lower right inset, although both endpoints lie outside it.
        self.assertLess(float(nodes["plot-inset"][0].get("y")), 70)
        self.assertGreater(float(nodes["plot-inset"][0].get("x")), 425)
        self.assertTrue(any(n.text == "(a) 对照" and float(n.get("y")) > 390
                            for n in nodes["plot"].iter()))
        self.assertTrue(any(n.get("x1")==n.get("x2")=="262.5" and n.get("y1")=="30"
                            and float(n.get("y2")) < 50 for n in nodes["plot"]))

    def test_no_space_stops_instead_of_covering_data(self):
        with self.assertRaisesRegex(Exception, "No clear inset"):
            compose.run(CODE.replace("w:650", "w:20"), self.base, 182)

    def test_axis_extent_rejects_omitted_tick(self):
        with self.assertRaisesRegex(Exception, "outside declared domain"):
            compose.run(CODE.replace("-1,3", "0,2"), self.base, 182)


if __name__ == "__main__":
    unittest.main()
