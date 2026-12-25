# AutoCCL · Online tuning for collective communication

[English](#english) · [中文](#中文) · [PPTX](figure.pptx) · [PDF](figure.pdf) · [SVG](figure.svg) · [PNG](figure.png) · [draw.js](draw.js)

[![A two-GPU AllGather operation, the leader’s divide-and-conquer search and a broadcast of the next configuration. Chinese labels.](figure.png)](figure.pdf)

## English

This is the unedited Chinese output of a single Codex request using Academic Figures v0.2.0. The source is [Xu et al., AutoCCL, NSDI 2025](https://www.usenix.org/conference/nsdi25/presentation/xu-guanbin), particularly [Table 2, Algorithms 1–2 and the walkthrough in Section 5.3](https://www.usenix.org/system/files/nsdi25-xu-guanbin.pdf#page=10).

**Follow one 40 MB AllGather operation.**

1. **Measurement.** The two GPUs look up the task in their local configuration tables. The leader records the time for the current configuration.
2. **Search.** Algorithm, protocol and transport define a search subspace. Within it, the optimizer changes one resource parameter at a time. In the paper’s example, raising the thread count from 16 to 32 reduces the time from 16 ms to 14 ms. The next trial uses 64 threads.
3. **Reuse.** Read the bottom row from right to left. The coordinator broadcasts the next configuration. Each GPU updates its table so that the next occurrence of this task can use the new setting.

The numbers illustrate the paper’s worked example. The timeline and thread symbols are schematic. The figure makes no claim that 64 threads is optimal.

### How the figure was made

A fresh session had the installed skill, the paper text with figures, captions and layout cues removed, and the single Chinese request below. It could use the skill’s built-in ET-BERT reference and drawing tools. It rendered three versions and selected the third. No one edited the drawing afterward. The request means “Draw a high-quality Chinese overview diagram of the entire method in this paper.”

[Rebuild the selected figure](../../docs/setup.md#rebuild-the-examples) from `draw.js`. This reproduces the drawing instructions at 182 mm, with editable PowerPoint shapes and text, SVG, vector PDF and PNG. Repeating the natural-language request can produce a different layout. Fonts and renderer versions can affect the result.

## 中文

这张图由 Academic Figures v0.2.0 在无历史对话的新会话中生成。依据 [Xu 等人的 AutoCCL 论文（NSDI 2025）](https://www.usenix.org/conference/nsdi25/presentation/xu-guanbin)，重点对应[表 2、算法 1 和 2，以及第 5.3 节的算例](https://www.usenix.org/system/files/nsdi25-xu-guanbin.pdf#page=10)。

**原始提示词**

```text
请根据这篇论文直接绘制一张高质量的中文整体方法框架图。
```

会话可以读取去掉原图、图注和版面提示的论文文本，并使用 Skill 自带的 ET-BERT 风格样张及绘图工具。它完成三次渲染，选定第三版。发布稿没有经过人工修图。

**跟着一次 40 MB 的 AllGather 操作读图。**

1. **测量。** 两块 GPU 各自查找本地配置表。主节点记录当前配置下的通信耗时。
2. **搜索。** 算法、协议和传输方式决定搜索子空间。在每个子空间内，优化器逐维调整资源参数。论文算例中，线程数从 16 调到 32 后，耗时从 16 ms 降到 14 ms，下一次尝试 64 个线程。
3. **复用。** 底栏从右向左读。协调器广播新配置，两块 GPU 同步更新各自的配置表，下次执行同一任务时使用更新后的配置。

图中时序与线程符号为示意。耗时来自论文的流程算例，64 是待测的线程数。按[复现步骤](../../docs/setup.md#rebuild-the-examples)运行 `draw.js` 可按 182 mm 印宽重建这张图。重新提交自然语言请求时，布局可能不同。不同电脑上的字体和渲染器也会影响排印效果。
