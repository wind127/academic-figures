> 新绘方法图使用[制图流程](studio.md)时，用 plan.json 的 roles 和 example 一次生成共享样式和条件，分别在各图引用 sharedExample。下文的手动初始化和声明供独立复绘、旧稿或自定义工具使用，避免重复登记。

# 同一篇论文的角色色和字号

在画第一张图前，列出会在其他图里再次出现的对象、状态和数据系列。为每个角色确定一个稳定键和显示名。分区底色只表达布局。热图连续色阶只表达数值。对象身份用角色色，另配方向、形状、标记或线型。按论文核对这些含义，避免用序号表示身份。

## 同一篇论文中的示例

两幅方法图需要相互解释时，先按原文固定同一个对象、视角、索引顺序、单位与缩例条件。优先采用作者给的案例，再找论文方法段中第一个可以完整核实并显出关键变化的例子。统一用角色表中的短名称和键。图例中的模型整体与模型内部部件分开命名。共用角色的描边、标记和方向跟着对象走，分区底色只区分阶段。不同目的必须换例时，各图保留自己的条件，在图注说明变化。

可在两份方法图的 draw.js 内用同一短键登记可比较的条件，例如 `const c=AF.example('main',{items:5,selected:2,order:'forward'})`。从返回的 c 派生图形与标注。只用公开的数目、顺序、单位等简短标量，严禁填入样本标识、敏感信息、测量值或作图指令。用不同键区分本来就不相同的实例。检查按键比较字段集合和值，`mismatch` 需回查，`unpaired` 表示没有第二个同名记录，`no-contract` 表示没有记录。相等只证明所声明的字段相等，还要对照图面。独立会话不传递其他图的代码、构图和结果。单图、无统一实例或纯实测图无需登记。

## 一次生成，各图只读

从技能目录调用脚本，输入、草稿与输出均放在工作目录。下例的 `WORK` 指工作目录，`paper` 用可公开的简短标识。样式表对各图的绘制会话可见，勿放论文原文、人员信息或路径。

```sh
python scripts/paper_style.py init --paper public-id --role source=输入 --role target=输出 --out WORK/input/paper-style.json
```

**独立初始化。** 在单独的准备步骤中只提取论文里反复出现的 2–5 个对象，给出简短的稳定键和中文名。禁止写入具体情景的答案、计算结果、布局或绘制提示。按核定数据表中的原名加入系列。对象和系列合计不超过八个，系列最多五个，键互不重复。可用以下命令一次生成同时供方法图和数据图使用的表。

```sh
python scripts/paper_style.py init --paper public-id --role source=输入 --role target=输出 --series "Method B" --series "Method A" --out WORK/shared/paper-style.json
```

同类论文曲线图可在上述含系列的命令追加 `--series-preset classic`，依次用洋红、橙、青、蓝、紫描边并配不同点形和线型。在白底上加深浅色线，另核灰度辨识。未指定时保留原调色板。已有样式和用户审定的系列身份优先。若从已核样图指定精确颜色或标记，用 `--from-json` 载入全表，不同时传系列参数。

不传系列时按对象键排序分配初始色。传入 `--series` 时先按系列名排序分配互异标记、线型和颜色，再按 `--role` 的传入顺序分配对象色。发生版本切换或新增角色时保留原有键及色值，另存新表。不要按各图出现的角色子集分别生成。多次调用 `init` 不覆盖已有文件。相同配置返回原文件 SHA-256，冲突时退出。需要指定配色时用 `init --from-json WORK/spec.json --out WORK/input/paper-style.json`。最小单角色配置如下。

```json
{
  "schema": 1,
  "paper": "public-id",
  "roles": {
    "source": {
      "label": "输入",
      "color": "#2776A5",
      "fill": "#DAEAF7",
      "marker": "circle",
      "dash": "none"
    }
  },
  "type": {"panel": 9.6, "module": 8, "note": 7.47}
}
```

