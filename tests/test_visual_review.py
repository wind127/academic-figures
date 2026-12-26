"""Regression coverage for full-layout signals using the shipped SVG writer."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import compose
from visual_review import inspect_svg


PANELS = """
for (const [i,color] of ['green','orange','purple'].entries()) {
  AF.panel(10+400*i, 10, 380, 580, 'Stage '+(i+1), color);
}
"""


class VisualReviewTests(unittest.TestCase):
    def check(self, script):
        svg, _ = compose.run("const W=1200,H=600; AF.paper();\n" + script,
                             ROOT / "tests" / "empty", 182)
        return self.inspect(svg)

    def inspect(self, svg):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "drawing.svg"
            f.write_text(svg, encoding="utf-8")
            return inspect_svg(f)

    def test_panel_and_one_missing_edge(self):
        svg, _ = compose.run("const W=1200,H=600; AF.paper();\n"+PANELS,
                             ROOT / "tests" / "empty", 182)
        self.assertEqual(self.inspect(svg)["issues"], [])
        result = self.inspect(svg.replace('stroke-dasharray="9 6"', 'stroke-dasharray="none"', 1))
        self.assertEqual(result["stats"]["columns"], 3)
        self.assertEqual(len(result["issues"]), 1)
        self.assertIn("dashed", result["issues"][0])

    def test_custom_cards_with_decorative_dividers(self):
        report = self.check("""
        for (const x of [10,410,810]) {
            group('stage-'+x,()=>{
              rect(0,0,380,580,'#EEF1F2');
              rect(0,0,12,65,'#1D4066');
              rect(8,65,364,508,'#fff','#778899',2,12);
              AF.label(190,32,'Stage '+x,'panel');
              line(8,90,370,90,'black',2,'9 6');
            }, 'translate('+x+' 10)');
        }
        """)
        self.assertEqual(len(report["issues"]), 3)
        self.assertTrue(all("paper tint" in s and "dashed" in s for s in report["issues"]))

    def test_unframed_scene_is_legal(self):
        result = self.check("""
        for (const x of [10,410,810]) {
            rect(x,10,380,580,'#D1EEFF');
            rect(x+16,200,350,40,'white');
            AF.label(x+190,40,'Horizon','panel');
            circle(x+190,128,45,'#FFC857');
        }
        """)
        self.assertEqual(result["stats"]["columns"], 0)
        self.assertEqual(result["issues"], [])

    def test_whole_route_not_just_bends(self):
        result = self.check(PANELS + """
        arrow(200,150,200,320);
        arrow(600,320,600,150);
        arrow(1000,150,1000,320);
        AF.checkPaths({nodes:{inlet:[950,100,100,50],outlet:[950,320,100,60]},
                       edges:[['inlet','outlet']]});
        """)
        self.assertEqual(result["stats"]["column_directions"], ["down","up","down"])
        self.assertEqual(result["stats"]["columns_with_endpoints"], 1)
        self.assertIn("reverse", str(result["warnings"]))
        self.assertIn("1/3", str(result["warnings"]))
        self.assertEqual(result["issues"], [])

    def test_advisory_signals(self):
        report = self.check(PANELS + """
        group('dense',()=>{
            for(let i=0;i<20;++i) AF.label(490+i%4*70,175+Math.floor(i/4)*50,i,'note');
        });
        for(let i=0;i<5;++i) AF.label(200,100+i*50,'Line '+i,'panel');
        arrow(230,480,450,480);
        """)
        self.assertEqual(report["issues"], [])
        self.assertIn("panel labels", str(report["warnings"]))
        self.assertIn("dense", str(report["warnings"]))
        self.assertIn("AF.checkPaths", str(report["warnings"]))

    def test_design_icons_and_repeated_entities(self):
        glyph = '<rect width="10" height="10" fill="blue"/>'
        scene = ('<svg viewBox="0 0 500 400">' +
                 ''.join(f'<g data-af-entity="signal">{glyph*4}<text>{i}</text></g>'
                         for i in range(3)) + '</svg>')
        self.assertIn("repeats", str(self.inspect(scene)["warnings"]))
        self.assertEqual(self.inspect(scene.replace(glyph*4, glyph))["warnings"], [])

    def test_unsafe_or_broken_input(self):
        for data in ['<!DOCTYPE svg><svg/>', '<svg', '<svg viewBox="0 0 0 0"/>']:
            self.assertTrue(self.inspect(data)["issues"])

    def test_distributed_scenes(self):
        for folder in ["sparsedrive", "et-bert"]:
            report = inspect_svg(ROOT / "examples" / folder / "figure.svg")
            self.assertEqual(report["issues"], [])
            self.assertEqual(report["stats"]["columns"], 3)


if __name__ == "__main__":
    unittest.main()
