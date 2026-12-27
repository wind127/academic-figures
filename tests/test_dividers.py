"""Distinguish page furniture from semantic strokes in local method SVGs."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import compose
from dividers import inspect_svg, verify
from framework import style_issues


def label(x, y, text, role="module"):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" dominant-baseline="central" '
            f'font-size="16" data-af-role="{role}">{text}</text>')


def line(x, y, end_x, end_y, extra=""):
    return (f'<line x1="{x}" y1="{y}" x2="{end_x}" y2="{end_y}" '
            f'stroke="#91a7bb" stroke-width="1.5" {extra}/>')


HEADER = (label(360, 30, "Feature extraction", "panel")
          + label(170, 82, "Input") + label(550, 82, "Output"))
RULE = line(24, 56, 696, 56)
BRANCHES = "".join(label(x, y, text) for x, text in [(264, "Local"), (456, "Global")]
                   for y in (92, 202, 312))


class DividerTests(unittest.TestCase):
    def inspect(self, body):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "drawing.svg"
            path.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 420">'
                            + body + '</svg>', encoding="utf-8")
            return inspect_svg(path)

    def test_plain_dashed_path_and_polyline_rules(self):
        for stroke in (RULE, line(696, 56, 24, 56, 'stroke-dasharray="6 4"'),
                       '<path d="M24 56 H696" stroke="#ccc" fill="none"/>',
                       '<polyline points="24,56 696,56" stroke="black" fill="none"/>'):
            with self.subTest(stroke=stroke):
                rows = self.inspect(HEADER + stroke)
                self.assertEqual([r["orientation"] for r in rows], ["horizontal"])
                self.assertTrue(rows[0]["id"])
        self.assertEqual(self.inspect(HEADER), [])

    def test_vertical_rule_between_branches(self):
        scene = BRANCHES + line(360, 36, 360, 378, 'stroke-dasharray="3 5"')
        self.assertEqual([r["orientation"] for r in self.inspect(scene)], ["vertical"])

    def test_small_local_rule_and_page_rule_have_distinct_repeatable_ids(self):
        card = ('<g transform="translate(50 160)">'
                '<rect width="190" height="150" fill="white" stroke="black" rx="8"/>'
                + label(95, 24, "Buffer") + line(10, 48, 180, 48)
                + label(50, 73, "Key") + label(140, 73, "Value") + '</g>')
        scene = HEADER + RULE + card
        rows = self.inspect(scene)
        self.assertEqual([r["orientation"] for r in rows], ["horizontal"] * 2)
        self.assertEqual(len({r["id"] for r in rows}), 2)
        self.assertEqual(rows, self.inspect(scene))

    def test_annotated_data_strokes_only_exempt_their_own_group(self):
        for metadata in ('data-af-chart="series"', 'data-af-chart="heat"',
                         'data-af-entity="signal" id="pulse"'):
            with self.subTest(metadata=metadata):
                body = f'<g {metadata}>' + HEADER + RULE + '</g>'
                self.assertEqual(self.inspect(body), [])
                scene = body + '<g transform="translate(0 190)">' + HEADER + RULE + '</g>'
                self.assertEqual(len(self.inspect(scene)), 1)

    def test_axes_with_ticks_and_labels_on_both_sides(self):
        xticks = "".join(line(x, 50, x, 62) for x in range(24, 697, 112))
        yticks = "".join(line(354, y, 366, y) for y in range(36, 379, 57))
        self.assertEqual(self.inspect(HEADER + RULE + xticks), [])
        self.assertEqual(self.inspect(BRANCHES + line(360, 36, 360, 378) + yticks), [])

    def test_cell_grid_and_outline(self):
        rows = "".join(line(24, y, 696, y) for y in (8, 56, 104, 152))
        cols = "".join(line(x, 8, x, 152) for x in (24, 360, 696))
        self.assertEqual(self.inspect(HEADER + rows + cols), [])
        border = (RULE + line(696, 56, 696, 204)
                  + line(696, 204, 24, 204) + line(24, 204, 24, 56))
        self.assertEqual(self.inspect(HEADER + border), [])

    def test_connections_and_svg_markers(self):
        nodes = ('<circle cx="16" cy="56" r="8" fill="#034"/>'
                 '<rect x="696" y="44" width="20" height="24" fill="#034"/>')
        self.assertEqual(self.inspect(HEADER + nodes + RULE), [])
        marker = ('<defs><marker id="head" markerWidth="8" markerHeight="6">'
                  '<path d="M0 0 L8 3 L0 6 Z"/></marker></defs>')
        self.assertEqual(self.inspect(HEADER + marker
                                      + line(24, 56, 696, 56, 'marker-end="url(#head)"')), [])

    def test_actual_writer_arrow_with_a_separate_triangle(self):
        svg, _ = compose.run("const W=720,H=420; AF.paper(); arrow(24,56,696,56);",
                             ROOT / "tests" / "empty", 182)
        body = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
        self.assertEqual(self.inspect(HEADER + body), [])

    def test_fraction_signs_and_data_trace(self):
        fraction = label(358, 32, "a") + line(340, 56, 376, 56) + label(358, 80, "b")
        plus = line(388, 56, 402, 56) + line(395, 49, 395, 63)
        self.assertEqual(self.inspect(fraction + plus), [])
        step = '<polyline points="12,18 24,56 696,56 708,100" stroke="#034" fill="none"/>'
        self.assertEqual(self.inspect(HEADER + step), [])

    def test_spaced_branches_and_thin_filled_rules(self):
        branches = BRANCHES.replace('x="264"', 'x="180"').replace('x="456"', 'x="540"')
        rule = '<rect x="359" y="36" width="2" height="342" fill="#eee"/>'
        rows = self.inspect(branches + rule)
        self.assertEqual([r["orientation"] for r in rows], ["vertical"])
        self.assertEqual(rows[0]["endpoints"], [360, 36, 360, 378])
        self.assertEqual(self.inspect(branches + rule.replace("#eee", "none")), [])

    def test_matrix_inside_a_stroked_rectangle(self):
        frame = '<rect x="24" y="8" width="672" height="144" stroke="black" fill="white"/>'
        content = frame + "".join(label(360, y, "Item") for y in (32, 80, 128))
        self.assertEqual(self.inspect(content + RULE + line(24, 104, 696, 104)), [])
        self.assertEqual(len(self.inspect(content + RULE)), 1)

    def test_math_runs_can_span_long_fractions(self):
        term = '<tspan data-af-kind="math">x + y + z</tspan>'
        expr = label(360, 40, term) + line(246, 56, 474, 56) + label(360, 72, term)
        self.assertEqual(self.inspect(expr), [])

    def test_inset_marks_with_only_endpoint_labels(self):
        part = '<rect x="10" y="10" width="600" height="380" fill="silver"/>'
        labels = "".join(label(590, y, "A") for y in (120, 190, 260))
        marks = line(390, 160, 610, 160) + line(390, 230, 610, 230)
        self.assertEqual(self.inspect(part + labels + marks), [])

    def test_style_gate_and_retention_reasons(self):
        rows = self.inspect(HEADER + RULE)
        report = dict(routes={"warnings": []}, typography={"issues": []}, visual={"dividers": []})
        self.assertFalse(style_issues(report))
        report["visual"]["dividers"] = rows
        self.assertTrue(style_issues(report))
        for value in ("仅用于视觉分隔", "For decoration", "ok", None):
            with self.assertRaises(ValueError):
                verify(rows, {rows[0]["id"]: value})
        verify(rows, {rows[0]["id"]: "曲面在液体中的投影边界"})

    def test_invisible_strokes(self):
        for prop in ('display="none"', 'opacity="0"', 'visibility="hidden"'):
            with self.subTest(prop=prop):
                self.assertEqual(self.inspect(HEADER + f'<g {prop}>' + RULE + '</g>'), [])


if __name__ == "__main__":
    unittest.main()
