"""Original schematic of Lin et al., WWW 2022. No paper assets or traffic records."""

import argparse
import math
import sys
from contextlib import contextmanager
from pathlib import Path
from xml.sax.saxutils import escape
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Mm
from pptx.dml.color import RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "skills" / "academic-figures"
sys.path.insert(0, str(ROOT / "scripts"))
from native import Canvas
from compose import build

W, H, MM = 2200, 1300, 182
U = MM / W
PT = U * 72 / 25.4
ink = "#172637"
white = "#FFFFFF"
quiet = "#364D61"
muted = "#6B8194"
blue = "#256CA4"
sky = "#DAEBF9"
navy = "#234965"
rust = "#B25719"
amber = "#FFDBAE"
peach = "#FCE8D6"
teal = "#187768"
mint = "#D6EDE3"
leaf = "#EDF6EB"
purple = "#674D98"
lilac = "#EAE2F8"
purple_bg = "#F5F0FC"
gray = "#EDF2F6"
red = "#A64350"
pink = "#FBDDE1"
data = bytes.fromhex("6A F1 09 B2 7C")
words = [data[i : i + 2].hex().upper() for i in range(4)]


class Board:
    def __init__(self, zh):
        self.zh = zh
        self.page = Canvas(MM, H * U)
        self.page.deck.core_properties.author = "wind127"
        self.page.deck.core_properties.last_modified_by = "wind127"
        self.page.deck.core_properties.title = "ET-BERT"
        self.objects = self.page.slide.shapes
        self.i = 0
        self.svg = []

    def tr(self, en, zh):
        return zh if self.zh else en

    def uid(self):
        self.i += 1
        return f"element-{self.i}"

    @contextmanager
    def group(self, name):
        start = len(self.objects)
        self.svg.append(f'<g id="{name}">')
        yield
        self.svg.append("</g>")
        g = self.objects.add_group_shape(list(self.objects)[start:])
        g.name = name

    def rect(self, x, y, w, h, fill=white, edge=None, sw=2, r=0, dash=False, oval=False):
        kind = MSO_SHAPE.OVAL if oval else MSO_SHAPE.ROUNDED_RECTANGLE if r else MSO_SHAPE.RECTANGLE
        obj = self.page.shape(
            self.uid(),
            x * U,
            y * U,
            w * U,
            h * U,
            kind=kind,
            fill=fill,
            stroke=edge,
            width=sw * PT,
            dashed=dash,
        )
        if r and not oval:
            obj.adjustments[0] = min(r / min(w, h), 0.5)
        common = f' fill="{fill or "none"}" stroke="{edge or "none"}" stroke-width="{sw}"'
        if dash:
            common += ' stroke-dasharray="10 7"'
        if oval:
            self.svg.append(
                f'<ellipse cx="{x + w / 2}" cy="{y + h / 2}" rx="{w / 2}" ry="{h / 2}"{common}/>'
            )
        else:
            self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"{common}/>')

    def dot(self, x, y, r, fill, edge=None, sw=2):
        self.rect(x - r, y - r, 2 * r, 2 * r, fill, edge, sw, oval=True)

    def txt(self, x, y, s, size=32, bold=False, color=ink, width=None, mathfont=False, italic=False):
        s = str(s)
        # A textbox can be wider than its ink. Keep the shape on the page.
        ww = min(
            width or max(62, sum(1.1 if ord(ch) > 255 else 0.69 for ch in s) * size + 16),
            2 * min(x, W - x) - 1,
        )
        hh = size * 1.36
        font = "Times New Roman" if mathfont else "Arial"
        self.page.text(
            self.uid(),
            (x - ww / 2) * U,
            (y - hh / 2) * U,
            ww * U,
            hh * U,
            s,
            size=size * PT,
            bold=bold,
            color=color,
            font=font,
            italic=italic,
        )
        style = "italic" if italic else "normal"
        self.svg.append(
            f'<text x="{x}" y="{y}" text-anchor="middle" dominant-baseline="central" '
            f'font-family="{font},Microsoft YaHei,Noto Sans CJK SC,sans-serif" font-size="{size}" '
            f'font-weight="{700 if bold else 400}" font-style="{style}" fill="{color}">{escape(s)}</text>'
        )

    def poly(self, points, color):
        pts = [(round(x * 100), round(y * 100)) for x, y in points]
        b = self.objects.build_freeform(*pts[0], scale=Mm(U) / 100)
        b.add_line_segments(pts[1:], close=True)
        p = b.convert_to_shape()
        p.name = self.uid()
        p.fill.solid()
        p.fill.fore_color.rgb = RGBColor.from_string(color[1:])
        p.line.fill.background()
        p.shadow.inherit = False
        self.svg.append(
            '<polygon fill="' + color + '" points="' + " ".join(f"{a},{b}" for a, b in points) + '"/>'
        )

    def line(self, points, color=ink, sw=3, arrow=False, dash=False, tip=16):
        p = list(points)
        if arrow:
            x, y = p[-1]
            a, b = p[-2]
            v = math.hypot(x - a, y - b)
            dx, dy = (x - a) / v, (y - b) / v
            p[-1] = (x - tip * 0.8 * dx, y - tip * 0.8 * dy)
            self.poly(
                [
                    (x, y),
                    (x - tip * dx + tip * 0.43 * dy, y - tip * dy - tip * 0.43 * dx),
                    (x - tip * dx - tip * 0.43 * dy, y - tip * dy + tip * 0.43 * dx),
                ],
                color,
            )
        self.page.arrow(
            self.uid(),
            [(x * U, y * U) for x, y in p],
            color=color,
            width=sw * PT,
            head=False,
            dashed=dash,
        )
        extra = ' stroke-dasharray="9 7"' if dash else ""
        self.svg.append(
            '<polyline points="'
            + " ".join(f"{x},{y}" for x, y in p)
            + f'" fill="none" stroke="{color}" stroke-linejoin="round" stroke-width="{sw}"{extra}/>'
        )

    def arr(self, x, y, u, v, color=ink, sw=3.5, tip=16):
        self.line([(x, y), (u, v)], color, sw, True, tip=tip)

    def chip(self, x, y, w, h, s, fill, edge, size=29, bold=False, r=6):
        self.rect(x - w / 2, y - h / 2, w, h, fill, edge, 2, r)
        self.txt(x, y, s, size, bold, width=w)

    def vec(self, x, y, w, h, colors):
        unit = w / len(colors)
        for i, col in enumerate(colors):
            self.rect(x + unit * i, y, unit - 0.6, h, col)
        self.rect(x, y, w, h, None, quiet, 1.8)

    def save(self, path):
        import json

        js = f"const W={W},H={H};\nraw(" + json.dumps("".join(self.svg), ensure_ascii=False) + ");"
        build(js, HERE, path, MM)
        # Freeforms and grouped connectors also occupy shape IDs.
        ids = [n.get("id") for n in self.page.slide.element.xpath(".//p:cNvPr")]
        if len(ids) != len(set(ids)):
            raise ValueError("Slide contains duplicate shape IDs")
        self.page.save(path / "figure.pptx")


