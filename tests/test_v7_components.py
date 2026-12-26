"""Geometry checks against the JS runtime and native drawing exporter."""
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

SKILL = Path(__file__).resolve().parents[1] / "skills" / "academic-figures"
sys.path.insert(0, str(SKILL / "scripts"))
import compose
import framework
import quickjs


class MethodComponents(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def draw(self, code):
        svg, meta = compose.run("const W=900,H=360; AF.paper();\n" + code, self.root, 90)
        return ET.fromstring(svg), meta

    def test_aligned_path_and_reversed_obligation(self):
        src = """
const nodes={a:[10,70,80,60],b:[160,90,90,50],c:[358,60,90,80]};
const boxes=Object.values(nodes).map(v=>AF.ports(...v));
boxes.forEach(o=>rect(o.x,o.y,o.w,o.h,'#ffffff'));
AF.spine(boxes,{across:true});
AF.checkPaths({nodes,edges:[['a','b'],['b','c']]});
"""
        _, meta = self.draw(src)
        self.assertEqual(meta["paths"]["status"], "pass")
        self.assertEqual([r["points"] for r in meta["routes"]],
                         [[[90, 110], [160, 110]], [[250, 110], [358, 110]]])
        _, bad = self.draw(src.replace("['b','c']", "['c','b']"))
        self.assertEqual(bad["paths"]["status"], "fail")

    def test_vertical_port(self):
        _, meta = self.draw("""
AF.spine([AF.ports(5,5,120,60),AF.ports(30,150,150,100)],
         {vertical:true,at:72});
""")
        self.assertEqual(meta["routes"][0]["points"], [[72, 65], [72, 150]])

    def test_change_cells(self):
        svg, _ = self.draw("""
const cells=AF.delta(70,40,120,80,[[0,1],[1,0]],[[0,0],[1,1]]);
for(const row of cells) for(const p of row) AF.label(p.cx,p.cy+130,p.state,'note');
""")
        self.assertEqual([n.text for n in svg.findall("{*}text")],
                         ["empty", "removed", "kept", "added"])
        self.assertEqual([n.get("fill") for n in svg.findall("{*}rect")],
                         ["#FFFFFF", "#FFDBAE", "#DAEBF9", "#D6EDE3"])
        marks = svg.findall("{*}line")
        self.assertEqual(len(marks), 3)
        self.assertTrue(all(n.get("stroke") == "#000000" for n in marks))
        self.assertEqual([n.get("x1") == n.get("x2") for n in marks], [False, False, True])

    def test_short_arc_over_wrap(self):
        svg, _ = self.draw("""
const a=AF.angle([250,150],[150,160],[150,140],60);
AF.label(a.mid[0],a.mid[1],a.degrees,'note');
""")
        note = svg.find("{*}text")
        self.assertAlmostEqual(float(note.text), 2 * math.degrees(math.atan(.1)))
        self.assertAlmostEqual(float(note.get("x")), 190)
        self.assertAlmostEqual(float(note.get("y")), 150)
        self.assertEqual(svg.find("{*}path").get("d").count("C"), 1)

    def test_invalid_geometry(self):
        for code in [
            "AF.spine([AF.ports(10,40,90,10),AF.ports(140,60,90,10)])",
            "AF.spine([AF.ports(160,50,50,50),AF.ports(30,50,50,50)])",
            "AF.spine([AF.ports(10,20,50,40),AF.ports(65,20,50,40)])",
            "AF.angle([0,0],[10,0],[20,0],8)",
            "AF.angle([0,0],[10,0],[0,20],14)",
            "AF.delta(40,40,180,180,[[1]],[[1,0]])",
            "AF.delta(40,40,180,180,[[2]],[[0]])",
        ]:
            with self.subTest(code=code), self.assertRaises(quickjs.JSException):
                self.draw(code)

    def test_guide_recipe_and_editable_arc(self):
        guide = (SKILL / "references/structure.md").read_text("utf-8")
        demo = next(s for s in re.findall(r"```js\n(.*?)```", guide, re.S) if "AF.delta(" in s)
        demo += "\nAF.angle([285,83],[350,83],[230,113],32);"
        out = self.root / "render"
        res = framework.build(demo, self.root, out, 90)
        self.assertEqual(res["review"]["paths"]["status"], "pass")
        self.assertNotIn("native_error", res["review"])
        self.assertTrue((out / "figure.pptx").is_file())
        self.assertTrue((out / "figure.png").is_file())


if __name__ == "__main__":
    unittest.main()
