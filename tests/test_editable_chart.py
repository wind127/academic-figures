"""Round-trip native chart axes from the bundled JS renderer."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pptx import Presentation
from pptx.enum.text import PP_ALIGN
from pptx.util import Mm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
import compose
import editable


class EditableAxisTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def page(self, src):
        svg, _ = compose.run("const W=800,H=500;\n" + src, self.folder, 160)
        source = self.folder / "figure.svg"
        source.write_text(svg, encoding="utf8")
        dest = self.folder / "figure.pptx"
        editable.convert(source, dest)
        return Presentation(dest).slides[0]

    def check_axis(self, label, title, x, y):
        self.assertEqual(label.text, title)
        self.assertEqual(label.rotation, 270)
        self.assertEqual(label.text_frame.paragraphs[0].alignment, PP_ALIGN.CENTER)
        self.assertAlmostEqual(label.left + label.width/2, Mm(x), delta=2)
        self.assertAlmostEqual(label.top + label.height/2, Mm(y), delta=2)

    def test_series_vertical_title_near_left_edge(self):
        slide = self.page("""
            plots.series({
              id:'toy',kind:'line',x:110,y:40,w:640,h:390,
              keys:['sample'],xTicks:[0,1],yTicks:[0,1],
              xLabel:'Index',yLabel:'平均响应时间 (ms)',yGap:98,
              data:[{id:'i',series:'sample',x:0,y:0},{id:'j',series:'sample',x:1,y:1}]
            });
        """)
        chart = slide.shapes[0]
        axis = next(s for s in chart.shapes if s.name == "toy-axis")
        self.assertEqual(len(axis.shapes), 1)
        label = axis.shapes[0]
        self.check_axis(label, "平均响应时间 (ms)", 2.4, 47)
        self.assertGreater(label.width, Mm(20))  # unlimited by the left margin
        self.assertGreater(label.left + (label.width-label.height)/2, 0)
        self.assertEqual(label.text_frame.paragraphs[0].runs[0].font.size.pt, 8)
        self.assertFalse(slide.element.xpath(".//p:pic"))
        horizontal = next(s for s in chart.shapes if s.has_text_frame and s.text == "Index")
        self.assertEqual(horizontal.rotation, 0)

    def test_axis_in_scaled_panel(self):
        slide = self.page("""
            group('plot',()=>group('axis',()=>text(80,100,'Distance (m)'),
                  'rotate(-90 80 100)'), 'translate(20 30) scale(2)');
        """)
        self.check_axis(slide.shapes[0].shapes[0].shapes[0], "Distance (m)", 36, 46)

    def test_unsupported_rotations_remain_explicit(self):
        for transform, body in [
            ("rotate(45 60 100)", "text(60,100,'a')"),
            ("rotate(-90 65 100)", "text(60,100,'a')"),
            ("rotate(-90 60 100)", "text(60,100,'a',16,400,'black','start')"),
            ("rotate(-90 60 100)", "text(60,100,'a');text(60,100,'b')"),
            ("rotate(-90 60 100)", "rect(45,45,15,25,'black')"),
            ("rotate(-90 60 100) scale(2)", "text(60,100,'a')"),
        ]:
            with self.subTest(transform=transform, body=body):
                with self.assertRaisesRegex(ValueError, "rotate|rotation"):
                    self.page("group('axis',()=>{" + body + "},'" + transform + "');")


if __name__ == "__main__":
    unittest.main()
