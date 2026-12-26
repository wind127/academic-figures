# 框架与机制共用的可编辑图元

在 `draw.js` 按需组合。用位置和颜色追踪同一对象，对齐并行路径，把分叉和汇合连到实际操作。用 `group('唯一名称',()=>{…})` 分组。

下列接口省略 `AF.`。矩形给左上角和总宽高，节点和文字给中心。[印宽](profiles.md) 182 mm 时建议画布宽 1800。字号按印宽和层级确定。`color` 用 `#RRGGBB`，填色 `tone` 还可选 `blue green orange purple red gray`。

## 关键交接

在 draw.js 中根据原文列出需要核对的箭头，使用一次 `AF.checkPaths({nodes:{main:[10,25,60,24],skip:[100,75,40,20],sum:[120,37,8]},edges:[['main','sum'],['skip','sum']]})`。复用排版变量。节点值是矩形左上角与宽高、圆心与半径，或导出 SVG 中唯一的形状或组 id。坐标用根 viewBox 单位。每条边是一对节点名。不要将已画的箭头直接复制成期望清单，否则漏画的边也会漏检。

渲染后看 `review.paths`，按实际 SVG 线段、箭头、方向和端点查直接连接。也可把同结构的纯 JSON 另存到工作目录后运行 `python scripts/path_check.py figure.svg paths.json`。只覆盖受支持的直达线和折线。语义、分叉共用干线、遮挡、自绘曲线和未声明连接仍须逐一看图。未声明时检查跳过。出现疑点先看图再决定修连线或改端口，勿为通过检查删边或随意放大容差。

## 同篇点线标记

加载[共享样式表](paper-style.md)后，轨迹和图例用同一键。先用 `AF.roleLine(key,id,[[x,y],…],width=3)` 连线，再用 `AF.roleMark(key,id,x,y,radius)` 叠加标记。均为画布单位，每次用不同的组名，自动绑定颜色、标记及线型。点列表示实际轨迹，不用它绕开流程箭头的走线检查。无样式表时按同一局部函数复用形态。

## 新绘时先启用排版规范

在 `const W=…,H=…` 后、任何图元之前调用一次 `AF.paper()`。普通 `text` 和 AF 组件的文字随之统一为黑色，原来的填色参数仍作用于图形和箭头。旧脚本不调用时保留原样，复现旧稿或保护局改范围时勿自动套用。原始 `el`、`raw` 和短线组成的运算符要另核。

```js
const W=1800,H=410;
AF.paper();
AF.panel(10,10,1780,390,'(a) 逐层变换');
AF.label(900,150,['第 ',{v:'L'},' 层输出'],'module',true);
AF.label(900,234,[{v:'x'},{sub:'i',italic:true},{math:' = 2 × '},{v:'t'},{sup:2}],'module');
AF.label(900,314,'MLP  ·  32 ms','note');
```

- 普通中文、英文缩写和普通数值直接写。标签含公式时传数组，各段在同一个文本框内编辑。`{v:'x'}` 是斜体变量，`{math:' = 2 × '}` 是公式中的正体运算符和数字。上下标用 `{sub:0}`、`{sup:2}`，变量下标用 `{sub:'i',italic:true}`。各段只传单行文字，按含义拆分。不要把 `F × C`、有下标的变量或整条公式作为普通字符串。索引基线单独检查。
- 新标签优先传 `'panel'`、`'part'`、`'module'`、`'note'` 或 `'system'`。用 `AF.paper({module:8.5,note:8})` 可按期刊修改整级的**成品 pt**。在规范模式下，兼容组件传入的数值只作层级选择，低于 27、27 至小于 32、32 及以上分别映射为说明、模块和栏标题。缩放组还会改变最终字号，优先用原比例。不要给单个长词另降一级。
- 圈内加号用 `AF.sum(cx,cy,r,stroke,sw=3)` 画白底圆圈和黑色加号，stroke 只控制圈边。若自行画十字，笔画也用纯黑。没有层级标记或不确定的公式请查看 `review.json`。

## 按角色取用同篇样式

同篇任务按[论文级样式](paper-style.md)从输入读取 `paper-style.json`，用稳定角色键指定身份。以样式表中已定义的 `source` 为例，在 `AF.paper()` 后绘制一个实例。每次调用换唯一组名，角色键保持不变。

```js
AF.entity('source','source-at-entry',r=>{
  rect(50,90,160,64,r.fill,r.color,2,6);
  AF.label(130,122,r.label,'module',true);
});
```

`AF.role('source')` 返回角色。使用角色色的图元放在对应的 `AF.entity` 内。跨角色的关系和状态另标，别按数组位置赋色。语义检查以组与颜色绑定为依据，仍须复看真实对象及其方向。

## 分区和标注

- `panel(x,y,w,h,title,tone='green')` 虚线外框和浅底标题，白色内区左右各缩 10、顶部缩 64。多栏用 `panels(x,y,w,h,[{title,weight,tone},…],gap=16)` 返回内区端口。默认调用这些组件，避免手写彩条边、去掉外框或把所有内部对象都放入圆角卡片。共用坐标场景可采用单一白底。
- `label(cx,cy,s,size=28,bold=false,color)` 单行标签。启用排版后支持角色字号与混合字符数组。
- `chip(x,y,w,h,s,tone='blue',size=26)` 带字小块。`slices(x,y,w,h,labels,tones='blue',gap=7)` 横排等宽块，传同一填色或与标签等长的填色数组。
- `focus(x,y,w,h,color)` 红色虚线框圈出局部。

## 中间结构

