# Installation and example builds

[English home](../README.md) · [简体中文主页](../README.zh-CN.md) · [中文安装说明](#中文安装说明)

## Install with Codex

```text
Install or update https://github.com/wind127/academic-figures/tree/v0.6.0/skills/academic-figures and run python scripts/setup_tools.py in the skill folder.
```

This pins the skill to v0.6.0. If a previous version is installed, back up any local changes outside the skills directory before updating. Keep one active copy of the skill. The optional drawing environment uses Python 3.10+ with venv, Node.js 18+ and npm. Use Node.js 22 if you have a choice. The first setup needs an internet connection. [See the installer](../skills/academic-figures/scripts/setup_tools.py) and [Python dependencies](../skills/academic-figures/scripts/requirements.txt).

## Manual installation

Download the [standalone skill ZIP](https://github.com/wind127/academic-figures/releases/download/v0.6.0/academic-figures-v0.6.0.zip) and extract its `academic-figures` folder into `~/.agents/skills/`. For the examples, use the [full repository ZIP](https://github.com/wind127/academic-figures/archive/refs/tags/v0.6.0.zip) and copy only `skills/academic-figures` to that same location. On Windows, `~` means your user home. If a copy is already present, compare versions before replacing it. Copy the **folder containing SKILL.md**. Keep the checkout separately to rebuild examples.

For the full toolchain, open a shell in that installed folder and run the following command. Use `python3` or `py -3` in place of `python` when required.

```sh
python scripts/setup_tools.py
```

Start a fresh Codex chat. Attach a document and ask `$academic-figures Propose a figure for this section at 85 mm.` If the skill does not appear, restart Codex and confirm there is exactly one folder level between `skills` and `SKILL.md`. See [OpenAI's skill documentation](https://developers.openai.com/codex/skills/).

## Rebuild the examples

Work from the repository root with the toolchain already installed. Rebuild into fresh output folders. The skill installer alone does not copy the repository's examples.

**PowerShell**

```powershell
$py = python skills/academic-figures/scripts/doctor.py --python
& $py examples/et-bert/build.py out-et-bert
& $py skills/academic-figures/scripts/framework.py examples/sparsedrive/draw.js examples/sparsedrive out-sparsedrive 182
& $py skills/academic-figures/scripts/framework.py examples/autoccl/draw.js examples/autoccl out-autoccl
& $py examples/mae/build.py out-mae
& $py examples/patches/build.py out-patches
& $py examples/calibration/build.py out-calibration
```

**macOS and Linux**

```sh
PY="$(python3 skills/academic-figures/scripts/doctor.py --python)"
"$PY" examples/et-bert/build.py out-et-bert
"$PY" skills/academic-figures/scripts/framework.py examples/sparsedrive/draw.js examples/sparsedrive out-sparsedrive 182
"$PY" skills/academic-figures/scripts/framework.py examples/autoccl/draw.js examples/autoccl out-autoccl
"$PY" examples/mae/build.py out-mae
"$PY" examples/patches/build.py out-patches
"$PY" examples/calibration/build.py out-calibration
```

The [SparseDrive example](../examples/sparsedrive/README.md#english) draws the intersection, vehicles and paths with vector shapes. It writes an editable PPTX, SVG, PDF and PNG to `out-sparsedrive/` at 182 mm. The example uses the paper’s illustrative scores.

The [ET-BERT drawing script](../examples/et-bert/build.py) builds both languages in one run. It writes `out-et-bert/en/figure.*` in English and `out-et-bert/zh/figure.*` in Chinese. Each set includes PPTX, SVG, PDF and PNG files.

The [AutoCCL example](../examples/autoccl/README.md#english) uses the original Chinese drawing recipe. The framework command writes `out-autoccl/figure.pptx`, `figure.svg`, `figure.pdf`, `figure.png` and a layout report. The default width is 182 mm. All three examples rebuild from local code without a model call. Keep the published copies as a reference if your fonts differ.

The demo diagrams write native PowerPoint objects and SVG from the same coordinates. Their PDFs are rendered from SVG, and the PNGs are rendered from those PDFs. Reopen the PowerPoint file in your presentation app before submission to check font substitutions and shape layout. The [synthetic teaching example](../examples/calibration/) keeps its normalized input table in `out-calibration/input/` and writes the chart and data mapping to `out-calibration/result/`.

For new method diagrams, call `AF.paper()` before drawing. Add `--check-style` to the framework command to flag typography and routing issues. The command keeps the draft and `review.json` even when a style check fails. [See the drawing API](../skills/academic-figures/references/structure.md). The original examples retain their published styling.

## If a dependency is missing

- Run `python scripts/doctor.py` inside the installed skill. `python scripts/doctor.py --python` prints the isolated Python interpreter to use when invoking drawing scripts directly.
- The default runtime is `~/.cache/academic-figures/runtime-v1`. Set `AF_RUNTIME` to a dedicated empty directory before setup to change the location. Keep that variable set when drawing. Existing global Python and npm packages need no modifications.
- An installed Chrome, Chromium or Edge can supply PDF rendering. Set `AF_CHROME` to a compatible browser executable to select one. Without a detected browser, setup requests a Playwright Chromium headless shell. On minimal Linux systems, the browser may need additional OS libraries. See [Playwright browser dependencies](https://playwright.dev/docs/browsers#install-system-dependencies).
- Add the fonts required by the manuscript. The package does not distribute fonts or Office. For reproducibility, record the active font family and versions of the tools used for the submission.

## 中文安装说明

把下面一行发给 Codex 即可安装 Skill 和绘图工具。

```text
安装或更新 https://github.com/wind127/academic-figures/tree/v0.6.0/skills/academic-figures 并在技能目录运行 python scripts/setup_tools.py。
```

手动安装时，下载[独立 Skill 包](https://github.com/wind127/academic-figures/releases/download/v0.6.0/academic-figures-v0.6.0.zip)，将其中的 `academic-figures` 文件夹解压到 `~/.agents/skills/`。需要示例时可另下[完整源码包](https://github.com/wind127/academic-figures/archive/refs/tags/v0.6.0.zip)，其中的技能目录为 `skills/academic-figures`。从旧版升级时，先把本地修改备份到技能目录外，再更新原安装位置，只保留一个启用的版本。仅设计和审图时可跳过绘图依赖。完整安装需要含 venv 的 Python 3.10+ 和含 npm 的 Node.js 18+。在复制好的 Skill 目录运行 `python scripts/setup_tools.py`，首次运行需联网。

打开新对话后用 `$academic-figures` 调用。若未显示，重启 Codex 并核对目录层级。安装脚本会创建独立环境，自动检查依赖与无头浏览器导出能力。运行 `python scripts/doctor.py` 可复查。自定义环境目录用 `AF_RUNTIME`，已有浏览器可通过 `AF_CHROME` 指定。安装和绘图时保持设置一致。

复现示例时请保留完整仓库，在仓库根目录按[对应平台命令](#rebuild-the-examples)运行。输出目录必须是新目录。[SparseDrive 示例](../examples/sparsedrive/README.md#中文)用矢量图形绘制路口、车辆和轨迹，在 `out-sparsedrive/` 输出 PPTX、SVG、PDF 和 PNG。

[ET-BERT 绘图脚本](../examples/et-bert/build.py)一次生成英文版 `out-et-bert/en/figure.*` 和中文版 `out-et-bert/zh/figure.*`，每种语言均含 PPTX、SVG、PDF 和 PNG。

[AutoCCL 示例](../examples/autoccl/README.md#中文)使用实际交稿的中文绘图源码。命令按默认 182 mm 印宽输出 `out-autoccl/figure.pptx`、`figure.svg`、`figure.pdf`、`figure.png` 及版面检查文件。复现这三个示例均无需调用模型。

[合成数据教学示例](../examples/calibration/)在 `out-calibration/input/` 留存按行归一化的表格，在 `out-calibration/result/` 输出图和数据映射。仅用于演示绘图程序。

示意图由同一份几何描述分别生成原生 PPTX 和 SVG，PDF 从 SVG 导出，PNG 从 PDF 渲染。使用 PPTX 前仍需在目标办公软件中复看字体和排版。软件包不附 Office 或字体。

新绘方法图时，在绘图前调用 `AF.paper()`，并在 `framework.py` 命令末尾加 `--check-style` 检查排版和走线。检查发现问题时会保留草稿和 `review.json`，便于逐项修改。[绘图接口说明](../skills/academic-figures/references/structure.md)中有示例。复现上面的原始示例时保留其原有样式。