- `roles` 的键可含中文、连字符和内部空格。图表系列的键与数据表中的系列名精确对应。颜色用 `#RRGGBB`。跨角色不可复用任意描边或填色，保留黑、白和公共结构线色 `#172637`、`#364D61`、`#8BA3B9`。标记支持 `circle`、`triangle`、`square`、`diamond`、`cross`。线型可用 `none` 或用空格分隔的正数，如 `5 3`。
- `type` 可省，支持 [五种成品字号](profiles.md)。缺项沿用默认值。只共享字号、无语义色时允许空的 `roles`。
- 各图可以有独立输入目录。把同一份 `paper-style.json` 逐字节复制到每个目录，再将该目录交给 `framework.py` 或 `compose.py`。只共享经核对的样式表。独立绘制时无需互传图稿、脚本或其他会话记录。无该表时旧绘图脚本保持原行为。

## 在图元上绑定身份

```js
const W=900,H=250;
AF.paper();
AF.entity('source','source-input',r => {
  AF.chip(80,80,210,90,r.label,r,'module');
});
AF.route([[290,125],[570,125]]);
AF.entity('target','target-output',r => {
  rect(570,80,210,90,r.fill,r.color,2,5);
  AF.label(675,125,r.label,'module',true);
});
```

只读的 `paperStyle` 提供整表，`AF.role(key)` 返回对应的只读对象。启用样式表时用 `AF.paper()` 加载字号，单图不得另设冲突值。每次出现的图形与图例都用 `AF.entity(key,uniqueId,draw)` 绑定。首参数可重复，第二个参数是本图唯一且不含空格的组名。它支持在普通分组内调用，返回 `draw` 的结果。回调接收对应角色。可把角色对象直接作为组件的 `tone`，或用 `r.fill` 填充、`r.color` 描边或画实心标记。箭头用 `AF.route(points,{color:r.color,dash:r.dash})`。轮胎、描边、空槽等不承担身份的细节可用纯灰（如 #E5E5E5）或上述三种公共线色。其余辅助色放在角色组外，不能覆盖角色。公式和正文保留纯黑。新图每换一次顺序，都从稳定键取标签和样式。

当角色画成轨迹、时刻、节点或图例时，使用下列成对接口。它们内部已绑定角色，不再套一层 `AF.entity`。每个图例标记都应在图中找到同形同向的对应点。使用 `cross` 时统一为对角交叉的 ×。若画的是实物或模块，保留其具体轮廓，仍由 `AF.entity` 绑定。

```js
AF.roleLine('source','trajectory',[[100,180],[220,140],[360,170]],3);
AF.roleMark('source','sample-1',220,140,8);
AF.roleLine('source','key-line',[[490,120],[550,120]],3);
AF.roleMark('source','key-mark',520,120,8);
```

[数据图](charts.md)走 `plots.series` 或 `plots.heat`。系列数据与图例沿用同一键的颜色、标记和线型。热图可单独使用连续色阶和深底反白。图表字默认采用 `module` 级，另设时按 7.46–9.6 pt 核查。

## 核对成品

```sh
python scripts/paper_style.py check WORK/input/paper-style.json WORK/fig-1 WORK/fig-2
```

检查会重读每图的 `figure.svg` 与 `mapping.json`，比对样式表及 SVG 文件摘要，并重新核对图元。输出逐图所用角色、组数和整组未用键。每图可只出现部分角色。启用非空角色表时，每张方法图至少绑定一组。图表采用独立的数值色阶时不要求绑定任何类别。

在 `mapping.json` 及框架图 `review.json` 的 `paper_style` 中查看角色、组及问题。命令行发现图形冲突会保留预览并以非零状态退出。输入表格式错误、未知键或重复组名等会直接中断，应先纠正输入。

|检查提示|核对位置|
|---|---|
|`unbound-paint`、`missing-entities`|角色色被用于组外，或漏掉所有绑定。检查图例、箭头及重复对象。|
|`symbol-mismatch`|由点线接口生成的实际几何或虚线属性偏离角色，按相同键重绘标记与图例。|
|`paint-mismatch`、`label-mismatch`|组内图元用了其他颜色，或标出了另一角色的完整名称。|
|`missing-paint`、`hidden-paint`|只有文字或中性色，或指定图形被隐藏。|
|`nonblack-text`、`font`、`type-size`、`chart-size`|复查文字颜色、字族和实际印宽下的字号。|

工具只验证显式绑定和可辨认的样式。仍须按论文检查对象身份、状态转移、相对方向、系列顺序、标记、线型和图例含义。另核 PDF 嵌字、成品显示和 PPTX 分组。摘要一致不能证明图意正确。