- `vec(x,y,w,h,tones)` 用填色数组画行向量。`matrix(x,y,w,h,rows)` 传二维填色数组。实测热图走[数据图](charts.md)。
- `stack(x,y,w,h,n=3,tone='blue')` 错开叠放 n 层，返回最前层 `{x,y,w,h}` 供绘制内部操作。省略重复层时另标实际层数。
- `graph(nodes,edges,r=10)` 节点为 `[cx,cy,tone]`，边为 `[起点序号,终点序号,color,dash]`，从 0 编号，配色和线型可省。边无箭头。
- `net(x,y,w,h,counts,tones)` 相邻层全连接。传各层节点数数组，填色数组默认蓝、紫、绿循环。

## 同轴主路与局部变化

- `ports(x,y,w,h)` 返回矩形的 `{x,y,w,h,cx,cy,left,right,top,bottom}`。四边端口为中点坐标对。用同一份尺寸画对象、定义交接区域、给支路定位。
- `spine(boxes,{vertical:false,at,across:false})` 从左到右依次连接两个以上矩形，`vertical:true` 从上到下。自动取全部矩形公共区间中点，`at` 可指定共享的纵坐标或横坐标。默认画普通箭头，全部跨分区时传 `across:true` 留白穿框。可附加 `route` 参数。返回各段的 `[起点,终点]` 数组，供标注沿线对象。出现错位或空间不足先排齐端口。非连续关系、错位支路及回边单独绘制。仍须从原文独立声明关键边。
- `angle(center,from,to,r,{color,sw})` 三点均为 `[x,y]`，用已经画出的两射线端点作起止，以它们的公共原点为圆心绘制较小夹角的圆弧，不重复画射线。返回 `{degrees,mid}`，`mid` 为弧中点。半径不超过短边。示意计算用同一组坐标，原量需保持等比例，不从透视投影或非等比例图上读角度。
- `delta(x,y,w,h,before,after,{kept,added,removed})` 传同一坐标系中等大的二维 0/1 掩码。空白、保留、新增和移除分别画白底、实底、黑加号、黑减号。三种状态填色默认蓝、绿、橙，可传其他 `tone`。用对应短图例说明含义。返回与掩码同形的端口表，每个格子附 `state`，取值 `empty`、`kept`、`added` 或 `removed`。只用于原文明确支持的离散关系，每格边长至少 16 单位。连续实测量走数据图。

同位差异示例，印宽 90 mm。先从同一索引导出前后两幅掩码，再就地标出变化。样式表为相关对象指定颜色时用 `AF.entity` 绑定。

```js
const W=900,H=320;
AF.paper();
const src=[[1,0,0],[1,1,0]],dst=src.map(row=>[0,...row.slice(0,-1)]);
const bounds=[[40,100,180,120],[360,100,180,120],[680,100,180,120]];
for(const [i,mask] of [src,dst].entries())
  AF.matrix(...bounds[i],mask.map(row=>row.map(v=>v?'blue':'#FFFFFF')));
AF.delta(...bounds[2],src,dst);
const boxes=bounds.map(b=>AF.ports(...b));
AF.spine(boxes);
['原区域（示意）','向右移动一格','移前与移后对照'].forEach(
  (s,i)=>AF.label(boxes[i].cx,50,s,'module',true));
AF.label(720,270,[{math:'+'},' 新增    ',{math:'−'},' 移出'],'note');
AF.checkPaths({nodes:{a:bounds[0],b:bounds[1],c:bounds[2]},edges:[['a','b'],['b','c']]});
```

## 连接

- `route(points,opts)` 按 `[[x,y],…]` 连到末端箭头，先使端口同轴。可直连时只传起点和终点，确需转弯时逐点给出直角。`opts` 可省，支持 `color`、线宽 `sw`（3）、虚线 `dash`（如 `'9 6'`）、箭头长 `tip`（14，设 0 去箭头）。
- 必要的残差、反馈或避障可传 `{purpose:'residual',reason:'跳过两个模块后接加法器'}`，另有 `feedback`、`avoidance`。保留整条路径供复查，避免为消除提示把同一路径拆成散线。线段折返和箭头净空仍检查。核实没有必要的弯折应先调整端口。
- `fork(root,ends,bend,opts)` 从一点 `[x,y]` 分到多个端点 `[[x,y],…]`，共用折线的横坐标为 `bend`。设 `vertical:true` 改用纵坐标，`merge:true` 反向汇入根点。折线与各端点间留出箭头长度。

- `bridge([x1,y1],[x2,y2],opts)` 仅用于**对齐的相邻跨区端口**。预留纯白通道，端点放在两边内框各自向内约 24 单位，线段中间的白色底衬断开两侧边框；勿压住对象或文字。支持 route 选项及 gap（通道宽 23）、pad（两端各保留 14 不盖白）。
- `track(lo,hi,n)` 把一段长度等分为 n 格，返回各格中心数组。上下各行用同一数组放置输入、变换和输出；删选或换序后按源索引重取中心。

- `concat(x,y,w,h,[a,b])` 按序拼接两个以上色块数组，并保留分界。源向量用 `AF.vec(...,a)` 和 `AF.vec(...,b)` 传同一批数组。只有另显投影或降维后才能改格数。

## 局部算例

示意印宽 83 mm，每对数值和对应结果同色。

```js
const W=820,H=260;
AF.paper();
const a=[2,4,6,10], t=['blue','orange'];
AF.panel(8,8,804,244,'相邻分组（示意）');
AF.slices(48,144,290,48,a,[t[0],t[0],t[1],t[1]]);
AF.label(450,133,'两两取均值');
AF.route([[360,168],[540,168]]);
AF.slices(562,144,210,48,t.map((_,i)=>(a[2*i]+a[2*i+1])/2),t);
```
