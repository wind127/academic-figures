# Segment Anything (SAM)

[English](#english) · [简体中文](#中文) · [Project home](../../README.md)

## English

**How much does one click specify?** The orange point falls inside an eyespot on the right of the drawing. Three different regions contain it. Follow the same point through [the mechanism diagram](concept.pdf), then trace the first pass through [the model architecture](framework.pdf).

| Figure | Edit | Inspect |
|---|---|---|
| One click and a second prompt | [PowerPoint](concept.pptx?raw=true) · [draw.io](concept.drawio?raw=true) | [PDF](concept.pdf) · [SVG](concept.svg) · [PNG](concept.png) |
| Image, prompts and mask decoder | [PowerPoint](framework.pptx?raw=true) · [draw.io](framework.drawio?raw=true) | [PDF](framework.pdf) · [SVG](framework.svg) · [PNG](framework.png) |

The butterfly, click locations and all silhouettes are original teaching illustrations. No model was run. The eye, wing and whole insect illustrate the ambiguity in [Kirillov et al., ICCV 2023, Figs. 3–4](https://openaccess.thecvf.com/content/ICCV2023/papers/Kirillov_Segment_Anything_ICCV_2023_paper.pdf#page=4). The three outputs have no fixed semantic order. A second positive click on the opposite wing makes the intended extent clearer. We keep both points and request a new single-mask decode using the cached image embedding. The extra output token supports this mode. See [the supplement, §B, pp. 1–2](https://openaccess.thecvf.com/content/ICCV2023/supplemental/Kirillov_Segment_Anything_ICCV_2023_supplemental.pdf#page=1) and the [official output selection](https://github.com/facebookresearch/segment-anything/blob/main/segment_anything/modeling/mask_decoder.py#L94-L111).

**Read the architecture from the first click.** The image encoder runs once. The decoder adds a learned no-mask embedding when there is no prior mask. The coral diamond represents the point, the green squares represent four mask tokens and the gold circle represents the IoU token. Padding, normalization and residual connections are omitted. The lower band expands the blue decoder, with one query highlighted in each attention sketch. Arrows point toward the representation being updated.

For the three returned candidates, the mask heads project the updated tokens onto 32 channels. Each vector is dotted with the upscaled features at every pixel. A separate head predicts a quality score for each mask. The symbols *q*₁–*q*₃ stand for predicted IoU. The tiles and lines encode structure only. See [supplementary Fig. 9](https://openaccess.thecvf.com/content/ICCV2023/supplemental/Kirillov_Segment_Anything_ICCV_2023_supplemental.pdf#page=1) and [the two-way Transformer](https://github.com/facebookresearch/segment-anything/blob/main/segment_anything/modeling/transformer.py#L79-L106).

**Rebuild.** From the repository root, use the Python environment from [setup](../../docs/setup.md). Each command needs a new output directory. Each produces two editable figures, their source and review files at 182 mm width. No checkpoints or image downloads are needed.

```sh
python examples/sam/build.py out-sam-en
python examples/sam/build.py out-sam-zh --language zh
```

[Shared vector artwork](butterfly.js) · [Mechanism layout](concept.js) · [Architecture layout](framework.js) · [Shared style](input/paper-style.json) · [Build script](build.py)

## 中文

**点中翅膀上的眼斑，想选中多大一块？** 在[机制图](concept-zh.pdf)中跟着同一个前景点，比较眼斑、前翅和整蝶三个范围。再到[框架图](framework-zh.pdf)中，沿着第一次点击追踪图像和提示的处理过程。

| 图示 | 编辑 | 查看 |
|---|---|---|
| 单点歧义与补点 | [PowerPoint](concept-zh.pptx?raw=true) · [draw.io](concept-zh.drawio?raw=true) | [PDF](concept-zh.pdf) · [SVG](concept-zh.svg) · [PNG](concept-zh.png) |
| 图像、提示和掩码解码器 | [PowerPoint](framework-zh.pptx?raw=true) · [draw.io](framework-zh.drawio?raw=true) | [PDF](framework-zh.pdf) · [SVG](framework-zh.svg) · [PNG](framework-zh.png) |

蝴蝶、点击位置和候选轮廓均为原创示意，未运行模型。三种轮廓说明 [Kirillov 等人论文图 3、图 4](https://openaccess.thecvf.com/content/ICCV2023/papers/Kirillov_Segment_Anything_ICCV_2023_paper.pdf#page=4) 中的歧义，候选的语义和次序并不固定。在另一侧翅膀补一个前景点后，保留两个点、复用缓存的图像特征，重新解码。示例切换到单掩码模式，使用专门的输出向量。详见[补充材料 B 节第 1–2 页](https://openaccess.thecvf.com/content/ICCV2023/supplemental/Kirillov_Segment_Anything_ICCV_2023_supplemental.pdf#page=1)和[官方输出选择代码](https://github.com/facebookresearch/segment-anything/blob/main/segment_anything/modeling/mask_decoder.py#L94-L111)。

**框架图展开第一次点击。** 图像只编码一次。没有输入先前的掩码时，解码器会加上学习得到的无掩码嵌入。珊瑚色菱形表示点提示，绿色方块是四个掩码向量，金色圆点是 IoU 向量。图中省略了填充向量、归一化和残差连接。下方浅蓝区域展开主图中的双向解码过程，每个注意力示意都突出一个查询位置，箭头指向被更新的一方。

多掩码模式下，三个候选各有一个 32 维向量，与上采样后的特征逐像素做点积。独立的质量分支预测每个候选的交并比，以 *q*₁–*q*₃ 表示。色格和连线只表示结构。参见[补充材料图 9](https://openaccess.thecvf.com/content/ICCV2023/supplemental/Kirillov_Segment_Anything_ICCV_2023_supplemental.pdf#page=1)和[双向 Transformer 实现](https://github.com/facebookresearch/segment-anything/blob/main/segment_anything/modeling/transformer.py#L79-L106)。

**复绘方法**　按[安装说明](../../docs/setup.md#中文安装说明)配置 Python 环境，在仓库根目录运行上方命令。第二条命令生成中文版。每次指定新目录，导出印宽 182 mm 的两张插图、源码和检查文件，无需下载模型权重或图片。

[蝴蝶矢量图元](butterfly.js) · [机制图布局](concept.js) · [框架图布局](framework.js) · [共用样式](input/paper-style.json) · [复绘脚本](build.py)
