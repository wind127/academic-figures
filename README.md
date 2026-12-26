# Academic Figures

**English** · [简体中文](README.zh-CN.md) · [Install](#install-in-codex) · [SparseDrive](#sparsedrive) · [ET-BERT](#et-bert) · [Download v0.7.0](https://github.com/wind127/academic-figures/releases/tag/v0.7.0)

![privacy](https://img.shields.io/badge/privacy-local--first-007f72?style=flat-square) ![target](https://img.shields.io/badge/target-Codex%20Skill-3265bc?style=flat-square) [![release](https://img.shields.io/badge/release-v0.7.0-2b7a4b?style=flat-square)](https://github.com/wind127/academic-figures/releases/tag/v0.7.0) [![license](https://img.shields.io/badge/license-MIT-536579?style=flat-square)](LICENSE)

**Turn a paper into a figure you can edit in PowerPoint.** Give Codex a paper and a question. Show why a decision changes, trace an entire architecture, or plot measurements from a table. Researchers and graduate students can revise one branch for a reviewer and check the result at print width.

## SparseDrive

**Why does the car choose B when A starts with the highest score?** Follow the blue paths through the intersection. A would meet another car at the same time, so its score drops from 0.5 to zero. B keeps its 0.4 and wins.

[![SparseDrive compares three right turns for the blue car. A predicted collision with the orange car drops A’s score to zero, so B wins.](examples/sparsedrive/figure.png)](examples/sparsedrive/figure.pdf)

**[Editable PPTX](examples/sparsedrive/figure.pptx?raw=true)** · [Vector PDF](examples/sparsedrive/figure.pdf) · [SVG](examples/sparsedrive/figure.svg) · [PNG](examples/sparsedrive/figure.png) · [Drawing source](examples/sparsedrive/draw.js) · [English walkthrough](examples/sparsedrive/README.md#english)

The English figure uses the same vector drawing as the original Chinese version created with v0.3.0. The scores illustrate the worked example in [Sun et al., SparseDrive, Fig. 4](https://arxiv.org/html/2405.19620v2#S3.F4).

## Install in Codex

Paste this line into Codex or [download the standalone ZIP](https://github.com/wind127/academic-figures/releases/download/v0.7.0/academic-figures-v0.7.0.zip).

```text
Install or update https://github.com/wind127/academic-figures/tree/v0.7.0/skills/academic-figures and run python scripts/setup_tools.py in the skill folder.
```

Requires **Python 3.10+** with venv and **Node.js 18+** with npm. Setup creates an isolated environment and tests PDF export. [Manual install, upgrades and troubleshooting](docs/setup.md)

Attach a paper in a new chat and try this.

```text
$academic-figures Draw an editable mechanism diagram and a separate framework diagram from this paper.
```

## Choose the figure by the question

| Reader’s question | What the skill draws |
|---|---|
| Why did the decision change? | A [mechanism diagram](skills/academic-figures/references/concept.md) follows one example through the decisive operation. |
| Where does each input go? | A [framework diagram](skills/academic-figures/references/framework.md) connects each branch to the stage that uses its output. |
| How large is the measured difference? | [Plotting code](skills/academic-figures/references/charts.md) reads verified records and checks the exported marks. Never use generative images or invented measurements for experimental results. |

In v0.7.0 the [drawing workflow](skills/academic-figures/references/studio.md) starts with a reference for each diagram. It keeps a color and grayscale proof for each rendered draft. The diagrams can share [colors, markers and a worked example](skills/academic-figures/references/paper-style.md) while using different layouts. Check the selected pair against the paper before submission.

[Print and routing checks](skills/academic-figures/references/profiles.md) cover type sizes and arrow detours. New diagrams use black labels and math by default, with editable subscripts and superscripts.

## ET-BERT

**What does the model predict when it sees `[MASK]`?** Follow the bytes `F1` and `09` from the left panel to the prediction head. The classifier on the right inherits the trained encoder weights.

[![ET-BERT turns pairs of bytes into tokens, predicts a masked token and transfers the encoder to traffic classification.](examples/et-bert/figure.png)](examples/et-bert/figure.pdf)

**[Editable PPTX](examples/et-bert/figure.pptx?raw=true)** · [Vector PDF](examples/et-bert/figure.pdf) · [SVG](examples/et-bert/figure.svg) · [PNG](examples/et-bert/figure.png) · [Python source](examples/et-bert/build.py) · [Chinese version](README.zh-CN.md#et-bert)

The original reference example is a custom illustration based on [Lin et al., WWW 2022](https://arxiv.org/pdf/2202.06335#page=3). [Walk through the example](examples/et-bert/README.md#english).

## More ways to use the skill

| Need | Try this in Codex |
|---|---|
| A reviewer wants one change | `$academic-figures Reroute only the skip connection on slide 3. Save a copy and check that the other slides are unchanged.` |
| Your plot must be reproducible | `$academic-figures Plot the attached CSV with Python. Preserve missing values and include the script and data mapping.` |
| Labels vanish in print | `$academic-figures Review this PDF at 85 mm in color and grayscale. Flag unreadable labels and ambiguous arrows. Leave the file unchanged.` |

The skill supports English and Chinese, [editable diagrams](skills/academic-figures/references/framework.md), [data plots](skills/academic-figures/references/charts.md), print checks and [446 searchable offline SVG icons](skills/academic-figures/assets/index.html). For a new design, ask for a plan or tell Codex to draw directly. Very dense vector scenes can take longer to convert to PowerPoint.

## Reproduce the examples

[Build from source](docs/setup.md#rebuild-the-examples) · [Skill instructions](skills/academic-figures/SKILL.md) · [SparseDrive](examples/sparsedrive/) · [ET-BERT](examples/et-bert/) · [Single-step example](examples/mechanism/) · [Masked autoencoder](examples/mae/) · [Patch colors](examples/patches/) · [Synthetic confusion matrices](examples/calibration/)

## License

Original code, documentation and examples use the [MIT license](LICENSE). Third-party icons retain their own licenses. See [artwork credits and terms](skills/academic-figures/ARTWORK.md).
