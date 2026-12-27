"""Check that homepage previews and downloads use the same language."""
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from defusedxml import ElementTree as xml

ROOT = Path(__file__).resolve().parents[1]


class HomepageFigures(unittest.TestCase):
    def test_localized_examples(self):
        for name, chinese in (("README.md", False), ("README.zh-CN.md", True)):
            page = (ROOT / name).read_text(encoding="utf-8")
            links = [urlsplit(url).path for url in re.findall(r"\]\(([^)]+)\)", page)]
            stem = "figure-zh" if chinese else "figure"
            for example in ("sparsedrive", "et-bert"):
                with self.subTest(page=name, example=example):
                    base = f"examples/{example}/{stem}"
                    self.assertIn(f"]({base}.png)]({base}.pdf)", page)
                    for ext in ("png", "pdf", "svg", "pptx", "drawio"):
                        path = f"{base}.{ext}"
                        self.assertIn(path, links)
                        self.assertTrue((ROOT / path).is_file(), path)
                    svg = xml.parse(ROOT / f"{base}.svg")
                    labels = "".join(svg.getroot().itertext())
                    self.assertEqual(bool(re.search(r"[\u4e00-\u9fff]", labels)), chinese)
