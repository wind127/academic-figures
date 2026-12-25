# Icon sources and reuse · 图标来源与使用

The [MIT license](LICENSE) covers the original code, instructions and examples in this project. Icons in [assets/icons](assets/icons/) retain the terms of their respective upstream sources. Each icon ID has a source, creator, modification history and license in the [credits](assets/attribution.txt) and [catalog](assets/catalog.json). The catalog field `per-asset` directs you to that item's terms.

| Source families | Items | Original terms |
|---|---:|---|
| Carbon, IconPark | 157 | [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) |
| Tabler, Fluent UI, Fluent Emoji, EOS, Phosphor | 155 | [MIT](https://opensource.org/license/mit) with their respective copyright notices |
| Openclipart, CV GFX ML | 82 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| Tango 0.8.90 | 31 | [Public domain declaration](assets/licenses/Tango-COPYING.txt) and [authors](assets/licenses/Tango-AUTHORS.txt) |
| [ShowNet Icons](https://github.com/interop-tokyo-shownet/shownet-icons) | 21 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), © 2025 Interop Tokyo ShowNet NOC Team, design by Ekaki-san (pero-san) |

Keep the [license files](assets/licenses/) and attribution information with copies of the library. To reuse individual assets, look up their exact terms and include relevant credits and notices with your work. State any further modifications. Run this example in the skill directory for one asset.

```sh
python -X utf8 scripts/library.py credits 045 --note "Panel B, recolored" > credits.txt
```

第三方 SVG 逐项保留上游许可，项目 MIT 声明只适用于原创部分。可从 [署名清单](assets/attribution.txt) 按编号查原作者、来源、改动和条款。在本地打开[离线选图页](assets/index.html)可同宽比较候选。单独导出时按条款保留适用的署名、原始链接、许可和改动说明。以上命令中的编号和改动文字须按实际使用替换。
