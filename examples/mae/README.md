# Where do the missing patches go?

[English home](../../README.md) · [简体中文主页](../../README.zh-CN.md)

[![An original schematic of the MAE pretraining path with four visible patches and a loss map for twelve masked patches.](figure.png)](figure.pdf)

[PowerPoint](https://raw.githubusercontent.com/wind127/academic-figures/main/examples/mae/figure.pptx) · [draw.io](figure.drawio?raw=true) · [Vector PDF](figure.pdf) · [SVG](figure.svg) · [Python](build.py) · [Shared drawing code](../artwork.py) · [Rebuild](../../docs/setup.md#rebuild-the-examples)

**Suggested caption.** Masked autoencoder pretraining on an illustrative 4 × 4 grid. The encoder receives only the four visible patch tokens. Projected features and copies of a learned mask token return to their spatial positions before decoding. The decoder predicts pixels for all patches. Only masked positions contribute to the reconstruction loss.

**建议图注**　掩码自编码器的预训练过程。以 4 × 4 网格为例，编码器只处理四个可见图块对应的标记。编码结果经投影后与共享的可学习遮蔽标记一起恢复至原始位置。解码器预测全部图块的像素值，仅在被遮蔽的位置计算重建损失。

## How to read the figure

- **A** numbers positions from 1 to 16 in row-major order. The whole image locates the four selected patches. Teal outlines mean visible.
- **B** follows the sampled order 10, 5, 16, 3. The numbers on the feature tokens are position IDs. They carry no measured activation values.
- **C** restores the positions and fills each gap with the same learned mask token M. Position embeddings, the class token and projection layers are omitted for clarity. The diagram counts patch tokens only.
- **D** shows where the pixel mean squared error is evaluated. The dashes mark visible positions excluded from that average. The drawing contains no model predictions.

## 读图提示

按从左到右、从上到下的顺序将图块编号为 1 至 16。输入图用于定位。四个可见图块按 10、5、16、3 的顺序进入编码器。图中的数字保留原位置身份。恢复顺序时，空位使用同一个可学习的遮蔽标记 M。为突出图块的去向，省略了类别标记、位置嵌入及投影层。右侧斜纹标出参与像素均方误差计算的位置，横线标出被排除的位置。

## Sources and scope

Kaiming He, Xinlei Chen, Saining Xie, Yanghao Li, Piotr Dollár and Ross Girshick. [*Masked Autoencoders Are Scalable Vision Learners*](https://arxiv.org/abs/2111.06377), CVPR 2022. See [Section 3](https://arxiv.org/pdf/2111.06377#page=3) and the authors’ [implementation](https://github.com/facebookresearch/mae/blob/main/models_mae.py), especially `random_masking`, `forward_encoder`, `forward_decoder` and `forward_loss`.

This independent illustration uses an original procedural landscape and a small teaching grid. No paper artwork, model code, trained weights or benchmark outputs are bundled. The original example files here use the [repository license](../../LICENSE). The [authors’ repository](https://github.com/facebookresearch/mae) has its own terms.
