# Academic Figures 可编辑学术插图

[English](README.md) · **简体中文**　 ·　 [一键安装](#一键安装) · [复现示例](#复现示例) · [下载 ET-BERT 中文版 PPTX](https://raw.githubusercontent.com/wind127/academic-figures/main/examples/et-bert/figure-zh.pptx)

为写学位论文、投稿和返修的研究生与科研人员设计的 **Codex Skill**。从方法描述、公式和 CSV 数据出发，画出可编辑的论文插图。审稿人要求局部修改时，保留已认可的部分。投稿前按真实栏宽检查字号、连线和灰度辨识度。

> 沿图追踪 `F109`。预训练时，ET-BERT 要预测什么？微调时，哪些参数会迁移到分类模型中？

[![ET-BERT 将相邻字节组成词元，在预训练时遮住 F109，再把编码器权重迁移到流量分类模型。](examples/et-bert/figure-zh.png)](examples/et-bert/figure-zh.pdf)

**[下载可编辑 PPTX](https://raw.githubusercontent.com/wind127/academic-figures/main/examples/et-bert/figure-zh.pptx)** · [SVG](examples/et-bert/figure-zh.svg) · [矢量 PDF](examples/et-bert/figure-zh.pdf) · [Python 绘图源码](examples/et-bert/build.py) · [图解与依据](examples/et-bert/README.md#中文)

本图依据 [Lin 等人的 ET-BERT 论文（WWW 2022）](https://arxiv.org/pdf/2202.06335#page=3)独立绘制。左栏的相邻字节 `F1` 和 `09` 组成词元 `F109`。中栏用 `[MASK]` 替换该词元，让模型根据上下文预测 `F109`。右栏的分类模型载入**预训练编码器的权重**，再用带标签的流量数据微调。

## 一键安装

把这一行复制给 Codex。

```text
安装 https://github.com/wind127/academic-figures/tree/main/skills/academic-figures 并运行其中的 scripts/setup_tools.py
```

完整工具需要 **Python 3.10+**（含 venv）和 **Node.js 18+**（含 npm）。安装脚本创建独立环境、检查依赖并试导出 PDF。它会复用可用的 Chromium 系浏览器，缺少时下载无头浏览器。只做方案和审图可仅安装 Skill。[手动安装和排错](docs/setup.md#中文安装说明)

打开新对话，附上相关正文、图稿或数据即可尝试。

| 你遇到的问题 | 可以直接这样说 |
|---|---|
| 方法图全是方框，看不出关键运算 | `$academic-figures 按所附方法直接出图，印宽 170 mm。画清两路在哪里共享参数、在哪里融合，交可编辑 PPTX 和 PDF。` |
| 审稿人只要求改一处 | `$academic-figures 只改第 3 页的残差连线，保留其他内容和页面。另存副本并核对差异。` |
| 屏幕上看得清，缩到单栏却看不清 | `$academic-figures 按 85 mm 印宽检查这份 PDF 的彩色和灰度效果，指出小字和容易误读的连线。只审不改。` |

## 交付内容

- **方法示意图**。用图形呈现计算、分支和参数共享。可选[原生 PPTX](skills/academic-figures/references/native.md) 或 SVG。已有 PPTX 转 PDF 需兼容的演示软件。
- **可复现数据图**。根据原始记录用代码绘制，保留缺测项、数据记录键和文件摘要。提供[折线、散点、区间与热图工具](skills/academic-figures/references/charts.md)。
- **排印检查**。核对等效字号、线宽和位图分辨率，生成灰度及两种色觉模拟预览，供投稿前逐项复看。
- **446 个离线 SVG**。支持中英文检索。安装后在本地打开 [assets/index.html](skills/academic-figures/assets/index.html)，同宽比较候选图标并查看署名。

支持中英文请求。新绘默认先给方案，明确要求**直接出图**即可连续完成设计、渲染和修改。只审图时保留原件。

## 复现示例

[查看本地复现步骤](docs/setup.md#rebuild-the-examples) · [阅读 Skill 入口](skills/academic-figures/SKILL.md)

[ET-BERT 中英文版](examples/et-bert/README.md#中文) · [掩码自编码器](examples/mae/) · [图块颜色统计](examples/patches/) · [合成数据混淆矩阵](examples/calibration/)

## 许可

原创代码、文档和示例采用 [MIT 许可](LICENSE)。第三方图标沿用各自许可，使用前请查阅[来源和署名说明](skills/academic-figures/ARTWORK.md)。
