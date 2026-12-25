# Academic Figures 可编辑学术插图

[English](README.md) · **简体中文**　 ·　 [一键安装](#一键安装) · [复现示例](#复现示例) · [下载首图 PPTX](https://raw.githubusercontent.com/wind127/academic-figures/main/examples/mae/figure.pptx)

为写学位论文、投稿和返修的研究生与科研人员设计的 **Codex Skill**。从方法描述、公式和 CSV 数据出发，画出可编辑的论文插图。审稿人要求局部修改时，保留已认可的部分。投稿前按真实栏宽检查字号、连线和灰度辨识度。

> 掩码自编码器中，哪些图块进入编码器，哪些图块参与损失计算？

[![MAE 预训练示意图。四个可见图块进入编码器，解码器恢复全部位置，只在十二个被遮蔽的位置计算损失。](examples/mae/figure.png)](examples/mae/figure.pdf)

**[下载可编辑 PPTX](https://raw.githubusercontent.com/wind127/academic-figures/main/examples/mae/figure.pptx)** · [SVG](examples/mae/figure.svg) · [矢量 PDF](examples/mae/figure.pdf) · [Python 绘图源码](examples/mae/build.py) · [图解与依据](examples/mae/README.md)

为[何恺明等人的 MAE 论文](https://arxiv.org/abs/2111.06377)（CVPR 2022）独立绘制。沿编号追踪四个可见图块，便能看出遮蔽标记在**编码完成后**才加入。右侧斜纹对应[作者实现](https://github.com/facebookresearch/mae/blob/main/models_mae.py)中参与损失计算的位置。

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

## 沿着一个数字找回源数据

**哪种误判变少了？** 看下面两个橙色方框。两组演示数据分别有 200 个狐狸样本，被误判为狗的数量从 56 降到 16。与此同时，猫的识别正确率下降了 2 个百分点。两图使用相同的类别顺序和色标。

[![用合成数据绘制的两张混淆矩阵，橙框对应的误判率从 28% 降至 8%。](examples/calibration/figure.png)](examples/calibration/figure.pdf)

[源数据 CSV](examples/calibration/data.csv) · [绘图代码](examples/calibration/draw.js) · [数值与记录对应表](examples/calibration/mapping.json) · [SVG](examples/calibration/figure.svg) · [PDF](examples/calibration/figure.pdf)

实验结果图只用代码从可核验记录生成，保留缺测项。真实界面截图用于说明功能呈现，性能结论仍需实验记录支持。

## 换一组图块，数值随之更新

> 将一张图切成九块，遮住第 2、6、7 块。按原顺序展示剩余图块的 RGB 均值。

[![左侧为山水示意图，中间遮蔽三个图块，右侧展示其余六个图块和 RGB 均值。](examples/patches/figure.png)](examples/patches/figure.pdf)

[可编辑 PPTX](https://raw.githubusercontent.com/wind127/academic-figures/main/examples/patches/figure.pptx) · [SVG](examples/patches/figure.svg) · [矢量 PDF](examples/patches/figure.pdf) · [Python 绘图源码](examples/patches/build.py)

在源码中把一个遮蔽位置换成另一个位置，重新运行。图块编号、均值和条形长度会一起更新。PPTX 保留原生形状、文字和分组。

## 交付内容

- **方法示意图**。用图形呈现计算、分支和参数共享。可选[原生 PPTX](skills/academic-figures/references/native.md) 或 SVG。已有 PPTX 转 PDF 需兼容的演示软件。
- **可复现数据图**。保留数据记录键和文件摘要。提供[折线、散点、区间与热图工具](skills/academic-figures/references/charts.md)。
- **排印检查**。核对等效字号、线宽和位图分辨率，生成灰度及两种色觉模拟预览，供投稿前逐项复看。
- **446 个离线 SVG**。支持中英文检索。安装后在本地打开 [assets/index.html](skills/academic-figures/assets/index.html)，同宽比较候选图标并查看署名。

支持中英文请求。新绘默认先给方案，明确要求**直接出图**即可连续完成设计、渲染和修改。只审图时保留原件。

## 复现示例

三个示例均附源码。两幅示意图共用原创山水图形，混淆矩阵使用合成数据。[查看复现步骤](docs/setup.md#中文安装说明)或[阅读 Skill 入口](skills/academic-figures/SKILL.md)。

## 许可

原创代码、文档和示例采用 [MIT 许可](LICENSE)。第三方图标沿用各自许可，使用前请查阅[来源和署名说明](skills/academic-figures/ARTWORK.md)。