def panels(g):
    for name, a, b, co, t in [
        ("traffic", 7, 615, "#E9F3E2", g.tr("(a) Traffic representation", "(a) 流量表征构造")),
        ("train", 634, 1566, "#FCE4D0", g.tr("(b) Self-supervised pre-training", "(b) 自监督预训练")),
        ("adapt", 1585, 2193, "#F1EAFB", g.tr("(c) Task-specific fine-tuning", "(c) 下游任务微调")),
    ]:
        with g.group(name + "-panel"):
            g.rect(a, 7, b - a, 1286, co, ink, 2.7, dash=True)
            g.rect(a + 12, 84, b - a - 24, 1196, white, ink, 2.3, 25)
            g.txt((a + b) / 2, 45, t, 39, True)


def client_server(g):
    with g.group("encrypted-session"):
        g.txt(311, 129, g.tr("Encrypted session", "加密会话"), 36, True)
        # Client with a message view and radio status.
        g.rect(66, 174, 91, 145, white, navy, 5, 15)
        g.rect(74, 193, 75, 102, sky, r=5)
        g.rect(99, 181, 25, 5, navy, r=2)
        g.rect(81, 207, 49, 25, blue, r=7)
        g.poly([(87, 227), (87, 240), (99, 227)], blue)
        for x in (92, 105, 118):
            g.dot(x, 219, 3.5, white)
        g.rect(100, 247, 40, 24, teal, r=6)
        g.poly([(135, 265), (135, 278), (123, 265)], teal)
        g.dot(111, 306, 5, white, navy, 2.4)
        for j in range(3):
            x, y = 474, 188 + 39 * j
            if not j:
                g.poly([(x, y), (x + 23, y - 18), (x + 99, y - 18), (x + 78, y)], "#89AABD")
            g.poly([(x + 78, y), (x + 99, y - 18), (x + 99, y + 17), (x + 78, y + 35)], "#3B627D")
            g.rect(x, y, 78, 35, "#DDEAF0", navy, 2.8, 4)
            for k in range(3):
                g.rect(x + 10 + 8 * k, y + 9, 3.5, 17, quiet)
            g.dot(x + 60, y + 17, 6, teal)
        g.arr(180, 207, 451, 207, blue, 4.5, 19)
        g.arr(451, 276, 180, 276, rust, 4.5, 19)
        for x in (206, 245, 284, 323):
            g.rect(x, 194, 28, 26, sky, blue, 2.3, 3)
        for x in (286, 325, 364, 403):
            g.rect(x, 263, 28, 26, amber, rust, 2.3, 3)
        g.txt(112, 349, g.tr("Client", "客户端"), 30, True)
        g.txt(522, 349, g.tr("Server", "服务端"), 30, True)
        g.arr(311, 310, 311, 377, ink, 3.5, 18)


