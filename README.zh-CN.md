# Academic Figures 可编辑学术插图

[English](README.md) · **简体中文** · [一键安装](#一键安装) · [SparseDrive](#sparsedrive) · [ET-BERT](#et-bert) · [下载 v0.7.1](https://github.com/wind127/academic-figures/releases/tag/v0.7.1)

**审稿人只要求改一条箭头，整张图还得重画吗？**

研究生和科研人员把论文交给 Codex，就能拿到可在 PowerPoint 或 draw.io 里逐项修改的示意图和框架图。实验图由代码读取真实数据绘制，投稿前还能按实际栏宽检查。

## SparseDrive

[![SparseDrive 右转算例。左侧并行生成周车预测和自车候选，中间检查同一时刻的碰撞，右侧对比分数并选出 B。](examples/sparsedrive/figure-zh.png)](examples/sparsedrive/figure-zh.pdf)

**[下载可编辑幻灯片](examples/sparsedrive/figure-zh.pptx?raw=true)** · [draw.io](examples/sparsedrive/figure-zh.drawio?raw=true) · [一键安装](#一键安装) · [矢量 PDF](examples/sparsedrive/figure-zh.pdf) · [SVG](examples/sparsedrive/figure-zh.svg) · [PNG](examples/sparsedrive/figure-zh.png) · [绘图源码](examples/sparsedrive/draw.js) · [逐步图解](examples/sparsedrive/README.md#中文)

**先试改一个分数。** 用 PowerPoint 打开幻灯片，选中分数标签就能改。图里 A 原本有 0.5 分，因预测到碰撞降为零，B 以 0.4 分胜出。

这张原创示意图由 v0.3.0 结合项目绘图规范绘制。分数取自 [Sun 等人的 SparseDrive 论文图 4](https://arxiv.org/html/2405.19620v2#S3.F4)，仅用于说明选轨过程。

## 一键安装

如需导出可编辑的 `.drawio` 文件，请使用[当前源码中的绘图工具](docs/setup.md#用-drawio-编辑)。下方 v0.7.1 安装包尚未包含此功能。

复制给 Codex。首次安装需联网，准备 **Python 3.10+**（含 venv）和 **Node.js 18+**（含 npm）。

```text
安装或更新 https://github.com/wind127/academic-figures/tree/v0.7.1/skills/academic-figures 并在技能目录运行 python scripts/setup_tools.py 验证 PDF 导出。
```

导出测试通过后会显示 `Ready`。自行安装可看 [ZIP 安装与排错](docs/setup.md#中文安装说明)。

在新对话中附上论文，试试这一句。

```text
请用 $academic-figures 根据所附论文直接绘制一张中文核心机制示意图和一张中文整体框架图。
```

## 根据读者的问题选择图种

| 读者想知道什么 | Skill 怎样画 |
|---|---|
| 哪一步改变了结果？ | [机制示意图](skills/academic-figures/references/concept.md)用一个算例串起判断条件、关键变换和结果。 |
| 输入经过哪些模块？ | [框架图](skills/academic-figures/references/framework.md)沿对象追踪分支和汇合，画清每项产物的实际去向。 |
| 实测差异有多大？ | [实验结果图](skills/academic-figures/references/charts.md)只用代码读取真实记录或已核实的原表，逐点核查。禁止用 AI 生成实验图或补造数据。 |

v0.7.1 的[绘图流程](skills/academic-figures/references/studio.md)会引导 Codex 按图种查看样张，为每次成功渲染的草稿保留彩色和灰度校样。两张图可以沿用[同一套颜色、标记和示意算例](skills/academic-figures/references/paper-style.md)，分别安排版面。投稿前请对照论文核查选定的两张图。

新图默认用黑色文字、公式和数学符号，按实际印宽统一同级字号。上下标可以在 PowerPoint 中直接编辑，导出时还能检查箭头是否绕行。绘制示意图和框架图时，程序会自动筛查疑似装饰性的横竖分隔线，请逐条复核，保留坐标轴、网格等有实际含义的线条。[排版与连线规则](skills/academic-figures/references/profiles.md)

## ET-BERT

**模型看到 `[MASK]` 时，要预测什么？** 从左栏的相邻字节 `F1` 和 `09` 开始，沿箭头找到中栏的预测目标 `F109`。右栏的分类模型继承预训练编码器的权重，再用带标签的流量微调。

[![ET-BERT 把相邻字节组成词元，预测被遮住的词元，再将预训练编码器迁移到流量分类任务。](examples/et-bert/figure-zh.png)](examples/et-bert/figure-zh.pdf)

**[可编辑 PPTX](examples/et-bert/figure-zh.pptx?raw=true)** · [draw.io](examples/et-bert/figure-zh.drawio?raw=true) · [矢量 PDF](examples/et-bert/figure-zh.pdf) · [SVG](examples/et-bert/figure-zh.svg) · [PNG](examples/et-bert/figure-zh.png) · [Python 源码](examples/et-bert/build.py) · [英文版](README.md#et-bert)

这是依据 [Lin 等人的论文（WWW 2022）](https://arxiv.org/pdf/2202.06335#page=3)专门设计的原始示例。[查看逐步图解](examples/et-bert/README.md#中文)。

## 更多用法

| 你遇到的问题 | 可以直接这样说 |
|---|---|
| 审稿人只要求改一处 | `$academic-figures 只改第 3 页的残差连线，另存副本，检查其他页和所有标签保持不变。` |
| 实验结果图需要复现 | `$academic-figures 用 Python 根据所附 CSV 绘图，保留缺失值，附上脚本和数据对应关系。` |
| 图缩到单栏后看不清 | `$academic-figures 按 85 mm 印宽检查 PDF 的彩色和灰度效果，指出小字和容易误读的连线。只审不改。` |

支持中英文请求、[可编辑框架图](skills/academic-figures/references/framework.md)、[数据图](skills/academic-figures/references/charts.md)、排印检查和 [446 个离线 SVG 图标](skills/academic-figures/assets/index.html)。新绘可以先看方案，也可以要求直接出图。点云等包含大量矢量对象的图，转换为 PPTX 可能耗时较长。

## 复现示例

[本地复现步骤](docs/setup.md#rebuild-the-examples) · [Skill 入口](skills/academic-figures/SKILL.md) · [SparseDrive](examples/sparsedrive/) · [ET-BERT](examples/et-bert/) · [单步示意图](examples/mechanism/) · [掩码自编码器](examples/mae/) · [图块颜色统计](examples/patches/) · [合成数据混淆矩阵](examples/calibration/)

## 许可

原创代码、文档和示例采用 [MIT 许可](LICENSE)。第三方图标沿用各自许可，使用前请查阅[来源和署名说明](skills/academic-figures/ARTWORK.md)。

---

![隐私策略：本地优先](https://img.shields.io/badge/隐私-本地优先-007f72?style=flat-square) ![适用于 Codex Skill](https://img.shields.io/badge/适用平台-Codex%20Skill-3265bc?style=flat-square) [![版本 v0.7.1](https://img.shields.io/badge/版本-v0.7.1-2b7a4b?style=flat-square)](https://github.com/wind127/academic-figures/releases/tag/v0.7.1) [![MIT 许可](https://img.shields.io/badge/许可-MIT-536579?style=flat-square)](LICENSE)
