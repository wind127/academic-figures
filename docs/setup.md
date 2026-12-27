# Installation and example builds

[English home](../README.md) · [简体中文主页](../README.zh-CN.md) · [中文安装说明](#中文安装说明)

## Install with Codex

```text
Install or update https://github.com/wind127/academic-figures/tree/v0.8.0/skills/academic-figures and run python scripts/setup_tools.py and python -X utf8 scripts/library.py validate in the skill folder to verify PDF export and all 1,198 SVGs.
```

This pins the skill to v0.8.0. If a previous version is installed, back up any local changes outside the skills directory before updating. Keep one active copy of the skill. The optional drawing environment uses Python 3.10+ with venv, Node.js 18+ and npm. Use Node.js 22 if you have a choice. The first setup needs an internet connection. Codex needs permission to write to the skill and runtime directories and launch a headless browser for the PDF test. Look for `Ready` after the test. [See the installer](../skills/academic-figures/scripts/setup_tools.py) and [Python dependencies](../skills/academic-figures/scripts/requirements.txt).

## Manual installation

Download the [standalone skill ZIP](https://github.com/wind127/academic-figures/releases/download/v0.8.0/academic-figures-v0.8.0.zip) and extract its `academic-figures` folder into `~/.agents/skills/`. For the examples shown here, download the [full repository ZIP](https://github.com/wind127/academic-figures/archive/refs/heads/main.zip) and keep it separate from the installed skill. On Windows, `~` means your user home. To upgrade, move your previous skill folder outside the active skills directory, then install the entire **folder containing SKILL.md**. Merging the two folders leaves withdrawn icons on disk. Run `python -X utf8 scripts/library.py validate` inside the new folder and check for `1198` items. Keep the previous folder if you need to reproduce figures that reference withdrawn IDs.

For the full toolchain, open a shell in that installed folder and run the following command. Use `python3` or `py -3` in place of `python` when required.

```sh
python scripts/setup_tools.py
```

Start a fresh Codex chat. Attach a document and ask `$academic-figures Propose a figure for this section at 85 mm.` If the skill does not appear, restart Codex and confirm there is exactly one folder level between `skills` and `SKILL.md`. See [OpenAI's skill documentation](https://developers.openai.com/codex/skills/).

## Draw a pair from one paper

Attach the paper and ask `$academic-figures Draw an editable mechanism diagram and a separate framework diagram from this paper.` Use a session that can run local scripts and view images. The [workflow guide](../skills/academic-figures/references/studio.md) covers reference images, planning, draft proofs and the selected versions. An editor with independent sessions can use the optional [handoff tool](../skills/academic-figures/scripts/handoff.py). The tool does not open sessions or contact a model on its own.

## Rebuild the examples

Work from the repository root with the toolchain already installed. Rebuild into fresh output folders. The skill installer alone does not copy the repository's examples.

**PowerShell**

```powershell
$py = python skills/academic-figures/scripts/doctor.py --python
& $py examples/et-bert/build.py out-et-bert
& $py examples/sparsedrive/build.py out-sparsedrive
& $py examples/mae/build.py out-mae
& $py examples/patches/build.py out-patches
& $py examples/calibration/build.py out-calibration
```

**macOS and Linux**

```sh
PY="$(python3 skills/academic-figures/scripts/doctor.py --python)"
"$PY" examples/et-bert/build.py out-et-bert
"$PY" examples/sparsedrive/build.py out-sparsedrive
"$PY" examples/mae/build.py out-mae
"$PY" examples/patches/build.py out-patches
"$PY" examples/calibration/build.py out-calibration
```

The [SparseDrive](../examples/sparsedrive/README.md#english) and [ET-BERT](../examples/et-bert/README.md#english) scripts each build both languages locally without a model call. In `out-sparsedrive/` and `out-et-bert/`, look for `en/figure.*` and `zh/figure.*`. Each set includes editable PPTX and draw.io files, plus SVG, PDF and PNG at 182 mm. The repository stores the English files as `figure.*` and the Chinese files as `figure-zh.*`.

The demo diagrams write native PowerPoint objects and SVG from the same coordinates. Their PDFs are rendered from SVG, and the PNGs are rendered from those PDFs. Reopen the PowerPoint file in your presentation app before submission to check font substitutions and shape layout. The [synthetic teaching example](../examples/calibration/) keeps its normalized input table in `out-calibration/input/` and writes the chart and data mapping to `out-calibration/result/`.

For new method diagrams, call `AF.paper()` before drawing. Add `--check-style` to the framework command to flag typography and routing issues. The command keeps the draft and `review.json` even when a style check fails. [See the drawing API](../skills/academic-figures/references/structure.md). The original examples retain their published styling.

## Edit in draw.io

The exporter is included in v0.8.0. With the [drawing tools](#manual-installation) installed, `compose.py`, `framework.py` and `studio.py draw` automatically write `figure.drawio` beside supported SVGs. Export runs locally without the draw.io app. To convert an existing project SVG, run the commands for your platform from the repository root.

**PowerShell**

```powershell
$py = python skills/academic-figures/scripts/doctor.py --python
& $py skills/academic-figures/scripts/drawio.py examples/sparsedrive/figure.svg turn.drawio
```

**macOS and Linux**

```sh
PY="$(python3 skills/academic-figures/scripts/doctor.py --python)"
"$PY" skills/academic-figures/scripts/drawio.py examples/sparsedrive/figure.svg turn.drawio
```

Open `turn.drawio` in draw.io and double-click a label to edit it. Select inside a group to move an individual shape. Straight lines and polylines have editable endpoints. Arrows snap to shapes when both ends uniquely match side centers in the same group. Curves are custom vector shapes. Each library icon or screenshot remains one image.

Choose a new output filename. For unsupported SVG features such as filters or arbitrary rotations, the standalone converter reports an error. A regular build keeps the print exports and records `drawio_error` in `mapping.json`. Save manual edits as a copy to preserve the recorded file hashes. Fonts, line ends, joins and arrowheads may look slightly different in draw.io. Use the PDF to check print dimensions.

## If a dependency is missing

- Run `python scripts/doctor.py` inside the installed skill. `python scripts/doctor.py --python` prints the isolated Python interpreter to use when invoking drawing scripts directly.
- The default runtime is `~/.cache/academic-figures/runtime-v1`. Set `AF_RUNTIME` to a dedicated empty directory before setup to change the location. Keep that variable set when drawing. Existing global Python and npm packages need no modifications.
- An installed Chrome, Chromium or Edge can supply PDF rendering. Set `AF_CHROME` to a compatible browser executable to select one. Without a detected browser, setup requests a Playwright Chromium headless shell. On minimal Linux systems, the browser may need additional OS libraries. See [Playwright browser dependencies](https://playwright.dev/docs/browsers#install-system-dependencies).
- Add the fonts required by the manuscript. The package does not distribute fonts or Office. For reproducibility, record the active font family and versions of the tools used for the submission.

## 中文安装说明

把下面一行发给 Codex 即可安装 Skill 和绘图工具。

```text
安装或更新 https://github.com/wind127/academic-figures/tree/v0.8.0/skills/academic-figures 并在技能目录依次运行 python scripts/setup_tools.py 和 python -X utf8 scripts/library.py validate，验证 PDF 导出和全部 1,198 件 SVG 素材。
```

手动安装时，下载[独立 Skill 包](https://github.com/wind127/academic-figures/releases/download/v0.8.0/academic-figures-v0.8.0.zip)，将其中的 `academic-figures` 文件夹解压到 `~/.agents/skills/`。如需复现主页示例，另行下载[主分支完整源码包](https://github.com/wind127/academic-figures/archive/refs/heads/main.zip)，与已安装的 Skill 分开存放。升级时，先将旧版完整移到技能目录外，再放入新版文件夹。直接覆盖会留下已撤回的图标。在新版目录运行 `python -X utf8 scripts/library.py validate`，核对素材数为 1198。若旧稿引用了已撤回的编号，可用备份复现。仅设计和审图时可跳过绘图依赖。完整安装需要含 venv 的 Python 3.10+ 和含 npm 的 Node.js 18+。在复制好的 Skill 目录运行 `python scripts/setup_tools.py`，首次运行需联网。Codex 需要有权写入技能和运行环境目录，并启动无头浏览器验证 PDF 导出。测试成功后会显示 `Ready`。

打开新对话后用 `$academic-figures` 调用。若未显示，重启 Codex 并核对目录层级。安装脚本会创建独立环境，自动检查依赖与无头浏览器导出能力。运行 `python scripts/doctor.py` 可复查。自定义环境目录用 `AF_RUNTIME`，已有浏览器可通过 `AF_CHROME` 指定。安装和绘图时保持设置一致。

一次绘制同篇两张图时，选用能运行脚本和看图的会话，附上论文后输入 `请用 $academic-figures 根据所附论文直接绘制一张中文核心机制示意图和一张中文整体框架图。`。[绘图流程](../skills/academic-figures/references/studio.md)说明如何查看样张、独立构图、复查校样和选稿。支持独立会话的工具还可使用[分图交接脚本](../skills/academic-figures/scripts/handoff.py)。脚本本身不会启动新会话或调用模型。

复现示例时请保留完整仓库，在仓库根目录按[对应平台命令](#rebuild-the-examples)运行。输出目录必须是新目录。

[SparseDrive](../examples/sparsedrive/README.md#中文) 和 [ET-BERT](../examples/et-bert/README.md#中文) 的脚本都能在本地一次生成中英文两版，无需调用模型。分别在 `out-sparsedrive/`、`out-et-bert/` 下查看英文版 `en/figure.*` 和中文版 `zh/figure.*`，每版均含可编辑的 PPTX 和 draw.io 文件，以及 182 mm 印宽的 SVG、PDF 和 PNG。仓库中对应的文件名为 `figure.*` 和 `figure-zh.*`。

[合成数据教学示例](../examples/calibration/)在 `out-calibration/input/` 留存按行归一化的表格，在 `out-calibration/result/` 输出图和数据映射。仅用于演示绘图程序。

示意图由同一份几何描述分别生成原生 PPTX 和 SVG，PDF 从 SVG 导出，PNG 从 PDF 渲染。使用 PPTX 前仍需在目标办公软件中复看字体和排版。软件包不附 Office 或字体。

新绘方法图时，在绘图前调用 `AF.paper()`，并在 `framework.py` 命令末尾加 `--check-style` 检查排版和走线。检查发现问题时会保留草稿和 `review.json`，便于逐项修改。[绘图接口说明](../skills/academic-figures/references/structure.md)中有示例。复现上面的原始示例时保留其原有样式。

## 用 draw.io 编辑

v0.8.0 安装包已包含导出脚本。配置好绘图工具后，`compose.py`、`framework.py` 和 `studio.py draw` 会在支持的 SVG 旁自动生成 `figure.drawio`。导出全程在本地完成，无需安装 draw.io。已有项目 SVG 也可以单独转换。在仓库根目录运行对应平台的命令。

**PowerShell**

```powershell
$py = python skills/academic-figures/scripts/doctor.py --python
& $py skills/academic-figures/scripts/drawio.py examples/sparsedrive/figure-zh.svg turn-zh.drawio
```

**macOS 和 Linux**

```sh
PY="$(python3 skills/academic-figures/scripts/doctor.py --python)"
"$PY" skills/academic-figures/scripts/drawio.py examples/sparsedrive/figure-zh.svg turn-zh.drawio
```

用 draw.io 打开 `turn-zh.drawio`，双击标签即可改字，选中组内对象即可单独移动。直线和折线的端点可拖动。箭头两端都能唯一匹配同组图形的边中点时会自动连接。曲线保留为自定义矢量形状，每个素材库图标或截图保留为一个图片对象。

输出文件须使用新文件名。遇到滤镜、任意旋转等不支持的 SVG 特性时，单独转换命令会报错，常规构建保留印刷文件并在 `mapping.json` 中记录 `drawio_error`。手工修改请另存副本，以免影响原文件的摘要核验。draw.io 中的字体、线端、折角和箭头外观可能与 SVG 略有差异。印刷尺寸以 PDF 为准。
