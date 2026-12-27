"""Offline checks for the icon library, its review records and SVG embedding."""
import json
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "academic-figures"
sys.path.insert(0, str(SKILL / "scripts"))
import library

FIRST_WITHDRAWAL = {
    708, 753, 816, 918, 1005, 1006, 1009, 1011, 1015, 1017, 1018, 1158,
    1249, 1326, 1333, 1355, 1364, 1397, 1416, 1460, 1523, 1540, 1629,
}
SECOND_WITHDRAWAL = {48, 55, 141, 290, 293, 516, 807, 815, 946, 1131, 1188, 1230, 1277, 1395}
STYLE_WITHDRAWAL = {
    26, 27, 29, 30, 31, 32, *range(61, 101), *range(214, 233),
    *range(249, 260), *range(280, 289), *range(299, 305), 306, 319, 323, 326, 328,
    *range(357, 380), *range(392, 432), *range(442, 495), *range(497, 516),
    *range(517, 524), *range(544, 553),
}
WITHDRAWN = FIRST_WITHDRAWAL | SECOND_WITHDRAWAL | STYLE_WITHDRAWAL


class IconLibrary(unittest.TestCase):
    def test_catalog_receipts(self):
        root = library.ROOT
        current = json.loads((root / "changes.json").read_text(encoding="utf8"))
        self.assertEqual(current["current"], library.digest((root / "catalog.json").read_bytes()))
        first = json.loads((root / "reviews/631-662.json").read_text(encoding="utf8"))
        second = json.loads((root / "reviews/663-984.json").read_text(encoding="utf8"))
        self.assertEqual(first["added"], [str(i) for i in range(631, 663)])
        self.assertEqual(second["parent"], first["current"])
        self.assertEqual(second["added"], [str(i) for i in range(663, 985)])
        third = json.loads((root / "reviews/985-1630.json").read_text(encoding="utf8"))
        self.assertEqual(third["parent"], second["current"])
        self.assertEqual(third["added"], [str(i) for i in range(985, 1631)])
        withdrawal = json.loads((root / "reviews/withdraw-23.json").read_text(encoding="utf8"))
        self.assertEqual(withdrawal["parent"], third["current"])
        self.assertEqual(withdrawal["withdrawn"], [library.key(i) for i in sorted(FIRST_WITHDRAWAL)])
        metadata = json.loads((root / "reviews/metadata-1423.json").read_text(encoding="utf8"))
        self.assertEqual(metadata["parent"], withdrawal["current"])
        self.assertEqual(metadata["added"], [])
        self.assertEqual(metadata["withdrawn"], [])
        self.assertEqual(metadata["retired"], withdrawal["withdrawn"])
        second_withdrawal = json.loads((root / "reviews/withdraw-14.json").read_text(encoding="utf8"))
        self.assertEqual(second_withdrawal["parent"], metadata["current"])
        self.assertEqual(second_withdrawal["added"], [])
        self.assertEqual(second_withdrawal["withdrawn"], [library.key(i) for i in sorted(SECOND_WITHDRAWAL)])
        self.assertEqual(second_withdrawal["retired"],
                         [library.key(i) for i in sorted(FIRST_WITHDRAWAL | SECOND_WITHDRAWAL)])
        style = json.loads((root / "reviews/withdraw-247.json").read_text(encoding="utf8"))
        self.assertEqual(style["parent"], second_withdrawal["current"])
        self.assertEqual(style["added"], [])
        self.assertEqual(len(style["withdrawn"]), 247)
        self.assertEqual(style["withdrawn"], [library.key(i) for i in sorted(STYLE_WITHDRAWAL)])
        self.assertEqual(len(style["retired"]), 284)
        self.assertEqual(style["retired"], [library.key(i) for i in sorted(WITHDRAWN)])
        self.assertEqual(current["parent"], style["current"])
        self.assertEqual(current["added"], [str(i) for i in range(1631, 1667)])
        self.assertEqual(current["withdrawn"], [])
        self.assertEqual(current["retired"], style["retired"])
        style_ids = {r["id"] for r in library.table()} - set(current["added"])
        self.assertEqual(len(style_ids), 1162)
        previous_ids = style_ids | set(style["withdrawn"])
        self.assertEqual(len(previous_ids), 1409)
        metadata_ids = previous_ids | set(second_withdrawal["withdrawn"])
        self.assertEqual(len(metadata_ids), 1423)
        self.assertTrue(set(metadata["updated"]).issubset(metadata_ids))

    def test_topic_coverage_and_keyword_normalization(self):
        rows = library.table()
        codes = [f"{k:02}" for group in library.TOPICS.values() for k in group]
        self.assertEqual(len(library.TOPICS), 12)
        self.assertEqual(len(codes), 74)
        self.assertTrue(set(codes).isdisjoint({"05", "13", "16"}))
        self.assertTrue({"18", "20", "80", "81"}.issubset(codes))
        self.assertEqual(len(codes), len(set(codes)))
        self.assertEqual(set(codes), {r["category"].split("_")[0] for r in rows})
        self.assertEqual({library.topic_for(r["category"]) for r in rows}, set(library.TOPICS))
        for r in rows:
            self.assertEqual(len(r["tags"]), len(set(map(library.word, r["tags"]))), r["id"])
        self.assertEqual(library.topic_for("99_new"), "其他")

    def test_topic_search_and_direction(self):
        rows = library.table()
        for q, want in [("outbox tray", "291"), ("收件托盘", "292"), ("摄影胶片", "1298"),
                        ("memo", "389"), ("RGB/D", "717"), ("atomic symbol", "819")]:
            self.assertEqual(library.search(q, rows=rows)[0]["id"], want)
        self.assertEqual(library.search("1000", rows=rows, topic="工业与制造")[0]["id"], "1000")
        self.assertEqual(library.search("1000", rows=rows, topic="医疗与康复"), [])
        self.assertEqual(library.search("流体与管道工程", rows=rows, limit=30),
                         library.search("工业与制造", rows=rows, category="45", limit=30))

    def test_withdrawn_icons_are_unavailable(self):
        rows = library.table()
        near = {int(i) for row in rows for i in row["near"]}
        self.assertTrue(near.isdisjoint(WITHDRAWN))
        self.assertTrue({int(row["id"]) for row in rows}.isdisjoint(WITHDRAWN))
        credits = (library.ROOT / "attribution.txt").read_text(encoding="utf8")
        gallery = (library.ROOT / "index.html").read_text(encoding="utf8")
        for i in WITHDRAWN:
            with self.subTest(icon=i):
                key = library.key(i)
                self.assertFalse((library.ROOT / "icons" / f"{key}.svg").exists())
                self.assertNotIn(f"icons/{key}.svg", gallery)
                self.assertNotIn(f"\n{key} · ", credits)
                self.assertFalse(library.search(key, rows=rows))
                if key != str(i):
                    self.assertFalse(library.search(str(i), rows=rows))

    def test_color_collection(self):
        rows = library.table()
        self.assertEqual(len(rows), 1198)
        color = [r for r in rows if r["look"] == "彩色立体"]
        self.assertEqual([r["id"] for r in color], [str(i) for i in range(631, 1667) if i not in WITHDRAWN])
        self.assertEqual(len({r["category"] for r in color}), 62)
        self.assertEqual(len({r["sha256"] for r in color}), 1005)
        self.assertTrue((library.ROOT / "reviews/985-1630.pdf").is_file())
        batch = [r for r in color if 985 <= int(r["id"]) <= 1630]
        self.assertEqual(len(batch), 622)
        for r in batch:
            with self.subTest(icon=r["id"]):
                self.assertEqual(r["license"], "MIT")
                self.assertTrue(any(t.isascii() for t in r["tags"]))
                self.assertTrue(any(not t.isascii() for t in r["tags"]))
                self.assertIn("PowerPoint", r["history"])
                self.assertIn("WPS", r["history"])
                for key in ("authority", "source", "semantic", "rights", "dual", "print", "duplicates"):
                    self.assertTrue(r["approval"][key])
                page = 37 + (int(r["id"]) - 985) // 18
                for key in ("dual", "print"):
                    self.assertIn(f"reviews/985-1630.pdf p.{page} ", r["approval"][key])

    def test_communication_and_data_artwork(self):
        rows = library.table()
        categories = ("80_通信接入与服务", "81_文件与数据交换", "20_图结构与关系", "18_数据处理与标注")
        self.assertTrue((library.ROOT / "reviews/1631-1666.pdf").is_file())
        for offset, category in enumerate(categories):
            start = 1631 + 9 * offset
            batch = [r for r in rows if r["category"] == category]
            self.assertEqual([r["id"] for r in batch], [str(i) for i in range(start, start + 9)])
            for r in batch:
                with self.subTest(icon=r["id"]):
                    self.assertEqual((r["look"], r["license"]), ("彩色立体", "MIT"))
                    self.assertTrue(any(t.isascii() for t in r["tags"]))
                    self.assertTrue(any(not t.isascii() for t in r["tags"]))
                    self.assertIn("PowerPoint", r["history"])
                    self.assertIn("WPS", r["history"])
                    for key in ("authority", "source", "semantic", "rights", "dual", "print", "duplicates"):
                        self.assertTrue(r["approval"][key])
                    for key in ("dual", "print"):
                        self.assertRegex(r["approval"][key], rf"reviews/1631-1666\.pdf p\.{5 + offset}\b")

    def test_numeric_ids_across_999(self):
        rows = library.table()
        for term, expected in [("999", "999"), ("1000", "1000"), ("circlip", "1000"),
                               ("台式机主板", "1165"), ("1630", "1630")]:
            with self.subTest(term=term):
                self.assertEqual(library.search(term, rows=rows, style="彩色立体")[0]["id"], expected)
        credits = (library.ROOT / "attribution.txt").read_text(encoding="utf8")
        self.assertLess(credits.index("\n999 · "), credits.index("\n1000 · "))
        self.assertLess(credits.index("\n1000 · "), credits.index("\n1001 · "))

    def test_compose_mixed_length_ids(self):
        import compose
        svg, meta = compose.run(
            'const W=300,H=100;icon("1000",0,0,90,90);icon("999",100,0,90,90);'
            'icon("1000",200,0,90,90);', SKILL / "assets" / "icons", 90, allow=("999", "1000"))
        self.assertEqual(svg.count('data-asset="1000"'), 2)
        self.assertLess(meta["credits"].index("\n999 · "), meta["credits"].index("\n1000 · "))

    def test_cross_disciplinary_artwork(self):
        rows = library.table()
        batch = [r for r in rows if 663 <= int(r["id"]) <= 984]
        self.assertEqual(len(batch), 315)
        self.assertEqual(len({r["category"] for r in batch}), 18)
        self.assertTrue((library.ROOT / "reviews/663-984.pdf").is_file())
        for r in batch:
            with self.subTest(icon=r["id"]):
                self.assertEqual((r["look"], r["license"]), ("彩色立体", "MIT"))
                self.assertTrue(any(t.isascii() for t in r["tags"]))
                self.assertTrue(any(not t.isascii() for t in r["tags"]))
                self.assertIn("PowerPoint", r["history"])
                self.assertIn("WPS", r["history"])
                for key in ("authority", "source", "semantic", "rights", "dual", "print", "duplicates"):
                    self.assertTrue(r["approval"][key])
                page = 19 + (int(r["id"]) - 663) // 18
                for key in ("dual", "print"):
                    self.assertIn(f"reviews/663-984.pdf p.{page} ", r["approval"][key])

    def test_cross_disciplinary_lookups(self):
        rows = library.table()
        for term, category, expected in [
            ("工业机械臂", "26", "663"), ("knowledge graph", "32", "778"),
            ("数显卡尺", "33", "798"), ("lunar rover", "37", "866"),
            ("海洋科考船", "42", "962"), ("投票箱", "43", "975"),
            ("光纤收发器", "80", "1631"), ("DNS server", "80", "1639"),
            ("数据导入", "81", "1642"), ("file export", "81", "1643"),
            ("星形拓扑", "20", "1649"), ("many-to-many", "20", "1655"),
            ("数据清洗", "18", "1659"), ("manual annotation", "18", "1666"),
        ]:
            with self.subTest(term=term):
                hits = library.search(term, rows=rows, category=category, style="彩色立体")
                self.assertIn(expected, {r["id"] for r in hits})

    def test_offline_index_and_credits(self):
        library.validate()
        license_text = (SKILL / "LICENSE").read_text(encoding="utf8")
        self.assertIn(license_text, library.credits([631, 637, 652]))

    def test_gallery_page_jump(self):
        import subprocess
        import doctor
        script = r"""
const assert = require('node:assert/strict'), {chromium} = require('playwright');
(async () => {
    const browser = await chromium.launch({headless:true, executablePath:process.env.AF_CHROME});
    try {
        const p = await browser.newPage({offline:true, viewport:{width:320, height:720}});
        await p.goto(process.argv[1]);
        const input = p.locator('#pageNumber'), status = p.locator('#page');
        const size = await p.locator('.card').count();
        const pages = Math.ceil(parseInt(await p.innerText('#total')) / size);
        await input.fill(String(pages));
        await input.press('Enter');
        assert.equal(await status.innerText(), pages+' / '+pages);
        assert(await p.isDisabled('#next'));
        assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        await p.selectOption('#topic', '网络与安全');
        const limit = Math.ceil(parseInt(await p.innerText('#total')) / size);
        for (const value of ['', '0', '1.5', String(limit+1)]) {
            await input.fill(value);
            await input.press('Enter');
            assert.equal(await status.innerText(), '1 / '+limit);
            assert(await p.isVisible('#tip'));
        }
        await input.fill('２');
        await p.click('#jumpForm button');
        assert.equal(await status.innerText(), '2 / '+limit);
        assert.equal(await p.inputValue('#topic'), '网络与安全');
        assert(await p.isHidden('#tip'));
        await p.click('#prev');
        assert(await p.isDisabled('#prev'));
        await p.fill('#q', '999999');
        assert(await p.isHidden('#jumpForm'));
    } finally { await browser.close() }
})().catch(error => { console.error(error); process.exitCode = 1 });
"""
        result = subprocess.run(["node", "-e", script, (library.ROOT / "index.html").as_uri()],
                                env=doctor.node_env(), creationflags=doctor.NO_WINDOW,
                                capture_output=True, encoding="utf8", timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_network_lookups(self):
        rows = library.table()
        for term, expected in [("空屏", {"631", "632", "633", "634"}),
                               ("代理节点", {"637"}), ("business server", {"638"}),
                               ("packet capture", {"649"}), ("加密代理隧道", {"652"})]:
            with self.subTest(term=term):
                hits = library.search(term, rows=rows, style="彩色立体", license="MIT")
                self.assertTrue(expected.issubset({r["id"] for r in hits}))

    def test_display_regions(self):
        for i in range(631, 635):
            row = library.show(i)
            svg = library.inspect_svg(library.read(row, library.ROOT))
            screen = svg.find(f".//{{{library.SVG}}}rect[@id='screen']")
            self.assertIsNotNone(screen)
            self.assertEqual(row["screen"], [float(screen.get(k)) for k in ("x", "y", "width", "height")])
            x, y, w, h = row["screen"]
            left, top, width, height = map(float, svg.get("viewBox").split())
            self.assertTrue(left <= x < x + w <= left + width)
            self.assertTrue(top <= y < y + h <= top + height)

    def test_repeated_gradients_are_local_to_each_instance(self):
        drawings = [library.embed(i, n * 100, 0, 100, 100, f"node{n}")
                    for n, i in enumerate((631, 631, 637, 643, 651, 652, 652))]
        svg = f'<svg xmlns="{library.SVG}" viewBox="0 0 700 100">{"".join(drawings)}</svg>'
        tree = library.inspect_svg(svg.encode())
        for node in tree:
            prefix = f"af{node.get('data-asset')}_{node.get('data-instance')}_"
            refs = library.LINK.findall(library.ET.tostring(node, encoding="unicode"))
            self.assertTrue(refs and all(ref.startswith(prefix) for ref in refs))