def traffic(g):
    client_server(g)
    with g.group("directional-bursts"):
        t = g.tr
        g.txt(311, 407, t("Group by packet direction", "按传输方向划分 BURST"), 33, True)
        # Schematic signed packet sizes, arrival order only.
        vals = [
            44,
            75,
            39,
            -33,
            -49,
            -25,
            -53,
            35,
            69,
            47,
            57,
            81,
            39,
            -57,
            -76,
            -47,
            -27,
            -52,
            -38,
            30,
            53,
            23,
            69,
            -36,
            -50,
        ]
        g.rect(212, 434, 121, 165, "#E9F3FD", blue, 2.4, 6, True)
        g.arr(66, 525, 578, 525, ink, 2.6, 15)
        for j, v in enumerate(vals):
            g.rect(
                76 + 20 * j,
                525 - max(0, v),
                13,
                abs(v),
                "#5994CA" if v > 0 else "#E79A55",
                blue if v > 0 else rust,
                1.6,
            )
        g.txt(52, 480, "+", 33, True, blue)
        g.txt(52, 569, "−", 35, True, rust)
        g.txt(274, 560, "BURST", 29, True, blue)
        g.txt(493, 579, t("Order", "包序"), 28)
        for a, b in ((212, 61), (333, 558)):
            g.line([(a, 600), (b, 662)], blue, 2.6, dash=True)
        g.txt(311, 630, t("Sample bytes", "示例字节"), 30, True)
    with g.group("byte-bigrams"):
        for j, b in enumerate(data):
            g.chip(107 + 102 * j, 700, 88, 60, f"{b:02X}", sky, blue, 32, True)
        for j, s in enumerate(words):
            cx = 158 + 102 * j
            for off in (-51, 51):
                g.line([(cx + off, 731), (cx, 775)], quiet, 2.8)
            co, ed = (sky, blue) if j < 2 else (amber, rust)
            g.chip(cx, 808, 96, 59, s, co, ed, 29, True)
            if j == 1:
                g.rect(cx - 47, 779, 94, 58, None, red, 3.5, 6)
        for x, col, s in [(209, blue, "A"), (413, rust, "B")]:
            g.line([(x - 94, 849), (x - 94, 863), (x + 94, 863), (x + 94, 849)], col, 3.5)
            g.txt(x, 893, t("Segment ", "子段 ") + s, 30, True, col)
        g.txt(311, 954, t("Construct a sub-BURST pair", "构造子段对"), 33, True)
    with g.group("same-or-random"):
        g.chip(109, 1106, 92, 60, "A", sky, blue, 35, True)
        g.line([(155, 1106), (205, 1106), (205, 1045), (272, 1045)], ink, 3.2, True)
        g.line([(205, 1106), (205, 1178), (272, 1178)], ink, 3.2, True)
        g.dot(205, 1106, 5, ink)
        for y, key, col, ed, caption in [
            (1178, "B", amber, rust, t("Same BURST", "同一 BURST")),
            (1045, "B′", lilac, purple, t("Other BURST", "其他 BURST")),
        ]:
            g.chip(312, y, 65, 56, key, col, ed, 32, True)
            g.txt(463, y, caption, 29, True)
            g.txt(243, y - 30, "50%", 28)
        g.txt(312, 1244, t("Unlabeled traffic", "无标签流量"), 29, False, quiet)


