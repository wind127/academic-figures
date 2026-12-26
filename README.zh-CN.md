# Academic Figures 可编辑学术插图

[English](README.md) · **简体中文** · [一键安装](#一键安装) · [SparseDrive](#sparsedrive) · [ET-BERT](#et-bert) · [AutoCCL](#autoccl) · [下载 v0.6.0](https://github.com/wind127/academic-figures/releases/tag/v0.6.0)

![privacy](https://img.shields.io/badge/privacy-local--first-007f72?style=flat-square) ![target](https://img.shields.io/badge/target-Codex%20Skill-3265bc?style=flat-square) [![release](https://img.shields.io/badge/release-v0.6.0-2b7a4b?style=flat-square)](https://github.com/wind127/academic-figures/releases/tag/v0.6.0) [![license](https://img.shields.io/badge/license-MIT-536579?style=flat-square)](LICENSE)

**给 Codex 一篇论文，得到能在 PowerPoint 里继续修改的学术插图。** 这款 Skill 面向研究生和科研人员。用一张图讲清关键决策或整套方法，用代码把原始记录画成实验图。返修时可以只改一条支路，投稿前按实际栏宽检查文字和连线。

## SparseDrive

**轨迹 A 原本得分最高，为什么最后选了 B？** 沿蓝色轨迹看路口。按预测，自车沿 A 行驶会与橙色车辆在同一时刻发生碰撞，A 的分数从 0.5 降至 0。B 保留 0.4 分，成为首选。

[![SparseDrive 右转算例。左侧并行生成周车预测和自车候选，中间检查同一时刻的碰撞，右侧对比分数并选出 B。](examples/sparsedrive/figure.png)](examples/sparsedrive/figure.pdf)

**[可编辑 PPTX](https://raw.githubusercontent.com/wind127/academic-figures/v0.6.0/examples/sparsedrive/figure.pptx)** · [矢量 PDF](examples/sparsedrive/figure.pdf) · [SVG](examples/sparsedrive/figure.svg) · [PNG](examples/sparsedrive/figure.png) · [绘图源码](examples/sparsedrive/draw.js) · [逐步图解](examples/sparsedrive/README.md#中文)

这张原创示意图由 v0.3.0 结合项目绘图规范绘制。分数取自 [Sun 等人的 SparseDrive 论文图 4](https://arxiv.org/html/2405.19620v2#S3.F4)，仅用于说明选轨过程。

## 一键安装

将这一行复制给 Codex，或[下载独立安装包](https://github.com/wind127/academic-figures/releases/download/v0.6.0/academic-figures-v0.6.0.zip)。

```text
安装或更新 https://github.com/wind127/academic-figures/tree/v0.6.0/skills/academic-figures 并在技能目录运行 python scripts/setup_tools.py。
```

需要 **Python 3.10+**（含 venv）和 **Node.js 18+**（含 npm）。安装脚本会创建独立环境并试导出 PDF。[手动安装、升级与排错](docs/setup.md#中文安装说明)

在新对话中附上论文，试试这一句。

```text
$academic-figures 请根据这篇论文直接绘制一张高质量的中文整体方法框架图。
```

## 根据读者的问题选择图种

| 读者想知道什么 | Skill 怎样画 |
|---|---|
| 哪一步改变了结果？ | [机制示意图](skills/academic-figures/references/concept.md)用一个算例串起判断条件、关键变换和结果。 |
| 输入经过哪些模块？ | [框架图](skills/academic-figures/references/framework.md)沿对象追踪分支和汇合，画清每项产物的实际去向。 |
| 实测差异有多大？ | [实验结果图](skills/academic-figures/references/charts.md)只用代码读取真实记录或已核实的原表，逐点核查。禁止用 AI 生成实验图或补造数据。 |

同篇论文可用[共享样式表](skills/academic-figures/references/paper-style.md)统一对象配色、标记和线型。若两幅图需要沿用同一算例，请同时指定数值和对象编号，交稿前再并排核对。

新图默认用黑色文字、公式和数学符号，按实际印宽统一同级字号。上下标可以在 PowerPoint 中直接编辑，导出时还能检查箭头是否绕行。[排版与连线规则](skills/academic-figures/references/profiles.md)

## ET-BERT

**模型看到 `[MASK]` 时，要预测什么？** 从左栏的相邻字节 `F1` 和 `09` 开始，沿箭头找到中栏的预测目标 `F109`。右栏的分类模型继承预训练编码器的权重，再用带标签的流量微调。

[![ET-BERT 把相邻字节组成词元，预测被遮住的词元，再将预训练编码器迁移到流量分类任务。](examples/et-bert/figure-zh.png)](examples/et-bert/figure-zh.pdf)

**[可编辑 PPTX](https://raw.githubusercontent.com/wind127/academic-figures/v0.6.0/examples/et-bert/figure-zh.pptx)** · [矢量 PDF](examples/et-bert/figure-zh.pdf) · [SVG](examples/et-bert/figure-zh.svg) · [PNG](examples/et-bert/figure-zh.png) · [Python 源码](examples/et-bert/build.py) · [英文版](examples/et-bert/figure.png)

这是依据 [Lin 等人的论文（WWW 2022）](https://arxiv.org/pdf/2202.06335#page=3)专门设计的原始示例。[查看逐步图解](examples/et-bert/README.md#中文)。

## AutoCCL

**一篇论文，一句提示词，全程没有人工修图。** 在无历史对话的新会话中，Codex 加载本 Skill，读取去掉原图和图注的 [AutoCCL 论文文本](https://www.usenix.org/conference/nsdi25/presentation/xu-guanbin)，自主绘制并检查了三版，最终交付下图。

[![AutoCCL 测量双 GPU 执行 AllGather 的耗时，搜索配置，再将下一次试用的配置广播给组内节点。](examples/autoccl/figure.png)](examples/autoccl/figure.pdf)

**[可编辑 PPTX](https://raw.githubusercontent.com/wind127/academic-figures/v0.6.0/examples/autoccl/figure.pptx)** · [矢量 PDF](examples/autoccl/figure.pdf) · [SVG](examples/autoccl/figure.svg) · [PNG](examples/autoccl/figure.png) · [绘图源码](examples/autoccl/draw.js) · [原始提示词与图解](examples/autoccl/README.md#中文)

沿红色标出的线程数看它怎样从 **32 变成 64**。主节点根据通信耗时决定下一步尝试的参数，再将配置同步给组内所有节点。这里的 64 是论文算例中下一次要试的线程数，最优值仍需后续测量。

## 更多用法

| 你遇到的问题 | 可以直接这样说 |
|---|---|
| 审稿人只要求改一处 | `$academic-figures 只改第 3 页的残差连线，另存副本，检查其他页和所有标签保持不变。` |
| 实验结果图需要复现 | `$academic-figures 用 Python 根据所附 CSV 绘图，保留缺失值，附上脚本和数据对应关系。` |
| 图缩到单栏后看不清 | `$academic-figures 按 85 mm 印宽检查 PDF 的彩色和灰度效果，指出小字和容易误读的连线。只审不改。` |

支持中英文请求、[可编辑框架图](skills/academic-figures/references/framework.md)、[数据图](skills/academic-figures/references/charts.md)、排印检查和 [446 个离线 SVG 图标](skills/academic-figures/assets/index.html)。新绘可以先看方案，也可以要求直接出图。点云等包含大量矢量对象的图，转换为 PPTX 可能耗时较长。

## 复现示例

[本地复现步骤](docs/setup.md#rebuild-the-examples) · [Skill 入口](skills/academic-figures/SKILL.md) · [SparseDrive](examples/sparsedrive/) · [ET-BERT](examples/et-bert/) · [AutoCCL](examples/autoccl/) · [单步示意图](examples/mechanism/) · [掩码自编码器](examples/mae/) · [图块颜色统计](examples/patches/) · [合成数据混淆矩阵](examples/calibration/)

## 许可

原创代码、文档和示例采用 [MIT 许可](LICENSE)。第三方图标沿用各自许可，使用前请查阅[来源和署名说明](skills/academic-figures/ARTWORK.md)。
