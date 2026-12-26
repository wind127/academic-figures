"""Test routing by purpose, including ambiguous surface forms."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "academic-figures" / "scripts"))
from intent import route


class FigureIntentTests(unittest.TestCase):
    def test_briefs(self):
        briefs = {
            "framework": [
                "实验平台部署图", "画端到端流程示意图", "整体方法框架图，保留三个模块",
                "Show the architecture of the experimental setup", "Diagram the training workflow",
                "给出各模块的分支和输出", "模型结构图，不要消融结果", "方法框架图，交代门控机制",
            ],
            "concept": [
                "用一个算例解释权重的归一化", "只画一次阈值选择的示意图，柱状条标示分数",
                "不要总览，只画卷积原理图", "机制图里给出一个小型权重热图", "一个假设算例，用柱状图表示调整前后的分数",
                "A worked example with scores and an illustrative bar", "Why does this item disappear?",
            ],
            "evidence": [
                "PPT 中的实测曲线", "以测量记录重绘性能对比示意图", "实验结果图", "用示意风格画实测准确率",
                "根据 CSV 绘制各组分布", "A figure of measured errors with confidence intervals",
                "Plot the confusion matrix", "Ablation plot without a system diagram",
            ],
            "mixed": [
                "整体架构图和机制示意图", "框架图与示意图", "示意图和框架图", "框架图和实测图", "左图说明原理，右图是实测曲线",
                "实验结果叠加在系统拓扑图上", "方法框架图、机制图、消融对比",
                "A pipeline alongside a worked example", "Mechanism diagram plus measured rates",
            ],
            "unknown": ["", "照着上次的风格改图", "Give me a publication figure", "只修改颜色"],
        }
        for expected, requests in briefs.items():
            for request in requests:
                with self.subTest(request=request):
                    self.assertEqual(route(request), expected)


if __name__ == "__main__":
    unittest.main()
