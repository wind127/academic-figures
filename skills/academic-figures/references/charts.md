# 从已核实的表绘图

从工作目录调用 Skill 内的 [compose.py](../scripts/compose.py)。把本次用到的 UTF-8 CSV 单独放在 input/ 中，文件名为 data.csv。脚本自动提供 [plots.js](../scripts/plots.js) 的两个函数。两者只做绘图，输入已经按研究定义处理。用不可重复的记录键 id 追溯统计表。若 id 是派生键，另留从它回到原始记录的映射、聚合代码、单位和条件。

以下 draw.js 片段按实际字段、范围和版面修改。图内坐标是画布单位，font 为纸面 pt。每个面板的 x、y、w、h 指坐标轴或色块矩形，外侧要预留文字和色标空间。删除不适用的示例设置。

## 性能折线、配对点、差值区间

列为 id,series,x,y。区间另加 lo,hi 两端的绝对坐标。连续自变量使用真实数值。按系列和数值横坐标升序排列，缺测位置给出显式 NA 行，避免跳过断点。用核定的键列表检查漏行。差值图把零收入纵轴。区间的统计含义另写入图题或正文。

```js
const W=720,H=400;
plots.series({
  id:"trend",data:rows,kind:"line",keys:["方法甲","方法乙"],
  x:100,y:35,w:405,h:285,xTicks:[0,0.2,0.5,1],yTicks:[0,25,50,75,100],
  xLabel:"采样比例",yLabel:"准确率（%）",yGap:75,legend:[535,70],font:8
});
```

可将 kind 改为 points 或 interval。interval 适合相对零的差值。保持 keys 顺序可统一不同面板的颜色和标记。图例位置是首行样线左端，仅在已有共用图例时省略 legend。xFormat 与 yFormat 可传纯显示函数，刻度值、映射和原始记录保持数值。线图拒绝重复或逆序横坐标。经验累积分布须按真实阶跃另写 path，不能直接连成斜线。重叠记录仍须核重数。

## 有序量热图

列为 id,row,col,value。显式给出行列键序，数据逐格对应。缺值单独填 NA，格内出现灰色斜线，图外说明。百分数须由计数代码先按规定分母换算。本例只用已核定的 0 到 100 数值，零和低于显示精度的正值分开标示。

```js
const W=640,H=400;
plots.heat({
  id:"rate",data:rows,rowKeys:["组甲","组乙"],colKeys:["低","中","高"],
  x:123,y:60,w:360,h:240,rowTitle:"条件",colTitle:"强度",unit:"%",
  ticks:[0,25,50,75,100],font:8,
  format:v=>v>0&&v<1?"<1":v<100&&v>99?">99":String(Math.round(v))
});
```

用 labels:false 隐藏密集格字。同组共用相同刻度时，可在部分面板传 colorbar:false，只保留一个共用色标。放大查看轴键、色标端点和缺失标识。多面板先对齐键序和 ticks。当前内置色阶用于有序正量，差值类需另做以零为中心的发散色阶。

## 交付时保留什么

把下列命令中的 SKILL_ROOT 换成目录，当前工作目录需有 draw.js 与 input。目标印宽 130 mm 仅作命令示例。

```sh
python -B -X utf8 "SKILL_ROOT/scripts/compose.py" draw.js input figure-v1 130
```

在 mapping.json 核 source、links、outside、overlap 和 outputs。links 保存源键、值和坐标，越界或遮挡预警须逐项查看。保留 CSV、绘图脚本、依赖版本和参数。数据受限时交授权定位与摘要。未读原始记录时只确认所给表的呈现。箱线、柱纹、堆叠等可另用已有的 Matplotlib、R 或其他可复现代码路径，之后检查同源 PDF。