# Semantic colors persist from the raw byte pairs to the two pre-training heads.
slots = [
    (sky, blue),
    (sky, blue),
    (pink, red),
    (gray, muted),
    (amber, rust),
    (amber, rust),
    (gray, muted),
]
seq = ["[CLS]", words[0], "[MASK]", "[SEP]", *words[2:], "[SEP]"]
pal = [
    [blue, sky, "#80B6E2", "#4A93D3", "#B4D8F2"],
    [teal, mint, "#63B5A3", "#B5DDCE", "#329984"],
    [red, pink, "#CD7584", "#ECA6B4", "#F9D6D6"],
    [muted, gray, "#B7C5D3", "#7A98A7", "#D4DFE7"],
    [rust, amber, "#F0B26C", "#D58636", "#FBCE96"],
    [purple, lilac, "#C5AEEA", "#9670C7", "#AC98D6"],
]


def embeddings(g):
    t = g.tr
    with g.group("paired-token-input"):
        g.txt(
            1100,
            1244,
            t("Same-origin pair with one masked token", "同源子段对中遮蔽一个词元"),
            30,
            False,
            quiet,
        )
        for j, token in enumerate(seq):
            cx = 860 + 102 * j
            co, ed = slots[j]
            w = 106 if j == 2 else 86 if j in (1, 3) else 94
            g.chip(cx, 1178, w, 56, token, co, ed, 26 if j == 2 else 28, j == 2)
            g.arr(cx, 1148, cx, 1116, quiet, 2.6, 13)
        # The unaltered second segment supplies the positive example.
        g.rect(589, 1158, 69, 40, white)
        g.arr(573, 1178, 686, 1178, ink, 4.2, 19)
        g.txt(750, 1178, t("Input", "输入"), 30, True)
    with g.group("embedding-sum"):
        g.rect(668, 869, 864, 243, "#F7FAFC", quiet, 2, 14)
        xs = [860 + j * 102 for j in range(7)]
        g.txt(
            1100,
            905,
            t("Embedding sum at each position  ·  768 dimensions", "逐位置相加得到 768 维嵌入向量"),
            32,
            True,
        )
        for r, s in enumerate([t("Segment", "子段"), t("Position", "位置"), t("Token", "词元")]):
            y = 957 + 63 * r
            g.txt(742, y, s, 29, True)
            for j, x in enumerate(xs):
                if r == 0:
                    g.chip(
                        x,
                        y,
                        86,
                        36,
                        "A" if j < 4 else "B",
                        *(slots[1] if j < 4 else slots[4]),
                        27,
                        True,
                        3,
                    )
                if r == 1:
                    g.chip(x, y, 86, 36, j + 1, mint, teal, 27, False, 3)
                if r == 2:
                    i = [0, 1, 2, 3, 4, 5, 3][j]
                    g.vec(x - 43, y - 17, 86, 34, pal[i])
                if r < 2:
                    g.txt(x, y + 31, "+", 26, True)
        g.arr(1100, 867, 1100, 817, ink, 4, 18)


def network(g, columns, colors, rad, stroke, link):
    for l, r in zip(columns, columns[1:]):
        for a in l:
            for b in r:
                g.line([a, b], link, stroke)
    for i, points in enumerate(columns):
        for x, y in points:
            g.dot(x, y, rad, colors[i][0], colors[i][1], 2.7)


