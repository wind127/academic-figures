# 选择、组合与维护图形

每件素材沿用上游许可。第三方作品不适用本项目原创部分的 MIT 声明。先确定对象、动作、不能暗示的关系、成图宽度和交付范围。实体用图标帮助识别。数值、运算、方向、状态切换和实测结果另据输入绘制。没有匹配就保留空结果，改用简洁原生形状。授权范围不明时先不嵌入。

## 快速查找

在技能根目录运行以下示例。命令采用 Python 3.10+ 标准库。

```sh
python -X utf8 scripts/library.py search "服务器" --limit 3 --width-mm 9
python -X utf8 scripts/library.py search "server" --style 线稿 --license MIT
python -X utf8 scripts/library.py show 070
python -X utf8 scripts/library.py credits 070 --note "panel b, recoloured #184992"
python -X utf8 scripts/library.py validate
```

- `--tier general` 与 `--tier domain` 分通用和领域，`--category 05` 按原分类，`--variants` 展开同族配色。按对象短语检索。先用名字、同义词或精确编号，别把场景描述当作整段查询。返回值 `path` 从 `assets/` 起算，`inspect_mm` 是建议复看小尺寸的起点。
- 打开 [离线选图页](../assets/index.html) 做同宽、灰度比较，点击卡片查署名、变更和历史风险。来源链接指向外网，离线工作时勿点。实际用途还要逐项核对语义。外观相似的设备可能承担不同职责。
- 输出 `credits` 并随交付保留完整文本，注明图中位置和改动，核对 [许可文本](../assets/licenses/) 与上游声明。输出单张 PDF、对外出版、二次分发或商标使用另核条件。目录中的 `per-asset` 表示逐项查看来源与许可。对外使用时按对应条款保留出处、署名、许可和改动说明。检索结果不代表对具体用途的授权认定。

## 嵌入和绑定

把 `scripts` 加入导入路径。保持外层默认样式，避免用全局 CSS 改动所有子图元。每次嵌入给独立实例名，保留原比例。嵌入的 SVG 路径需由矢量工具编辑，不能承诺等同于 Office 原生形状。

```python
from pathlib import Path
from library import search, embed, credits
from components import compose, matrix
hits = search("server", style="线稿")
if hits:
    i = hits[0]["id"]
    symbol = embed(i, 8, 6, 48, 48, instance="node1")
    cells = matrix("inputs", [[2, 4], [3, 1]], x=80, y=2, cell=29, highlight=[(0, 1)])
    Path("draft.svg").write_text(compose(145, 64, symbol, cells), encoding="utf8")
    Path("sources.txt").write_text(credits([i], note="Node 1"), encoding="utf8")
```

命令用于新的输出目录。单色、线稿的指定墨色可用 `ink="#184992"` 调整，随后在署名里说明。先检查有无相同 ID、丢失渐变、裁切、小字、透明边缘和主题样式冲突。保留原文件和实例参数，按稿件最终宽度查看 PDF、灰度和实际导出。历史双端试插不能担保当前软件或改编件表现。

[组件](../scripts/components.py) 按输入重建，返回可组合的 SVG 字符串。下列示例彼此独立。每项有独立组、标识和 `data-*` 绑定。改值或移动对象时重新调用并复核图例与连接，不要只改显示文本。

- `matrix("m", [[1, 2], [0, -1]], highlight=[(1, 0)])` 用零基行列，缺失显示破折号。按需调大 cell。用于可核机制算例。
- `intervals("t", list("abcdef"), [(0,0,3,"P"),(1,1,5,"Q")])` 以顺序为横轴，分组为轨道号、起点、终点、短名。左闭右开。等宽索引不表达连续实时时长。
- `graph("net", {"a":(30,45,"P"),"b":(140,45,"Q")}, [("a","b","in"),("b","a","out")], legend=(170,26))` 保留方向、平行关系、自环和同款线型。调用者检查线路是否穿越第三个节点、超出版心或遮住图例。
- `mix("w", ["P","Q"], [8,-2], [.25,.75], fmt=lambda x:f"{x:g}")` 显示每项乘积及和，常规模式要求权重非负且合计为一。普通线性组合显式传 `normalized=False`。排印舍入单独核对，不改变计算量。
- `compose(260, 120, *parts, width_mm=90)` 校验组号与引用，宽高前两项为画布单位，另给实际印宽。检查边界、文字和箭头仍需渲染。

## 增量维护

只对另行批准的非冻结材料操作。使用 `inspect 文件.svg` 检查有限静态子集。拒绝外部依赖、活动元素、不支持的元素和失效引用。筛查不能替代权利审查、可信解析环境、人工语义核验和视觉试插。

将待加项独立置于临时目录。按 [现有清单](../assets/catalog.json) 中单条结构组装数组，附相对路径 icons、licenses 的引用文件。新编号从 631 起，禁复用停用编号。保留作者、来源页、原文件定位、上游摘要、改编链、适用授权、署名、印宽和双端实测。按 UTF-8 文件原始字节计算 SHA-256。新增记录必须给出 `approval` 对象，分别在 authority、source、semantic、rights、dual、print、duplicates 写入实际审定与检查证据定位。脚本检查字段与静态完整性，维护者要独立确认内容。近似外形只触发复看，不自动合并不同语义。

```sh
python scripts/library.py snapshot ../review-assets --add ../approved
python scripts/library.py --root ../review-assets validate
python scripts/library.py --root ../review-assets snapshot ../revised --withdraw 631 --reason "withdrawal authorised"
```

每次输出到全新目录，保存变更回执。若只撤回则不传 add。通过 `snapshot 新目录` 可按当前版本重建完整自包含索引。失败时保留旧版本，未通过的目录不得发布。回滚指向原已审版本。新批准前不替换运行库，旧编号与撤回记录单独留档。
