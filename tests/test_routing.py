"""Run with the figure runtime: python -m unittest discover -s tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import compose
from routing import inspect_routes


def render(recipe):
    return compose.run("const W=500,H=200;\n" + recipe, ROOT / "tests" / "empty", 182)


class RouteTests(unittest.TestCase):
    def test_missing_and_untracked(self):
        self.assertEqual(inspect_routes({})["coverage"], "missing")
        _, meta = render("line(0,0,20,20); path('M 1 1 L 20 20');")
        self.assertEqual(inspect_routes(meta)["coverage"], "none-recorded")

    def test_arrow_without_structure(self):
        svg, meta = render("const routes=[]; arrow(10,10,90,10,'black',2,10);")
        self.assertIn('x2="82"', svg)
        self.assertEqual(meta["routes"][0]["points"], [[10, 10], [90, 10]])
        self.assertEqual(inspect_routes(meta)["arrows"], 1)

    def test_snapshot_and_elbow(self):
        _, meta = render("""
        const pts=[[10,20],[40,20],[40,20],[50,20],[50,80]];
        group('outer',()=>group('inner',()=>AF.route(pts)));
        pts[0][1]=90;
        AF.route([[10,10],[20,20],[50,50]]);
        """)
        row = meta["routes"][0]
        self.assertEqual(row["group"], ["outer", "inner"])
        self.assertEqual(row["points"][0], [10, 20])
        self.assertEqual(len(row["points"]), 5)
        result = inspect_routes(meta)
        self.assertEqual((result["straight"], result["bent"]), (1, 1))
        self.assertEqual(result["warnings"], [])

    def test_geometry_and_zero_tip(self):
        _, meta = render("""
        AF.route([[0,0],[20,0],[5,0]],{tip:0});
        AF.route([[0,0],[20,0],[40,25]]);
        AF.route([[0,0],[0,30],[80,30],[80,0]]);
        AF.route([[0,0],[20,0],[20,20],[40,20],[40,50]]);
        AF.route([[0,0],[90,0],[96,0]]);
        """)
        report = inspect_routes(meta)
        self.assertEqual((report["total"], report["arrows"]), (5, 4))
        self.assertEqual([w["issues"] for w in report["warnings"]],
                         [["backtrack"], ["non-orthogonal"], ["same-axis-detour"],
                          ["many-bends"], ["short-tip"]])
        self.assertEqual(report["warnings"][0]["at"], [[20, 0]])

    def test_explained_bypasses(self):
        src = "AF.route([[10,40],[10,10],[100,10],[100,40]],OPTS);"
        baseline, _ = render(src.replace("OPTS", "{}"))
        for purpose in ("residual", "feedback", "avoidance"):
            opts = "{purpose:'" + purpose + "',reason:'clear the block'}"
            svg, meta = render(src.replace("OPTS", opts))
            self.assertEqual(svg, baseline)
            report = inspect_routes(meta)
            self.assertEqual(report["warnings"], [])
            self.assertEqual(report["review"][0]["purpose"], purpose)
        warning = inspect_routes({"routes": [
            dict(points=[[0, 0], [10, 0], [9, 0]], tip=8, purpose="residual")
        ]})["warnings"][0]
        self.assertEqual(warning["issues"], ["backtrack", "short-tip"])

    def test_fork_counts_physical_segments_once(self):
        _, meta = render("AF.fork([0,50],[[120,10],[120,90]],60);")
        self.assertTrue(all(r["kind"] == "fork" for r in meta["routes"]))
        r = inspect_routes(meta)
        self.assertEqual((r["total"], r["arrows"], r["warnings"]), (4, 2, []))


if __name__ == "__main__":
    unittest.main()
