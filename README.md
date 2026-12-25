# Academic Figures

**English** · [简体中文](README.zh-CN.md)　 ·　 [Install](#install-in-codex) · [Examples](#reproduce-the-examples) · [Edit the first figure](https://raw.githubusercontent.com/wind127/academic-figures/main/examples/mae/figure.pptx)

A **Codex skill** for researchers and graduate students turning methods, equations and CSV files into figures for papers and theses. Keep an editable source for the next revision and check the figure at its final print width.

> In a masked autoencoder, which patches reach the encoder, and which ones count toward the loss?

[![MAE pretraining. Four visible patches go through a ViT encoder. A decoder restores all 16 positions. Only the 12 hidden patches contribute to the loss.](examples/mae/figure.png)](examples/mae/figure.pdf)

**[Edit in PowerPoint](https://raw.githubusercontent.com/wind127/academic-figures/main/examples/mae/figure.pptx)** · [SVG](examples/mae/figure.svg) · [PDF](examples/mae/figure.pdf) · [Python source](examples/mae/build.py) · [Figure notes](examples/mae/README.md)

An original teaching figure for [He et al., *Masked Autoencoders Are Scalable Vision Learners*](https://arxiv.org/abs/2111.06377) (CVPR 2022). Follow the numbered patches through the shuffle. The mask tokens first appear **after** the encoder. The hatched cells show where the [training code](https://github.com/facebookresearch/mae/blob/main/models_mae.py) computes the loss.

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

## Follow a result back to the data

**Which mistake got less common?** Read the outlined cells below. Out of 200 foxes in each synthetic example, 56 were classified as dogs before and 16 after. Cat accuracy also fell by two percentage points. Both panels use the same class order and color scale.

[![Two synthetic confusion matrices. The outlined fox-to-dog cell changes from 28% to 8%.](examples/calibration/figure.png)](examples/calibration/figure.pdf)

[Source CSV](examples/calibration/data.csv) · [Drawing code](examples/calibration/draw.js) · [Value-to-row mapping](examples/calibration/mapping.json) · [SVG](examples/calibration/figure.svg) · [PDF](examples/calibration/figure.pdf)

For research results, the skill uses code and supplied records. Missing measurements stay missing. A screenshot can document a real interface, but it cannot establish a performance claim.

## Revise the source, keep the measurements aligned

> Split an image into nine patches. Hide 2, 6 and 7. Show the mean RGB values of the remaining patches in their original order.

[![A landscape split into nine tiles. Three are masked, and the six visible tiles are paired with their measured RGB means.](examples/patches/figure.png)](examples/patches/figure.pdf)

[Editable PowerPoint](https://raw.githubusercontent.com/wind127/academic-figures/main/examples/patches/figure.pptx) · [SVG](examples/patches/figure.svg) · [Vector PDF](examples/patches/figure.pdf) · [Python source](examples/patches/build.py)

The numbers come from the image. Swap a hidden patch for a visible one in the source and the tile labels, measurements and bars update together. The PowerPoint contains editable shapes, text and groups.

## What you get

- **Method diagrams** with operations, branches and shared parameters. Choose [native PowerPoint objects](skills/academic-figures/references/native.md) or SVG. A PowerPoint export to PDF needs a compatible presentation app.
- **Rebuildable plots** from CSV, with record keys and source hashes. Line, point, interval and heatmap helpers are [included](skills/academic-figures/references/charts.md).
- **Print checks** for effective type size, line width and raster resolution, plus grayscale and two color-vision previews. Inspect the rendering before submission.
- **446 offline SVGs** searchable in English and Chinese. Open [assets/index.html](skills/academic-figures/assets/index.html) locally after installation to compare icons and find attribution.

Describe the figure in English or Chinese. For a new figure, Codex proposes a design first. Ask it to **draw directly** to continue through rendering and revision. For a review, it leaves the original alone.

## Reproduce the examples

All three examples use the included drawing tools and ship with source files. The diagrams share an original vector landscape. The heatmaps use synthetic counts. [Rebuild them locally](docs/setup.md#rebuild-the-examples) or browse the [skill instructions](skills/academic-figures/SKILL.md).

## License

Original code, documentation and examples are [MIT licensed](LICENSE). The bundled third-party icons retain their own licenses. See [artwork credits and terms](skills/academic-figures/ARTWORK.md) before reusing an icon.