def encoder(g):
    t = g.tr
    with g.group("bidirectional-transformer"):
        # A stack of layers. Within a layer, show token connectivity, not fitted weights.
        for k, col in [(2, "#92B8D5"), (1, "#C4DFF2"), (0, "#E9F4FC")]:
            g.rect(680 + 13 * k, 568 - 11 * k, 800, 246, col, navy, 2.6, 15)
        g.txt(
            1080, 606, t("Bidirectional Transformer  × 12", "双向 Transformer 编码器  × 12"), 36, True
        )
        g.rect(725, 629, 330, 146, "#A8C7DE", navy, 2, 10)
        g.rect(717, 635, 330, 146, "#D9EBF5", navy, 2, 10)
        g.rect(709, 641, 330, 146, white, navy, 2.4, 10)
        network(
            g,
            [[(739 + 45 * j, y) for j in range(7)] for y in (715, 665)],
            [(mint, teal), (sky, blue)],
            10.5,
            1.9,
            "#90A8BC",
        )
        g.txt(874, 757, t("12 attention heads", "12 头自注意力"), 30, True)
        g.arr(1056, 713, 1115, 713, ink, 3.6, 17)
        g.rect(1118, 641, 330, 146, white, navy, 2.4, 10)
        network(
            g,
            [
                [(x, 689 + 21 * (i - (n - 1) / 2)) for i in range(n)]
                for x, n in [(1191, 3), (1283, 4), (1375, 3)]
            ],
            [(sky, blue), (lilac, purple), (amber, rust)],
            9.3,
            2.1,
            "#8DA2B6",
        )
        g.txt(1283, 757, t("Feed-forward layer", "前馈网络"), 30, True)
    with g.group("contextual-representations"):
        for j in range(7):
            x = 860 + 102 * j
            g.arr(x, 545, x, 510, quiet, 2.8, 14)
            k = [0, 1, 2, 3, 4, 5, 3][j]
            g.vec(
                x - 43,
                467,
                86,
                38,
                [pal[k][2], pal[1][j % 5], pal[k][0], pal[0][(j + 2) % 5], pal[k][4]],
            )
        g.arr(860, 466, 860, 390, blue, 4, 18)
        g.line([(1064, 466), (1064, 426), (1321, 426), (1321, 390)], red, 4, True)
        g.txt(780, 427, "[CLS]", 30, True, blue)
        g.txt(985, 427, "[MASK]", 30, True, red)
        g.txt(742, 486, t("States", "隐状态"), 29, True)


def objectives(g):
    t = g.tr
    with g.group("joint-objective"):
        for x, sign, size in [
            (948, "L", 42),
            (993, "=", 38),
            (1039, "L", 42),
            (1140, "+", 38),
            (1185, "L", 42),
        ]:
            g.txt(x, 131, sign, size, False, ink, mathfont=True, italic=sign == "L")
        g.txt(1081, 146, "SBP", 27, False, mathfont=True)
        g.txt(1233, 146, "MBM", 27, False, mathfont=True)
        g.line([(879, 193), (879, 134), (913, 134)], ink, 3.4, True)
        g.line([(1321, 193), (1321, 134), (1290, 134)], ink, 3.4, True)
    with g.group("same-origin-burst-prediction"):
        g.rect(672, 192, 415, 195, "#F1F7FD", blue, 2.8, 14)
        g.txt(879, 230, t("Same origin (SBP)", "同源判别（SBP）"), 34, True)
        for cx, b, col, edge, caption in [
            (788, "B", amber, rust, t("Same", "同源")),
            (971, "B′", lilac, purple, t("Different", "异源")),
        ]:
            g.chip(cx - 34, 294, 63, 54, "A", sky, blue, 30, True)
            g.chip(cx + 34, 294, 63, 54, b, col, edge, 30, True)
            g.txt(cx, 353, caption, 30)
    with g.group("masked-burst-model"):
        g.rect(1113, 192, 415, 195, "#FFF3F1", red, 2.8, 14)
        g.txt(1321, 230, t("Masked token (MBM)", "掩码预测（MBM）"), 34, True)
        g.chip(1220, 294, 139, 54, "[MASK]", pink, red, 31, True)
        g.arr(1303, 294, 1363, 294, red, 3.8, 17)
        g.chip(1432, 294, 115, 54, words[1], sky, red, 31, True)
        g.rect(1375, 267, 114, 54, None, red, 3.5, 6)
        g.txt(1321, 353, t("Target the original token", "目标为原始词元"), 30)


