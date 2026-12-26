"""Paper-scoped paint and typography, including fresh QuickJS contexts."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import quickjs

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import compose
import framework
import paper_style as ps


class PaperStyleTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / ps.NAME
        self.labels = {"first": "Alpha", "other role-B": "Beta", "备用": "Unused"}
        self.style = ps.make_style("demo", self.labels)
        self.style["type"]["module"] = 8.5
        self.digest = ps.write_style(self.path, self.style)

    def inspect(self, recipe, width=182):
        return compose.run("const W=900,H=350; AF.paper();\n" + recipe, self.root, width)[1]["paper_style"]

    def test_repeatable_assignment_and_no_overwrite(self):
        before = self.path.read_bytes()
        other = ps.make_style("demo", dict(reversed(list(self.labels.items()))))
        self.assertEqual(other["roles"], self.style["roles"])
        self.assertEqual(self.digest, ps.write_style(self.path, self.style))
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            ps.write_style(self.path, other)
        self.assertEqual(before, self.path.read_bytes())
        self.assertEqual(ps.load_style(self.path), (self.style, self.digest))

    def test_bound_symbols_match_actual_geometry(self):
        from defusedxml.ElementTree import fromstring
        with TemporaryDirectory() as folder:
            names = list("abcde")
            spec = ps.make_style("demo", {}, names)
            inp = Path(folder)
            sha = ps.write_style(inp / ps.NAME, spec)
            lines = ["const W=900,H=320; AF.paper();"]
            for i,key in enumerate(names):
                y = 30 + 48*i
                lines.append(f"AF.roleLine('{key}','l{i}',[[90,{y}],[350,{y}]],2);")
                lines.append(f"AF.roleMark('{key}','m{i}',350,{y},8);")
                lines.append(f"AF.roleMark('{key}','legend{i}',450,{y},5);")
            svg, mapping = compose.run("\n".join(lines), inp, 182)
            self.assertFalse(mapping["paper_style"]["issues"])
            root = fromstring(svg)
            def by_id(ident):
                return next(n for n in root.iter() if n.get("id") == ident)
            self.assertEqual(len(mapping["paper_style"]["groups"]), 15)
            by_id("l1")[0].set("stroke-dasharray", "none")
            by_id("m3")[0].set("d", by_id("m1")[0].get("d"))
            by_id("legend4")[0].set("x2", by_id("legend4")[0].get("x1"))
            issues = ps.inspect_svg(root,spec,sha)["issues"]
            self.assertEqual({v[1] for v in issues if v[0] == "symbol-mismatch"}, {"l1","m3","legend4"})
            classic = ps.make_style("demo", {"input":"Input"}, names, "classic")
            self.assertEqual(classic["roles"]["a"]["marker"], "triangle")
            self.assertEqual(classic["roles"]["input"], ps.make_style(
                "demo", {"input":"Input"}, names)["roles"]["input"])
            self.assertEqual(len(set(classic["roles"][k]["marker"] for k in names)), 5)
            with self.assertRaises(ValueError):
                ps.make_style("demo", {}, names, "other")

    def test_bad_symbols_rejected(self):
        for line in ("AF.roleMark('first','s',30,20,0);",
                     "AF.roleLine('first','l',[[9,0],[9,0]]);",
                     "AF.roleLine('first','l',[[9,0],[20,Infinity]]);"):
            with self.assertRaises(quickjs.JSException):
                self.inspect(line)

    def test_malformed_input(self):
        for key, bad in [("marker", "unknown"), ("dash", "1 -3"), ("dash", "0"),
                         ("color", "red"), ("color", self.style["roles"]["other role-B"]["fill"]),
                         ("label", " "), ("colour", "#000000")]:
            broken = ps.make_style("demo", self.labels)
            broken["roles"]["first"][key] = bad
            with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                ps.validate(broken)
        broken = self.root / "duplicate.json"
        broken.write_text('{"schema":1,"paper":"A","roles":{"k":1,"k":2}}', encoding="utf8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            ps.load_style(broken)

    def test_series_first_allocation_and_cli(self):
        names = ["Method B", "Method C", "Method D", "Method A", "Method E"]
        labels = {"z": "输入", "a": "输出", "b": "特征"}
        style = ps.make_style("demo", labels, names)
        roles = style["roles"]
        self.assertEqual(list(roles), sorted(names) + list(labels))
        self.assertEqual({roles[k]["marker"] for k in names}, ps.MARKERS)
        self.assertEqual(len({roles[k]["dash"] for k in names}), 5)
        self.assertEqual(ps.make_style("demo", labels, reversed(names)), style)
        for extra in [["z"], ["x", "x"], names + ["sixth"]]:
            with self.assertRaises(ValueError):
                ps.make_style("demo", labels, extra)
        with self.assertRaisesRegex(ValueError, "eight roles"):
            ps.make_style("demo", {**labels, "c": "额外"}, names)
        out = self.root / "cli" / ps.NAME
        cmd = [sys.executable, "-B", "-X", "utf8", ps.__file__, "init", "--paper", "demo", "--out", out]
        for name in names:
            cmd += ["--series", name]
        for key, label in labels.items():
            cmd += ["--role", f"{key}={label}"]
        subprocess.run(cmd, check=True, capture_output=True)
        self.assertEqual(ps.load_style(out)[0], style)

    def test_series_and_legend_use_stable_keys(self):
        names = ["Method B", "Method A"]
        folder = self.root / "chart"
        style = ps.make_style("demo", self.labels, names)
        ps.write_style(folder / ps.NAME, style)
        for keys in (names, list(reversed(names))):
            src = """
              const W=800,H=400, keys=KEYS;
              const data=keys.map((series,i)=>({id:'row-'+i,series,x:i,y:1-i}));
              plots.series({id:'panel',keys,data,kind:'points',x:100,y:50,w:390,h:220,
                xTicks:[0,1],yTicks:[0,1],xLabel:'Time',yLabel:'Count',legend:[530,85]});
            """.replace("KEYS", json.dumps(keys))
            svg, info = compose.run(src, folder, 182)
            report = info["paper_style"]
            self.assertFalse(report["issues"])
            self.assertEqual(report["groups"]["panel-s0"]["key"], keys[0])
            self.assertEqual(report["groups"]["panel-key0"]["key"], keys[0])
            for key in keys:
                self.assertEqual(svg.count('stroke="' + style["roles"][key]["color"] + '"'), 2)

    def test_frozen_and_order_independent(self):
        source = """
          const first=AF.role('first');
          if (![paperStyle,paperStyle.roles,first,paperStyle.type].every(Object.isFrozen)) throw Error('mutable');
          first.color='#FF0000'; paperStyle.type.module=20;
          group('panel',()=>KEYS.forEach((key,i)=>AF.entity(key,'id-'+i,r=>{
            AF.chip(120+320*i,120,240,90,r.label,r,'module');
          })));
        """
        for width, keys in [(182, ["first", "other role-B"]), (90, ["other role-B", "first"])]:
            info = self.inspect(source.replace("KEYS", json.dumps(keys)), width)
            self.assertEqual(info["issues"], [])
            self.assertEqual(info["sha256"], self.digest)
            self.assertEqual(info["roles"]["first"], self.style["roles"]["first"])
            self.assertEqual(info["groups"]["id-0"], dict(key=keys[0], marks=1))
            self.assertEqual(info["type"]["module"], 8.5)
        self.assertNotIn("paper_style", compose.run("const W=900,H=350;", self.root/"empty", 182)[1])

    def test_rendered_paint_and_text_checked(self):
        bad = self.inspect("""
          AF.entity('first','swapped',r=>AF.chip(90,80,80,80,'Beta',AF.role('other role-B')));
          AF.entity('first','partial',r=>rect(50,100,30,20,r.fill,'#AD9171'));
          AF.entity('first','empty',r=>circle(50,100,10,'white','black'));
          circle(150,100,20,AF.role('first').fill);
          el('text',{x:100,y:120,'font-size':10,'font-family':'serif',fill:'red'},'Beta');
        """)
        self.assertEqual({x[0] for x in bad["issues"]},
                         {"paint-mismatch", "label-mismatch", "missing-paint", "unbound-paint",
                          "font", "type-size", "nonblack-text"})
        self.assertEqual(self.inspect("rect(20,20,30,40,'white')")["issues"][0][0], "missing-entities")
        with self.assertRaises(quickjs.JSException):
            self.inspect("AF.role('unknown')")
        with self.assertRaisesRegex(ValueError, "Duplicate id"):
            self.inspect("for (let i=0;i<2;i++) AF.entity('first','same',r=>circle(90,60,7,r.fill));")

    def test_cross_figure_check_and_retained_draft(self):
        src = """const W=900,H=350; AF.paper();
          AF.entity('first','unit',r=>AF.chip(150,100,240,85,r.label,r,'module'));
        """
        a, b = self.root/"a", self.root/"b"
        report = framework.build(src, self.root, a)["review"]
        self.assertFalse(framework.style_issues(report))
        self.assertEqual(report["typography"]["base_pt"]["module"], [8.5])
        self.assertEqual(report["paper_style"]["sha256"], self.digest)
        self.assertEqual(report["paper_style"], json.loads((a/"review.json").read_text("utf8"))["paper_style"])
        compose.build(src.replace("'first'", "'other role-B'"), self.root, b, 135)
        self.assertEqual(ps.check(self.path, [a, b])["unused"], ["备用"])
        other = self.root/"changed.json"
        ps.write_style(other, {**self.style, "paper": "different"})
        with self.assertRaisesRegex(ValueError, "changed"):
            ps.check(other, [a, b])
        with (b/"figure.svg").open("a", encoding="utf8") as stream:
            stream.write("\n")
        with self.assertRaisesRegex(ValueError, "changed"):
            ps.check(self.path, [a, b])
        bad = self.root/"bad"
        review = framework.build(src.replace("r.label,r,", "r.label,'green',"), self.root, bad)["review"]
        self.assertTrue(framework.style_issues(review))
        self.assertTrue(review["paper_style"]["issues"])
        self.assertTrue((bad/"figure.png").is_file())
        with self.assertRaisesRegex(ValueError, "paint-mismatch"):
            ps.check(self.path, [bad])

    def test_chart_fonts_and_reverse_ink_exception(self):
        source = """
          const W=900,H=350;
          raw('<g data-af-chart="heat">');
          rect(50,60,180,100,'#102030');
          text(140,110,'label',8*W*25.4/(72*widthMM),400,'white');
          raw('</g>');
        """
        self.assertFalse(compose.run(source, self.root, 182)[1]["paper_style"]["issues"])
        source = source.replace("heat", "series").replace("8*W", "5*W")
        issues = compose.run(source, self.root, 182)[1]["paper_style"]["issues"]
        self.assertEqual({k for k, *_ in issues}, {"chart-size", "nonblack-text", "missing-entities"})

    def test_css_paint_cannot_override_registered_color(self):
        report = self.inspect("""
          AF.entity('first','surface',r=>{
            el('rect',{x:10,y:20,width:100,height:50,fill:r.fill,stroke:r.color,
                       style:'fill:'+AF.role('other role-B').fill});
          });
          AF.entity('first','hidden',r=>{
            el('circle',{cx:50,cy:80,r:10,fill:r.fill,opacity:0});
          });
        """)
        self.assertEqual({k for k, *_ in report["issues"]},
                         {"paint-mismatch", "hidden-paint", "missing-paint"})


if __name__ == "__main__":
    unittest.main()
