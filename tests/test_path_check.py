"""Directed handoffs, using the actual in-memory compose SVG primitives."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import compose
import path_check


def render(recipe):
    return compose.run("const W=500,H=200;\n" + recipe, ROOT / "tests" / "empty", 182)[0]


class HandoffTests(unittest.TestCase):
    nodes = {"main": "注意力", "input": [20, 60, 40, 40], "sum": "add"}
    spec = {"nodes": nodes, "edges": [["main", "sum"], ["input", "sum"]]}
    scene = """
    group('注意力',()=>AF.chip(120,60,80,40,'main'));
    group('add',()=>AF.sum(260,80,10));
    rect(20,60,40,40,'white','black');
    """
    main = "arrow(201,80,249,80);"
    skip = "AF.route([[40,60],[40,10],[260,10],[260,69]]);"

    def test_two_inputs_and_one_missing(self):
        both = render(self.scene + self.main + self.skip)
        self.assertEqual(path_check.check(both, self.spec),
                         dict(status="pass", checked=2, issues=[]))
        bypass = render(self.scene + self.skip)
        self.assertEqual(path_check.check(bypass, self.spec)["issues"], ["missing arrow main -> sum"])
        self.assertEqual(path_check.check(both)["status"], "skipped")

    def test_reversed_shaft_and_absent_arrowhead(self):
        for code, reason in [("arrow(250,80,200,80);", "reversed"),
                             ("line(200,80,250,80);", "missing"),
                             ("AF.route([[200,80],[250,80]],{tip:0});", "missing")]:
            with self.subTest(code=code):
                svg = render(self.scene + code + self.skip)
                self.assertEqual(path_check.check(svg, self.spec)["issues"],
                                 [reason+" arrow main -> sum"])

    def test_missing_shaft_gap_and_detached_tip(self):
        svg = render(self.scene + self.main + self.skip)
        for broken in [svg.replace('x2="243.4"', 'x2="219"'),
                       svg.replace('y2="10"', 'y2="11"'),
                       svg.replace('x1="201"', 'x1="214"')]:
            self.assertNotEqual(svg, broken)
            self.assertEqual(path_check.check(broken, self.spec)["status"], "fail")
        self.assertEqual(path_check.check(svg, dict(self.spec, tolerance=0))["status"], "fail")

    def test_transforms_and_numeric_geometry(self):
        svg = render("""
        group('shift',()=>group('inner',()=>{
          group('origin',()=>rect(0,0,40,20,'white','red'));
          AF.bridge([40,10],[95,10]);
          AF.sum(100,10,5);
        },'scale(2)'),'translate(100 50)');
        """)
        spec = {"nodes":{"start":"origin","end":[300,70,10]}, "edges":[["start","end"]]}
        self.assertEqual(path_check.check(svg.encode(), json.dumps(spec))["status"], "pass")

    def test_overpainting_does_not_create_a_second_input(self):
        svg = render(self.main * 2)
        nodes = {"first": [120,60,80,40], "other": [130,65,70,30], "end": [260,80,10]}
        spec = {"nodes":nodes, "edges":[["first","end"],["other","end"]]}
        self.assertEqual(path_check.check(svg, spec)["issues"], ["reused arrow tip other -> end"])
        spec["edges"][1] = ["first","end"]
        self.assertEqual(path_check.check(svg, spec)["issues"], ["duplicate handoff first -> end"])

    def test_malformed_data_does_not_raise_or_read_implicit_files(self):
        for spec in [{}, self.spec, "invalid.json", [], {"nodes":{}, "edges":[]},
                     {"nodes":{"x":[1,2,0]}, "edges":[["x","x"]]}]:
            self.assertEqual(path_check.check("<svg/>", spec)["status"], "fail")
        self.assertEqual(path_check.check("<svg", self.spec)["status"], "fail")
        self.assertEqual(path_check.check("<!DOCTYPE svg><svg/>", self.spec)["status"], "fail")


if __name__ == "__main__":
    unittest.main()
