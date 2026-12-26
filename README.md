# Academic Figures

**English** · [简体中文](README.zh-CN.md) · [Install](#install-in-codex) · [ET-BERT](#et-bert) · [AutoCCL](#autoccl) · [Download v0.3.0](https://github.com/wind127/academic-figures/releases/tag/v0.3.0)

![privacy](https://img.shields.io/badge/privacy-local--first-007f72?style=flat-square) ![target](https://img.shields.io/badge/target-Codex%20Skill-3265bc?style=flat-square) [![release](https://img.shields.io/badge/release-v0.3.0-2b7a4b?style=flat-square)](https://github.com/wind127/academic-figures/releases/tag/v0.3.0) [![license](https://img.shields.io/badge/license-MIT-536579?style=flat-square)](LICENSE)

**Turn a paper into a method diagram you can edit in PowerPoint.** This Codex skill helps researchers and graduate students show how a method works, revise one branch without redrawing the figure, and check whether labels still read at column width.

New diagrams use black labels and math by default. The skill sizes text for the final print width, keeps subscripts and superscripts editable, and flags unnecessary arrow bends. [Typography and routing](skills/academic-figures/references/profiles.md)

## Install in Codex

Copy this line into Codex.

```text
Install or update https://github.com/wind127/academic-figures/tree/v0.3.0/skills/academic-figures and run python scripts/setup_tools.py in the skill folder.
```

Requires **Python 3.10+** with venv and **Node.js 18+** with npm. Setup creates an isolated environment and tests PDF export. [Manual install, upgrades and troubleshooting](docs/setup.md)

Attach a paper in a new chat and try this.

```text
$academic-figures Draw the full method from this paper as an editable figure. Include a vector PDF.
```

## ET-BERT

**What does the model predict when it sees `[MASK]`?** Follow the bytes `F1` and `09` from the left panel to the prediction head. The classifier on the right inherits the trained encoder weights.

[![ET-BERT turns pairs of bytes into tokens, predicts a masked token and transfers the encoder to traffic classification.](examples/et-bert/figure.png)](examples/et-bert/figure.pdf)

**[Editable PPTX](https://raw.githubusercontent.com/wind127/academic-figures/v0.3.0/examples/et-bert/figure.pptx)** · [Vector PDF](examples/et-bert/figure.pdf) · [SVG](examples/et-bert/figure.svg) · [PNG](examples/et-bert/figure.png) · [Python source](examples/et-bert/build.py) · [Chinese figure](examples/et-bert/figure-zh.png)

The original reference example is a custom illustration based on [Lin et al., WWW 2022](https://arxiv.org/pdf/2202.06335#page=3). [Walk through the example](examples/et-bert/README.md#english).

## AutoCCL

**One paper, one request, no manual edits.** In a fresh session, Codex used this skill to draw the Chinese diagram below from the [AutoCCL paper](https://www.usenix.org/conference/nsdi25/presentation/xu-guanbin). The session had the paper text without the authors’ figures or captions. It rendered three drafts and selected the final one.

[![AutoCCL measures an AllGather operation on two GPUs, searches configurations and broadcasts the next setting to both GPUs. Labels are in Chinese.](examples/autoccl/figure.png)](examples/autoccl/figure.pdf)

**[Editable PPTX](https://raw.githubusercontent.com/wind127/academic-figures/v0.3.0/examples/autoccl/figure.pptx)** · [Vector PDF](examples/autoccl/figure.pdf) · [SVG](examples/autoccl/figure.svg) · [PNG](examples/autoccl/figure.png) · [Drawing source](examples/autoccl/draw.js) · [Exact prompt and English walkthrough](examples/autoccl/README.md#english)

Follow the highlighted thread count from **32 to 64**. The leader measures a communication task, chooses the next configuration to try, then sends it to the group. The paper uses this example to explain one search step. The best setting is still unknown.

## More ways to use the skill

| Need | Try this in Codex |
|---|---|
| A reviewer wants one change | `$academic-figures Reroute only the skip connection on slide 3. Save a copy and check that the other slides are unchanged.` |
| Your plot must be reproducible | `$academic-figures Plot the attached CSV with Python. Preserve missing values and include the script and data mapping.` |
| Labels vanish in print | `$academic-figures Review this PDF at 85 mm in color and grayscale. Flag unreadable labels and ambiguous arrows. Leave the file unchanged.` |

The skill supports English and Chinese, [editable diagrams](skills/academic-figures/references/framework.md), [data plots](skills/academic-figures/references/charts.md), print checks and [446 searchable offline SVG icons](skills/academic-figures/assets/index.html). For a new design, ask for a plan or tell Codex to draw directly. Very dense vector scenes can take longer to convert to PowerPoint.

## Reproduce the examples

[Build from source](docs/setup.md#rebuild-the-examples) · [Skill instructions](skills/academic-figures/SKILL.md) · [ET-BERT](examples/et-bert/) · [AutoCCL](examples/autoccl/) · [Masked autoencoder](examples/mae/) · [Patch colors](examples/patches/) · [Synthetic confusion matrices](examples/calibration/)

## License

Original code, documentation and examples use the [MIT license](LICENSE). Third-party icons retain their own licenses. See [artwork credits and terms](skills/academic-figures/ARTWORK.md).
