# ET-BERT · Encrypted traffic classification / 加密流量分类

[English](#english) · [中文](#中文) · [Drawing source / 绘图源码](build.py) · [Rebuild / 重新绘制](../../docs/setup.md#rebuild-the-examples)

## English

[![ET-BERT groups packets by direction, pre-trains one encoder on two tasks and fine-tunes it for traffic classification.](figure.png)](figure.pdf)

**ET-BERT from packet bytes to traffic classes.** This independently drawn teaching diagram follows [Lin et al. (WWW 2022), §§3.2–3.4](https://arxiv.org/pdf/2202.06335#page=3). The bytes are synthetic. Follow the arrows down the left column, up the center and down the right.

1. **Input.** Within a session, consecutive packets traveling in one direction form a BURST. Moving a two-byte window one byte at a time turns `6A F1 09 B2 7C` into `6AF1 F109 09B2 B27C`. For a positive pair, A and B are the two halves of one BURST. For a negative pair, B comes from another BURST.
2. **Pre-training.** At each position, the Transformer receives the sum of the token, position and segment embeddings. The Masked BURST Model (MBM) predicts the original token at a selected position. Here, `[MASK]` replaces `F109`, so `F109` is the target. Same-origin BURST Prediction (SBP) asks whether A and B came from the same BURST. Both tasks train the same encoder.
3. **Fine-tuning.** The pretrained weights initialize the encoder. Packet-level classification uses one packet. Flow-level classification joins five consecutive packets from a single flow into one input. The classifier uses the final `[CLS]` representation, and training updates both the encoder and the classifier.

The adjacent packet bars indicate direction and order. The vectors, edges and class icons are illustrative. They show neither measured values nor a model prediction. In the paper, MBM selects tokens with probability 15%. Of these, 80% receive `[MASK]`, 10% a random token and 10% keep their original value. The figure traces one possible masked position.

[Editable PPTX](figure.pptx) · [draw.io](figure.drawio?raw=true) · [SVG](figure.svg) · [PDF](figure.pdf) · [PNG](figure.png)

## 中文

[![ET-BERT 按传输方向划分数据包，通过两项任务预训练同一编码器，再用标注数据微调模型以识别流量类别。](figure-zh.png)](figure-zh.pdf)

**ET-BERT 从数据包字节到流量分类的处理流程。** 本图依据 [Lin 等人的论文第 3.2 至 3.4 节](https://arxiv.org/pdf/2202.06335#page=3)独立绘制，采用虚构字节演示处理过程。沿箭头依次从左栏向下、中栏向上、右栏向下阅读。

1. **输入构造。** 同一会话中连续同向传输的数据包构成一个 BURST。用长度为两个字节、步长为一个字节的滑动窗口，从 `6A F1 09 B2 7C` 得到 `6AF1 F109 09B2 B27C`。构造正样本时，将一个 BURST 等分为子段 A 和 B。构造负样本时，从另一个 BURST 中选取子段 B。
2. **预训练。** 将每个位置的词元嵌入、位置嵌入和段嵌入相加，作为 Transformer 的输入。掩码预测任务（MBM）要求模型预测所选位置的原始词元。图中用 `[MASK]` 替换 `F109`，因此预测目标为 `F109`。同源判别任务（SBP）判断 A、B 两段是否来自同一 BURST。两项任务共享编码器。
3. **微调。** 以预训练权重初始化编码器。包级分类使用单个数据包。流级分类将同一条流中连续的 5 个数据包拼接为一个输入。分类器接收最后一层的 `[CLS]` 表示，训练时根据类别标签同时更新编码器和分类器的参数。

图中正负柱分别示意客户端发包和收包，颜色向量、网络连线和类别图标仅用于解释结构，不代表实测值或预测结果。论文中每个普通词元以 15% 的概率被选中。选中后，以 80% 的概率换成 `[MASK]`，10% 的概率换成随机词元，10% 的概率保持原样。图中只演示一次掩码替换。

[可编辑 PPTX](figure-zh.pptx) · [draw.io](figure-zh.drawio?raw=true) · [SVG](figure-zh.svg) · [PDF](figure-zh.pdf) · [PNG](figure-zh.png)

## Method references / 方法依据

Lin et al., [*ET-BERT*](https://doi.org/10.1145/3485447.3512217), WWW 2022. [Official implementation / 作者公开实现](https://github.com/linwhitehat/ET-BERT).

| Step / 环节 | Paper / 论文 | Implementation / 实现 |
| --- | --- | --- |
| Byte pairs / 字节二元组 | [§3.2.2](https://arxiv.org/pdf/2202.06335#page=3) | [`bigram_generation`](https://github.com/linwhitehat/ET-BERT/blob/main/vocab_process/main.py#L144-L159) |
| Embedding sum / 嵌入求和 | [§3.2.3](https://arxiv.org/pdf/2202.06335#page=4) | [`WordPosSegEmbedding`](https://github.com/linwhitehat/ET-BERT/blob/main/uer/layers/embeddings.py#L53-L80) |
| Encoder / 编码器 | [§3.1](https://arxiv.org/pdf/2202.06335#page=3) | [12 layers, 12 heads, width 768 / 基础配置](https://github.com/linwhitehat/ET-BERT/blob/main/models/bert/base_config.json) |
| MBM and SBP / 两项预训练任务 | [§3.3](https://arxiv.org/pdf/2202.06335#page=4) | [Pre-training configuration / 预训练配置](https://github.com/linwhitehat/ET-BERT#pre-training) |
| Classification / 分类 | [§3.4](https://arxiv.org/pdf/2202.06335#page=5) | [`Classifier.forward`](https://github.com/linwhitehat/ET-BERT/blob/main/fine-tuning/run_classifier.py#L33-L55) |