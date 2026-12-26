"""Cross-figure examples and required inputs in the actual drawing pipeline."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "academic-figures"
sys.path.insert(0, str(SKILL / "scripts"))
import compose
import framework
import paper_style as ps
import quickjs


class MethodIntegration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.style = self.root / ps.NAME
        ps.write_style(self.style, ps.make_style("example", {"main": "Input"}))
        self.scene = """
const W=500,H=200; AF.paper();
AF.entity("main","source", r=>rect(20,60,40,40,r.fill,r.color,2));
group("merge",()=>AF.sum(180,80,10));
AF.checkPaths({nodes:{src:[20,60,40,40],sum:[180,80,10]},edges:[['src','sum']]});
text(105,48,'Input',8*W*25.4/(72*widthMM));
"""

    def build(self, name, extra):
        folder = self.root / name
        report = framework.build(self.scene + extra, self.root, folder)
        self.assertNotIn("native_error", report["review"])
        return report["review"]["paths"], folder

    def test_flow_and_example_match(self):
        valid = "arrow(60,80,169,80);"
        ex = "const spec=AF.example('sample',{order:'forward',count:3});"
        ok, a = self.build("overview", ex + valid)
        self.assertEqual(ok["status"], "pass")
        lost, b = self.build("concept", ex)
        self.assertEqual(lost["status"], "fail")
        self.assertEqual(ps.check(self.style, [a])["examples"]["sample"]["status"], "unpaired")
        self.assertEqual(ps.check(self.style, [a,b])["examples"]["sample"]["status"], "match")
        _, c = self.build("other", ex.replace("count:3", "count:2") + valid)
        mismatch = ps.check(self.style, [a,c])["examples"]["sample"]
        self.assertEqual(mismatch["status"], "mismatch")
        self.assertEqual(mismatch["fields_in_conflict"], ["count"])

    def test_reject_invalid_or_overwritten_declarations(self):
        for src in ("AF.example('a',{idx:NaN})", "AF.example('a',{idx:[1]})",
                    "AF.example('a',{idx:1});AF.example('a',{idx:1})",
                    "AF.checkPaths({nodes:{},edges:[['a','b']]})"):
            with self.assertRaises(quickjs.JSException):
                compose.run(self.scene+src, self.root, 182)

    def test_no_implicit_sample(self):
        _, folder = self.build("overview", "arrow(60,80,169,80);")
        self.assertEqual(ps.check(self.style, [folder])["examples"], "no-contract")


if __name__ == "__main__":
    unittest.main()
