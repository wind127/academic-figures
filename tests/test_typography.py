"""Tests for the static drawing API and the editable output, using the Skill runtime."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from defusedxml import ElementTree as xml
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import compose
import editable
import framework


class PaperTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)

    def svg(self, recipe, width=182):
        return compose.run("const W=1800,H=760;\n" + recipe, self.tmp, width)[0]

    def page(self, svg):
        path = self.tmp / "figure.svg"
        path.write_text(svg, encoding="utf8")
        editable.convert(path, self.tmp / "figure.pptx")
        return Presentation(self.tmp / "figure.pptx").slides[0].element

    def test_legacy_and_native_ink(self):
        old = self.svg("AF.label(90,80,'hi',28,false,'#456789')")
        self.assertIn('fill="#456789"', old)
        current = self.svg("""
          AF.paper(); AF.label(90,80,'hi',28,false,'#456789');
          text(100,200,'数据 12 MB','module',400,'#FF0000');
          AF.panel(400,100,400,280,'子图 A');
          AF.route([[120,80],[300,80]],{color:'#456789'});
        """)
        self.assertIn('stroke="#456789"', current)
        r = self.page(current)
        self.assertEqual(r.xpath(".//a:rPr/a:solidFill/a:srgbClr/@val"), ["000000"]*3)
        self.assertEqual(r.xpath(".//a:rPr/@sz"), ["800", "800", "960"])
        self.assertEqual(set(r.xpath(".//a:rPr/a:ea/@typeface")), {"Microsoft YaHei"})
        self.assertEqual(set(r.xpath(".//a:rPr/a:latin/@typeface")), {"Arial"})

    def test_sum_keeps_branch_color_off_the_operator(self):
        root = xml.fromstring(self.svg("AF.paper(); AF.sum(600,220,24,'#123456');"))
        self.assertEqual([e.get("stroke") for e in root], ["#123456", "#000000", "#000000"])

    def test_profile_is_per_recipe_and_sizes_are_print_pt(self):
        recipe = """AF.paper({note:8.25}); AF.label(900,80,'a','note');
                    AF.label(900,260,'b','note'); AF.label(900,540,'c','part');"""
        for width in (90, 182, 215):
            svg = xml.fromstring(self.svg(recipe, width))
            sizes = [round(float(t.get("font-size")) * width * 72 / 25.4 / 1800, 2) for t in svg]
            self.assertEqual(sizes, [8.25, 8.25, 10.13])
            self.assertEqual(svg[2].get("font-weight"), "700")
        self.assertNotIn('data-af-role', self.svg("text(100,300,'Hi')"))

    def test_single_textbox_with_real_scripts(self):
        elem = self.page(self.svg("""
          AF.paper();
          AF.label(900,300,['输出 ',{v:'x'},{sub:0},{math:' = 3 × '},
                      {v:'y'},{sup:2},{sub:'i',italic:true}],'module');
        """))
        self.assertEqual(len(elem.xpath(".//p:sp")), 1)
        self.assertEqual(elem.xpath(".//a:t/text()"), ["输出 ", "x", "0", " = 3 × ", "y", "2", "i"])
        self.assertEqual(elem.xpath(".//a:rPr/@i"), ["0","1","0","0","1","0","1"])
        self.assertEqual(elem.xpath(".//a:rPr/a:latin/@typeface"), ["Arial"]+["Times New Roman"]*6)
        self.assertEqual([int(v) > 0 for v in elem.xpath(".//a:rPr/@baseline")], [False,True,False])

        sizes = [int(v) for v in elem.xpath(".//a:rPr[@baseline]/@sz")]
        self.assertEqual([round(v*.58/100, 1) for v in sizes], [6.0]*3)

    def test_arbitrary_nested_svg_rejected(self):
        svg = self.svg("AF.paper();AF.label(200,90,[{v:'x'},{sub:2}]);")
        with self.assertRaises(ValueError):
            self.page(svg.replace('<tspan ', '<tspan dx="20" ',1))

    def test_export_audits_instead_of_silently_rewriting(self):
        review = framework.build("""
          const W=1600,H=700; AF.paper();
          AF.label(500,130,[{v:'x'},{sub:1},{math:' = 2'}],'module');
          AF.label(500,270,'F × C','note');
          AF.route([[100,400],[100,500],[370,500],[370,400]]);
          text(500,590,'MLP','note');
        """, self.tmp, self.tmp / "out", 182)["review"]
        self.assertEqual(review["typography"]["scripts"], 1)
        self.assertIn("use-inline-math", review["typography"]["issues"])
        self.assertIn("same-axis-detour", review["routes"]["warnings"][0]["issues"])
        self.assertTrue(framework.style_issues(review))
        self.assertTrue((self.tmp / "out" / "figure.pptx").is_file())


if __name__ == "__main__":
    unittest.main()
