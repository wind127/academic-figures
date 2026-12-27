# SparseDrive · Collision-aware trajectory selection / 考虑碰撞风险的轨迹选择

[English](#english) · [中文](#中文) · [Drawing source / 绘图源码](draw.js) · [Build both versions / 生成双语版](build.py)

## English

[![A collision check changes the highest-scoring right turn from A to B.](figure.png)](figure.pdf)

1. **Generate alternatives.** The orange car has six predicted paths. The blue car has six plans per driving command. The center panel shows three right turns for clarity.
2. **Check timing.** The planner checks the two most likely predictions for each other vehicle. Paths can cross at different times. In this example, candidate A and the orange car are predicted to collide at the same time.
3. **Rescore.** A falls from 0.5 to 0. B and C keep 0.4 and 0.1, so B wins. The right panel shows B in the same intersection.

The road, vehicles, paths and score bars are original vector drawings created with Academic Figures v0.3.0 and project guidance. The scores come from the paper’s illustrative example. They are not road-test measurements. [Rebuild from source](../../docs/setup.md#rebuild-the-examples) or open the PowerPoint file to edit the shapes and labels.

[Editable PPTX](figure.pptx?raw=true) · [draw.io](figure.drawio?raw=true) · [SVG](figure.svg) · [PDF](figure.pdf) · [PNG](figure.png)

## 中文

[![碰撞检查后，得分最高的右转轨迹从 A 变为 B。](figure-zh.png)](figure-zh.pdf)

1. **生成候选。** 周车有六条预测轨迹，自车每个驾驶指令有六条规划轨迹。中间的路口只展开三条右转候选，便于对照。
2. **核对时刻。** 每辆周车取置信度最高的两条预测轨迹。两条轨迹在路面相交，车辆也可能前后通过。本例中，若自车沿 A 行驶，两车预计会在同一时刻到达标出的碰撞点。
3. **重新评分。** A 从 0.5 降为 0，B 和 C 仍为 0.4 和 0.1。右下角在同一路口展示获选的 B。

道路、车辆、轨迹和分数条均由 Academic Figures v0.3.0 结合项目规范独立绘制。分数取自论文示意算例，仅用于解释计算过程。可[按步骤复现](../../docs/setup.md#rebuild-the-examples)，也可在 PowerPoint 中修改原生图形和文字。

[可编辑 PPTX](figure-zh.pptx?raw=true) · [draw.io](figure-zh.drawio?raw=true) · [SVG](figure-zh.svg) · [PDF](figure-zh.pdf) · [PNG](figure-zh.png)

## Source · 论文出处

Wenchao Sun, Xuewu Lin, Yining Shi, Chuang Zhang, Haoran Wu and Sifa Zheng. [SparseDrive: End-to-End Autonomous Driving via Sparse Scene Representation](https://doi.org/10.1109/ICRA55743.2025.11128800). ICRA 2025. [Section 3.3 and Figure 4](https://arxiv.org/pdf/2405.19620v2#page=6) · [Appendix B.2](https://arxiv.org/pdf/2405.19620v2#page=13).

The [MIT license](../../LICENSE) covers this repository’s original artwork and drawing code. The paper remains with its respective rights holders.
