# Academic Figures

**English** · [简体中文](README.zh-CN.md)　 ·　 [Install](#install-in-codex) · [Examples](#reproduce-the-examples) · [Download ET-BERT PPTX](https://raw.githubusercontent.com/wind127/academic-figures/main/examples/et-bert/figure.pptx)

A **Codex skill** for researchers and graduate students turning methods, equations and CSV files into figures for papers and theses. Keep an editable source for the next revision and check the figure at its final print width.

> Follow `F109` through ET-BERT. What does the model learn to predict, and what carries over to traffic classification?

[![ET-BERT converts adjacent bytes into tokens, masks F109 during pre-training and transfers the encoder weights to a traffic classifier.](examples/et-bert/figure.png)](examples/et-bert/figure.pdf)

**[Edit in PowerPoint](https://raw.githubusercontent.com/wind127/academic-figures/main/examples/et-bert/figure.pptx)** · [SVG](examples/et-bert/figure.svg) · [PDF](examples/et-bert/figure.pdf) · [Python source](examples/et-bert/build.py) · [Figure notes](examples/et-bert/README.md#english)

This teaching diagram follows [Lin et al., ET-BERT (WWW 2022)](https://arxiv.org/pdf/2202.06335#page=3). On the left, two adjacent bytes, `F1` and `09`, form the token `F109`. In the center, the model sees `[MASK]` in its place and learns to recover `F109` from context. The classifier on the right starts with **the pretrained encoder weights** and fine-tunes them on labeled traffic.

## Install in Codex

Paste this **one line** into Codex.

```text
Install https://github.com/wind127/academic-figures/tree/main/skills/academic-figures and run its scripts/setup_tools.py
```

The figure tools need **Python 3.10+** with venv and **Node.js 18+** with npm. Setup creates an isolated runtime, checks dependencies and tests PDF export. It uses an available Chromium browser or downloads a headless one. For design advice and figure review, installing the skill alone is enough. [Manual setup and troubleshooting](docs/setup.md)

In a new chat, attach your method section or data and try one of these.

| What is slowing you down? | Ask Codex |
|---|---|
| The method is a wall of boxes. | `$academic-figures Draw the attached method at 170 mm. Show where the two streams share weights and where they merge. Deliver editable PPTX and PDF.` |
| A reviewer asked for one change. | `$academic-figures Only reroute the skip connection on slide 3. Keep all labels and other slides intact. Save a copy and check the diff.` |
| The plot looks fine until it fits one column. | `$academic-figures Review this PDF at 85 mm in color and grayscale. Flag unreadable labels and ambiguous lines. Do not edit.` |

## What you get

- **Method diagrams** with operations, branches and shared parameters. Choose [native PowerPoint objects](skills/academic-figures/references/native.md) or SVG. A PowerPoint export to PDF needs a compatible presentation app.
- **Rebuildable plots** from CSV, with record keys and source hashes. Missing measurements stay missing. Line, point, interval and heatmap helpers are [included](skills/academic-figures/references/charts.md).
- **Print checks** for effective type size, line width and raster resolution, plus grayscale and two color-vision previews. Inspect the rendering before submission.
- **446 offline SVGs** searchable in English and Chinese. Open [assets/index.html](skills/academic-figures/assets/index.html) locally after installation to compare icons and find attribution.

Describe the figure in English or Chinese. For a new figure, Codex proposes a design first. Ask it to **draw directly** to continue through rendering and revision. For a review, it leaves the original alone.

## Reproduce the examples

[Rebuild the examples locally](docs/setup.md#rebuild-the-examples) · [Read the skill instructions](skills/academic-figures/SKILL.md)

[ET-BERT in English and Chinese](examples/et-bert/) · [Masked autoencoder](examples/mae/) · [Patch colors](examples/patches/) · [Synthetic confusion matrices](examples/calibration/)

## License

Original code, documentation and examples are [MIT licensed](LICENSE). The bundled third-party icons retain their own licenses. See [artwork credits and terms](skills/academic-figures/ARTWORK.md) before reusing an icon.
