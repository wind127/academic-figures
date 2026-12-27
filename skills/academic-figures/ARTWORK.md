# Icon sources and reuse · 图标来源与使用

The [MIT license](LICENSE) covers the original code, artwork, instructions and examples in this project. The [library](assets/icons/) contains 1,005 original SVGs and 193 third-party SVGs. Third-party artwork retains its own license. The table counts active files only. Earlier review PDFs also show [retired IDs](assets/changes.json). Each icon ID has a source, creator, modification history and license in the [credits](assets/attribution.txt) and [catalog](assets/catalog.json). The catalog field `per-asset` directs you to that item's terms.

| Source families | Items | Original terms |
|---|---:|---|
| Academic Figures · [network illustrations 631–662](assets/reviews/631-662.pdf) | 32 | [Project MIT license](assets/licenses/Academic-Figures-MIT.txt) |
| Academic Figures · [cross-disciplinary illustrations 663–984](assets/reviews/663-984.pdf) | 315 | [Project MIT license](assets/licenses/Academic-Figures-MIT.txt) |
| Academic Figures · [cross-disciplinary illustrations 985–1630](assets/reviews/985-1630.pdf) | 622 | [Project MIT license](assets/licenses/Academic-Figures-MIT.txt) |
| Academic Figures · [communication and data illustrations 1631–1666](assets/reviews/1631-1666.pdf) | 36 | [Project MIT license](assets/licenses/Academic-Figures-MIT.txt) |
| Fluent UI, Fluent Emoji | 73 | [MIT](https://opensource.org/license/mit) with their respective copyright notices |
| Openclipart, CV GFX ML | 70 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| Tango 0.8.90 | 31 | [Public domain declaration](assets/licenses/Tango-COPYING.txt) and [authors](assets/licenses/Tango-AUTHORS.txt) |
| [ShowNet Icons](https://github.com/interop-tokyo-shownet/shownet-icons) | 19 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), © 2025 Interop Tokyo ShowNet NOC Team, design by Ekaki-san (pero-san) |

Keep the [license files](assets/licenses/) and attribution information with copies of the library. To reuse individual assets, look up their exact terms and include relevant credits and notices with your work. State any further modifications. Run this example in the skill directory for one asset.

```sh
python -X utf8 scripts/library.py credits 045 --note "Panel B, original colors" > credits.txt
```

第三方 SVG 逐项保留上游许可，项目 MIT 声明只适用于原创部分。可从 [署名清单](assets/attribution.txt) 按编号查原作者、来源、改动和条款。在本地打开[离线选图页](assets/index.html)可同宽比较候选。单独导出时按条款保留适用的署名、原始链接、许可和改动说明。以上命令中的编号和改动文字须按实际使用替换。

### 网络系统插图 631–662

这 32 件原创 SVG 使用项目 MIT 许可。每个文件本身就是矢量源稿。见[新增清单](assets/reviews/631-662.json)与[图册和校样](assets/reviews/631-662.pdf)。第 1 页列出名称和编号，第 2 页按编号对照 PowerPoint 16.0、WPS 演示 12.0 的试插导出和标称印宽的灰度图。

### 跨领域插图 663–984

这批原创 SVG 最初有 322 件，现有 315 件在库，使用项目 MIT 许可。见[新增清单](assets/reviews/663-984.json)与[图册和校样](assets/reviews/663-984.pdf)。第 1–18 页按主题展示矢量原图和中英文名称，第 19–36 页按相同顺序展示 PowerPoint 16.0、WPS 演示 12.0 的实际导出和灰度校样。灰度图旁的毫米数指建议复看的印宽。两端均逐件插入了独立 SVG。部分金属表面和机身渐变在 PowerPoint 中略深，出图时可对照相应校样。

### 跨领域插图 985–1630

这批原创 SVG 最初有 646 件，现有 622 件在库，使用项目 MIT 许可。见[新增清单](assets/reviews/985-1630.json)与[图册和校样](assets/reviews/985-1630.pdf)。第 1–36 页展示各主题的矢量原图和中英文名称。原图页码加 36，即可对照同一主题的 PowerPoint 16.0、WPS 演示 12.0 实际导出和标注印宽的灰度校样。两端均逐件试插。PowerPoint 中部分金属渐变和阴影较深。

### 通信与数据插图 1631–1666

[本批新增](assets/changes.json)的 36 件彩色立体 SVG 使用项目 MIT 许可，分为通信接入与服务、文件与数据交换、图结构与关系、数据处理与标注四类。[图册与校样](assets/reviews/1631-1666.pdf)第 1–4 页展示矢量原图，第 5–8 页依次展示 PowerPoint 16.0、WPS 演示 12.0 试插导出和灰度校样。按原始大小打印可复核建议印宽。

### 校样与相似度

上表统计当前在库的 1,198 件素材。[首轮撤回](assets/reviews/withdraw-23.json)后，[目录整理](assets/reviews/metadata-1423.json)更新了检索词、名称和用途提醒。[第二轮撤回](assets/reviews/withdraw-14.json)移除了 8 件彩色立体插图和 6 件其他风格的图标。[第三轮撤回](assets/reviews/withdraw-247.json)按风格审核结果移除了 247 件图标，相关的[历史许可文本](assets/reviews/retired-licenses/)单独保留。累计停用 284 个编号，其中 253 个来自 v0.7.1 的图标库，31 个来自本次新增批次，均不再分配。历史校样、入库清单与相似度记录保留当时的名称与编号。

目录中 `approval.dual` 的 IoU 比较两端导出与浏览器渲染的前景区域。白底等比放置，RGB 均值低于 230 的像素计入前景。`approval.duplicates` 另以灰度轮廓裁边后归一至 40 × 40 像素，记录在先编号中重叠度最高的一项。轮廓相近时另查内部细节和用途。两种比较都辅以目视复核。