def finetuning(g):
    t = g.tr
    with g.group("labeled-packet-or-flow"):
        g.txt(1889, 129, t("Labeled traffic", "有标签流量"), 36, True)
        # One packet versus five consecutive packets joined for flow input.
        for x, y in [(1668, 223)] + [(1940 + 15 * i, 270 - 23 * i) for i in range(4, -1, -1)]:
            g.rect(x, y, 137, 60, white, navy, 3, 6)
            g.rect(x + 5, y + 6, 31, 48, blue, r=3)
            for j, h in enumerate([13, 30, 18, 35, 26, 11, 31]):
                g.rect(x + 45 + 12 * j, y + 30 - h / 2, 7, h, teal if j % 3 else blue)
        g.txt(1875, 251, t("or", "或"), 32, True)
        g.txt(1737, 363, t("One packet", "单个数据包"), 30, True)
        g.txt(2040, 363, t("Flow (5 packets)", "流（连续 5 包）"), 30, True)
        g.line([(1737, 389), (1737, 412), (2040, 412), (2040, 389)], ink, 3.2)
        g.arr(1889, 412, 1889, 453, ink, 3.6)
        for i, (x, w, token) in enumerate(
            [
                (1695, 110, "[CLS]"),
                (1811, 93, "t₁"),
                (1902, 70, "…"),
                (1993, 93, "tₙ"),
                (2100, 106, "[SEP]"),
            ]
        ):
            fill, edge = (gray, muted) if i == 4 else (sky, blue)
            if i not in (1, 2, 3):
                g.chip(x, 485, w, 55, token, fill, edge, 29)
            else:
                g.rect(x - w / 2, 457.5, w, 55, fill, edge, 2, 6)
                g.txt(x, 483, token, 34, False, mathfont=True, italic=True)
        g.arr(1889, 518, 1889, 576, ink, 3.8)
    with g.group("fine-tuned-encoder"):
        for k, col in [(2, "#92B8D5"), (1, "#C4DFF2"), (0, "#E9F4FC")]:
            g.rect(1670 + 12 * k, 601 - 10 * k, 419, 200, col, navy, 2.6, 15)
        g.txt(1879, 647, t("ET-BERT encoder", "ET-BERT 编码器"), 36, True)
        network(
            g,
            [[(1744 + 45 * j, y) for j in range(7)] for y in (689, 740)],
            [(sky, blue), (lilac, purple)],
            10,
            1.8,
            "#8AA5C2",
        )
        g.txt(1879, 773, t("12 trainable layers", "12 层均参与微调"), 29)
        g.arr(1889, 803, 1889, 847, ink, 3.8)
    with g.group("parameter-transfer"):
        g.rect(1538, 614, 78, 136, white)
        g.txt(1575, 649, t("Transfer", "迁移"), 29, True, purple)
        g.txt(1575, 685, t("weights", "参数"), 29, True, purple)
        g.line([(1508, 721), (1667, 721)], purple, 5, True, True, 21)
    with g.group("classification-head"):
        g.vec(1748, 853, 282, 42, pal[5] + pal[1][::-1] + pal[0])
        g.txt(2094, 873, "[CLS]", 30, True)
        g.arr(1889, 900, 1889, 943, ink, 3.8)
        g.rect(1650, 945, 478, 107, purple_bg, purple, 2.7, 14)
        network(
            g,
            [
                [(x, 998 + 22 * (i - (n - 1) / 2)) for i in range(n)]
                for x, n in [(1688, 3), (1765, 4), (1842, 3)]
            ],
            [(sky, blue), (lilac, purple), (mint, teal)],
            9,
            2.3,
            "#917EAF",
        )
        g.txt(1986, 997, t("Classifier", "分类器"), 34, True)
        g.arr(1889, 1054, 1889, 1092, ink, 3.8)
    with g.group("traffic-classes"):
        g.txt(1889, 1115, t("Example traffic classes", "流量类别示例"), 32, True)
        x = 1710
        g.rect(x - 50, 1158, 85, 51, blue, r=15)
        g.poly([(x - 36, 1203), (x - 36, 1222), (x - 14, 1203)], blue)
        for j in range(3):
            g.dot(x - 27 + j * 19, 1184, 5, white)
        g.rect(1844, 1156, 90, 62, teal, r=13)
        g.poly([(1878, 1169), (1878, 1205), (1910, 1187)], white)
        g.rect(2033, 1151, 39, 52, lilac, purple, 4, r=18)
        for j in range(3):
            g.rect(2043, 1163 + 9 * j, 19, 4, purple, r=2)
        g.line(
            [
                (2022, 1179),
                (2022, 1196),
                (2032, 1209),
                (2042, 1213),
                (2063, 1213),
                (2073, 1209),
                (2083, 1196),
                (2083, 1179),
            ],
            purple,
            5,
        )
        g.line([(2052, 1214), (2052, 1226)], purple, 5)
        g.line([(2032, 1226), (2073, 1226)], purple, 5)
        for x, s in [
            (1703, t("Chat", "即时通信")),
            (1889, t("Streaming", "流媒体")),
            (2052, t("VoIP", "网络通话")),
        ]:
            g.txt(x, 1250, s, 29, True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for both language versions")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    for lang in ("en", "zh"):
        g = Board(lang == "zh")
        panels(g)
        traffic(g)
        embeddings(g)
        encoder(g)
        objectives(g)
        finetuning(g)
        g.save(args.output / lang)


if __name__ == "__main__":
    main()
