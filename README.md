# Academic Figures

**English** · [简体中文](README.zh-CN.md) · [Install](#install-in-codex) · [SVG library](#offline-svg-library) · [Segment Anything](#segment-anything) · [SparseDrive](#sparsedrive) · [ET-BERT](#et-bert) · [Download v0.8.0](https://github.com/wind127/academic-figures/releases/tag/v0.8.0)

**Turn a paper’s methods section into a diagram you can edit in PowerPoint or draw.io.** This Codex skill helps researchers create scientific illustrations, plot measured data and check that labels stay legible at print width.

## Segment Anything

**Click an eyespot. Did you mean the spot, the wing or the whole butterfly?** A second click on the opposite wing asks SAM to decode both points together.

[![One foreground click admits three candidate masks covering the eyespot, forewing or whole butterfly. A second click on the opposite wing prompts a new mask.](examples/sam/concept.png)](examples/sam/concept.pdf)

**[Editable PPTX](examples/sam/concept.pptx?raw=true)** · [draw.io](examples/sam/concept.drawio?raw=true) · [Vector PDF](examples/sam/concept.pdf) · [SVG](examples/sam/concept.svg) · [PNG](examples/sam/concept.png) · [Walkthrough and source](examples/sam/README.md#english)

Both diagrams explain [Kirillov et al., *Segment Anything*](https://arxiv.org/abs/2304.02643). The butterfly and masks are original illustrations. No model outputs are shown.

<a id="install-in-codex"></a>

## Quick start

**Upgrading from v0.7.1?** Version 0.8.0 retires 253 of the previous 446 icons. Back up the entire old skill folder outside your skills directory first. Compare the IDs in your drawing scripts with [the `retired` list](skills/academic-figures/assets/changes.json) before switching versions. Keep the old copy for figures that use retired icons.

Copy this prompt into Codex. The first setup needs a network connection, **Python 3.10+** with venv and **Node.js 18+** with npm.

```text
Install https://github.com/wind127/academic-figures/tree/v0.8.0/skills/academic-figures in a fresh folder after backing up any older version outside the skills directory and checking my selected scripts for retired icons, then run python scripts/setup_tools.py followed by python -X utf8 scripts/library.py validate there to verify PDF export and all 1,198 SVGs.
```

For a [manual ZIP installation](docs/setup.md#manual-installation), open a terminal in the new `academic-figures` skill folder containing `SKILL.md` and run both checks.

```sh
python scripts/setup_tools.py
python -X utf8 scripts/library.py validate
```

Look for `Ready` after the export test and `"items": 1198` in the library check. Version 0.8.0 also [exports editable draw.io files](docs/setup.md#edit-in-drawio) from supported SVGs. Each library icon stays together as one image object.

Attach a paper in a new chat and try this.

```text
$academic-figures Draw an editable mechanism diagram and a separate framework diagram from this paper.
```

## SAM architecture

**What can SAM reuse on the next click?** SAM caches the image encoder’s output. For each new prompt, the decoder updates image features and tokens through two-way cross-attention. It generates candidate masks and estimates their quality by predicting the intersection over union (IoU) for each mask.

[![Image features and point prompts feed the two-way decoder. Separate output heads generate masks and predict their IoU scores.](examples/sam/framework.png)](examples/sam/framework.pdf)

**[Editable PPTX](examples/sam/framework.pptx?raw=true)** · [draw.io](examples/sam/framework.drawio?raw=true) · [Vector PDF](examples/sam/framework.pdf) · [SVG](examples/sam/framework.svg) · [PNG](examples/sam/framework.png) · [Walkthrough and source](examples/sam/README.md#english)

## SparseDrive

[![SparseDrive compares three right turns for the blue car. A predicted collision with the orange car drops A’s score to zero, so B wins.](examples/sparsedrive/figure.png)](examples/sparsedrive/figure.pdf)

**[Open the editable slide](examples/sparsedrive/figure.pptx?raw=true)** · [draw.io](examples/sparsedrive/figure.drawio?raw=true) · [Install in Codex](#install-in-codex) · [Vector PDF](examples/sparsedrive/figure.pdf) · [SVG](examples/sparsedrive/figure.svg) · [PNG](examples/sparsedrive/figure.png) · [Drawing source](examples/sparsedrive/draw.js) · [Walkthrough](examples/sparsedrive/README.md#english)

**Try one edit.** Open the slide in PowerPoint and change a score label. In the illustration, a predicted collision drops A from 0.5 to zero, so B wins with 0.4.

The English figure uses the same vector drawing as the original Chinese version created with v0.3.0. The scores illustrate the worked example in [Sun et al., SparseDrive, Fig. 4](https://arxiv.org/html/2405.19620v2#S3.F4).

## Offline SVG library

[<img src="skills/academic-figures/assets/icons/663.svg" width="88" alt="Industrial robot arm">](skills/academic-figures/assets/icons/663.svg)
[<img src="skills/academic-figures/assets/icons/799.svg" width="88" alt="Optical microscope">](skills/academic-figures/assets/icons/799.svg)
[<img src="skills/academic-figures/assets/icons/866.svg" width="88" alt="Lunar rover">](skills/academic-figures/assets/icons/866.svg)
[<img src="skills/academic-figures/assets/icons/1639.svg" width="88" alt="DNS server">](skills/academic-figures/assets/icons/1639.svg)
[<img src="skills/academic-figures/assets/icons/1649.svg" width="88" alt="Star network">](skills/academic-figures/assets/icons/1649.svg)

v0.8.0 includes **1,198 SVGs** across 12 topics and 74 categories. The collection combines 1,005 original illustrations with 193 third-party icons. Open [`assets/index.html`](skills/academic-figures/assets/index.html) locally to search in English or Chinese, filter by license and compare candidates at the same width in grayscale.

To find the DNS server (`1639`) and print its [credits and license](skills/academic-figures/ARTWORK.md), run these commands in the installed skill folder.

```sh
python -X utf8 scripts/library.py search "DNS server" --limit 1
python -X utf8 scripts/library.py credits 1639
```

When rebuilding a v0.7.1 figure, preserve the leading zeros in each ID. For example, `001.svg` is still available, while `026.svg` requires the old library or a replacement. See the [upgrade steps](#quick-start).

## Choose the figure by the question

| Reader’s question | What the skill draws |
|---|---|
| Why did the decision change? | A [mechanism diagram](skills/academic-figures/references/concept.md) follows one example through the decisive operation. |
| Where does each input go? | A [framework diagram](skills/academic-figures/references/framework.md) connects each branch to the stage that uses its output. |
| How large is the measured difference? | [Plotting code](skills/academic-figures/references/charts.md) reads verified records and checks the exported marks. Never use generative images or invented measurements for experimental results. |

The [drawing workflow](skills/academic-figures/references/studio.md) starts with a reference for each diagram. It keeps a color and grayscale proof for each rendered draft. The diagrams can share [colors, markers and a worked example](skills/academic-figures/references/paper-style.md) while using different layouts. Check the selected pair against the paper before submission.

[Print and routing checks](skills/academic-figures/references/profiles.md) cover type sizes and arrow detours. New diagrams use black labels and math by default, with editable subscripts and superscripts. For mechanism and framework diagrams, the workflow flags potentially decorative horizontal and vertical lines for review so you can keep meaningful lines such as axes and grids.

## ET-BERT

**What does the model predict when it sees `[MASK]`?** Follow the bytes `F1` and `09` from the left panel to the prediction head. The classifier on the right inherits the trained encoder weights.

[![ET-BERT turns pairs of bytes into tokens, predicts a masked token and transfers the encoder to traffic classification.](examples/et-bert/figure.png)](examples/et-bert/figure.pdf)

**[Editable PPTX](examples/et-bert/figure.pptx?raw=true)** · [draw.io](examples/et-bert/figure.drawio?raw=true) · [Vector PDF](examples/et-bert/figure.pdf) · [SVG](examples/et-bert/figure.svg) · [PNG](examples/et-bert/figure.png) · [Python source](examples/et-bert/build.py) · [Chinese version](README.zh-CN.md#et-bert)

The original reference example is a custom illustration based on [Lin et al., WWW 2022](https://arxiv.org/pdf/2202.06335#page=3). [Walk through the example](examples/et-bert/README.md#english).

## More ways to use the skill

| Need | Try this in Codex |
|---|---|
| A reviewer wants one change | `$academic-figures Reroute only the skip connection on slide 3. Save a copy and check that the other slides are unchanged.` |
| Your plot must be reproducible | `$academic-figures Plot the attached CSV with Python. Preserve missing values and include the script and data mapping.` |
| Labels vanish in print | `$academic-figures Review this PDF at 85 mm in color and grayscale. Flag unreadable labels and ambiguous arrows. Leave the file unchanged.` |

You can ask for a plan or tell Codex to draw directly in English or Chinese. Very dense vector scenes can take longer to convert to PowerPoint.

## Reproduce the examples

[Build from source](docs/setup.md#rebuild-the-examples) · [Skill instructions](skills/academic-figures/SKILL.md) · [SparseDrive](examples/sparsedrive/) · [ET-BERT](examples/et-bert/) · [Single-step example](examples/mechanism/) · [Masked autoencoder](examples/mae/) · [Patch colors](examples/patches/) · [Synthetic confusion matrices](examples/calibration/)

## License

Original code, illustrations, documentation and examples use the [MIT license](LICENSE). Third-party icons retain their own licenses. See [artwork credits and terms](skills/academic-figures/ARTWORK.md).

---

![privacy](https://img.shields.io/badge/privacy-local--first-007f72?style=flat-square) ![target](https://img.shields.io/badge/target-Codex%20Skill-3265bc?style=flat-square) [![release](https://img.shields.io/badge/release-v0.8.0-2b7a4b?style=flat-square)](https://github.com/wind127/academic-figures/releases/tag/v0.8.0) [![license](https://img.shields.io/badge/license-MIT-536579?style=flat-square)](LICENSE)
