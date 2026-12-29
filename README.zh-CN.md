# Academic Figures 可编辑学术插图

[English](README.md) · **简体中文** · [一键安装](#一键安装) · [SVG 素材库](#离线-svg-素材库) · [Segment Anything](#segment-anything) · [SparseDrive](#sparsedrive) · [ET-BERT](#et-bert) · [下载 v0.8.0](https://github.com/wind127/academic-figures/releases/tag/v0.8.0)

**把论文的方法部分画成能在 PowerPoint 或 draw.io 里逐项编辑的示意图。** 用这项 Codex 科研绘图技能给论文配图，还能从实测数据绘制实验图，按投稿栏宽检查标注是否清晰。

## Segment Anything

**点中眼斑，想选的是眼斑、前翅，还是整只蝴蝶？** 再点另一侧的翅膀，SAM 会根据两个前景点重新解码。

[![同一个点对应眼斑、前翅和整只蝴蝶三种候选掩码。补上另一侧的前景点后，示例掩码覆盖双翅。](examples/sam/concept-zh.png)](examples/sam/concept-zh.pdf)

**[可编辑 PPTX](examples/sam/concept-zh.pptx?raw=true)** · [draw.io](examples/sam/concept-zh.drawio?raw=true) · [矢量 PDF](examples/sam/concept-zh.pdf) · [SVG](examples/sam/concept-zh.svg) · [PNG](examples/sam/concept-zh.png) · [图解与源码](examples/sam/README.md#中文)

两图依据 [Kirillov 等人的《Segment Anything》](https://arxiv.org/abs/2304.02643) 绘制。蝴蝶及掩码均为原创示意，未使用模型实测输出。

<a id="一键安装"></a>

## 快速开始

**从 v0.7.1 升级？** v0.8.0 停用了旧版 446 件图标中的 253 件。先把完整的旧版文件夹备份到技能目录外，再对照[停用清单 `retired`](skills/academic-figures/assets/changes.json)核对绘图脚本引用的图标编号。保留旧版，以便复现依赖停用图标的旧图。

复制给 Codex。首次安装需联网，准备 **Python 3.10+**（含 venv）和 **Node.js 18+**（含 npm）。

```text
如需升级，请先把旧版备份到技能目录外，核对我指定的绘图脚本是否引用停用图标，再将 https://github.com/wind127/academic-figures/tree/v0.8.0/skills/academic-figures 安装到新目录，在其中依次运行 python scripts/setup_tools.py 和 python -X utf8 scripts/library.py validate，验证 PDF 导出和全部 1,198 件 SVG 素材。
```

按 [ZIP 安装说明](docs/setup.md#中文安装说明)手动安装时，在包含 `SKILL.md` 的新版 `academic-figures` 技能目录打开终端，依次运行两条命令。

```sh
python scripts/setup_tools.py
python -X utf8 scripts/library.py validate
```

导出测试通过后会显示 `Ready`，素材库校验结果应包含 `"items": 1198`。v0.8.0 还可将支持的 SVG [导出为可编辑的 draw.io 文件](docs/setup.md#用-drawio-编辑)。每件素材在画布上保留为一个可移动的图片对象。

在新对话中附上论文，试试这一句。

```text
请用 $academic-figures 根据所附论文直接绘制一张中文核心机制示意图和一张中文整体框架图。
```

## SAM 整体框架

**再点一次，哪些计算可以复用？** SAM 缓存图像编码器的输出。收到新提示后，解码器通过双向交叉注意力更新图像特征和提示向量，生成候选掩码，并预测每个掩码的交并比（IoU）来估计质量。

[![图像特征和点提示进入双向解码器。两个输出分支分别生成掩码并预测各自的 IoU。](examples/sam/framework-zh.png)](examples/sam/framework-zh.pdf)

**[可编辑 PPTX](examples/sam/framework-zh.pptx?raw=true)** · [draw.io](examples/sam/framework-zh.drawio?raw=true) · [矢量 PDF](examples/sam/framework-zh.pdf) · [SVG](examples/sam/framework-zh.svg) · [PNG](examples/sam/framework-zh.png) · [图解与源码](examples/sam/README.md#中文)

## SparseDrive

[![SparseDrive 右转算例。左侧并行生成周车预测和自车候选，中间检查同一时刻的碰撞，右侧对比分数并选出 B。](examples/sparsedrive/figure-zh.png)](examples/sparsedrive/figure-zh.pdf)

**[下载可编辑幻灯片](examples/sparsedrive/figure-zh.pptx?raw=true)** · [draw.io](examples/sparsedrive/figure-zh.drawio?raw=true) · [一键安装](#一键安装) · [矢量 PDF](examples/sparsedrive/figure-zh.pdf) · [SVG](examples/sparsedrive/figure-zh.svg) · [PNG](examples/sparsedrive/figure-zh.png) · [绘图源码](examples/sparsedrive/draw.js) · [逐步图解](examples/sparsedrive/README.md#中文)

**先试改一个分数。** 用 PowerPoint 打开幻灯片，选中分数标签就能改。图里 A 原本有 0.5 分，因预测到碰撞降为零，B 以 0.4 分胜出。

这张原创示意图由 v0.3.0 结合项目绘图规范绘制。分数取自 [Sun 等人的 SparseDrive 论文图 4](https://arxiv.org/html/2405.19620v2#S3.F4)，仅用于说明选轨过程。

## 离线 SVG 素材库

[<img src="skills/academic-figures/assets/icons/663.svg" width="88" alt="工业机械臂">](skills/academic-figures/assets/icons/663.svg)
[<img src="skills/academic-figures/assets/icons/799.svg" width="88" alt="光学显微镜">](skills/academic-figures/assets/icons/799.svg)
[<img src="skills/academic-figures/assets/icons/866.svg" width="88" alt="六轮月球车">](skills/academic-figures/assets/icons/866.svg)
[<img src="skills/academic-figures/assets/icons/1639.svg" width="88" alt="域名解析服务器">](skills/academic-figures/assets/icons/1639.svg)
[<img src="skills/academic-figures/assets/icons/1649.svg" width="88" alt="星形网络拓扑">](skills/academic-figures/assets/icons/1649.svg)

v0.8.0 收录 **1,198 件 SVG 素材**，包括 1,005 件原创插图和 193 件第三方图标，覆盖 12 个主题、74 个类别。在本地打开[离线选图页](skills/academic-figures/assets/index.html)，可以用中英文检索、按许可筛选，还能把候选图调到相同宽度，比较灰度效果。

在已安装的技能目录中运行以下命令，就能找到域名解析服务器（编号 `1639`），并查看它的[署名和许可](skills/academic-figures/ARTWORK.md)。

```sh
python -X utf8 scripts/library.py search "域名解析服务器" --limit 1
python -X utf8 scripts/library.py credits 1639
```

复现 v0.7.1 的旧图时，记得保留编号开头的零。例如 `001.svg` 在新版中仍可用，`026.svg` 则需要用旧版素材库复现或另选替代图标。详见[升级步骤](#快速开始)。

## 根据读者的问题选择图种

| 读者想知道什么 | Skill 怎样画 |
|---|---|
| 哪一步改变了结果？ | [机制示意图](skills/academic-figures/references/concept.md)用一个算例串起判断条件、关键变换和结果。 |
| 输入经过哪些模块？ | [框架图](skills/academic-figures/references/framework.md)沿对象追踪分支和汇合，画清每项产物的实际去向。 |
| 实测差异有多大？ | [实验结果图](skills/academic-figures/references/charts.md)只用代码读取真实记录或已核实的原表，逐点核查。禁止用 AI 生成实验图或补造数据。 |

[绘图流程](skills/academic-figures/references/studio.md)会引导 Codex 按图种查看样张，为每次成功渲染的草稿保留彩色和灰度校样。两张图可以沿用[同一套颜色、标记和示意算例](skills/academic-figures/references/paper-style.md)，分别安排版面。投稿前请对照论文核查选定的两张图。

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

可以用中文或英文请 Codex 先给方案，也可以要求直接出图。点云等包含大量矢量对象的图，转换为 PPTX 可能耗时较长。

## 复现示例

[本地复现步骤](docs/setup.md#rebuild-the-examples) · [Skill 入口](skills/academic-figures/SKILL.md) · [SparseDrive](examples/sparsedrive/) · [ET-BERT](examples/et-bert/) · [单步示意图](examples/mechanism/) · [掩码自编码器](examples/mae/) · [图块颜色统计](examples/patches/) · [合成数据混淆矩阵](examples/calibration/)

## 许可

原创代码、插图、文档和示例采用 [MIT 许可](LICENSE)。第三方图标沿用各自许可，使用前请查阅[来源和署名说明](skills/academic-figures/ARTWORK.md)。

---

![隐私策略：本地优先](https://img.shields.io/badge/隐私-本地优先-007f72?style=flat-square) ![适用于 Codex Skill](https://img.shields.io/badge/适用平台-Codex%20Skill-3265bc?style=flat-square) [![版本 v0.8.0](https://img.shields.io/badge/版本-v0.8.0-2b7a4b?style=flat-square)](https://github.com/wind127/academic-figures/releases/tag/v0.8.0) [![MIT 许可](https://img.shields.io/badge/许可-MIT-536579?style=flat-square)](LICENSE)
