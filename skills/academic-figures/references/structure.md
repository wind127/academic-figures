# 框架图的局部画法

在 `draw.js` 按需组合。用位置和颜色追踪同一对象，对齐并行路径，把分叉和汇合连到实际操作。用 `group('唯一名称',()=>{…})` 分组。

下列接口省略 `AF.`。矩形给左上角和总宽高，节点和文字给中心。[印宽](profiles.md) 182 mm 时建议画布宽 1800，字号 26–34。`color` 用 `#RRGGBB`，填色 `tone` 还可选 `blue green orange purple red gray`。

## 分区和标注

- `panel(x,y,w,h,title,tone='green')` 虚线外框和浅底标题，白色内区左右各缩 10、顶部缩 64。
- `label(cx,cy,s,size=28,bold=false,color)` 深色单行短标签。
- `chip(x,y,w,h,s,tone='blue',size=26)` 带字小块。`slices(x,y,w,h,labels,tones='blue',gap=7)` 横排等宽块，传同一填色或与标签等长的填色数组。
- `focus(x,y,w,h,color)` 红色虚线框圈出局部。

## 中间结构

- `vec(x,y,w,h,tones)` 用填色数组画行向量。`matrix(x,y,w,h,rows)` 传二维填色数组。实测热图走[数据图](charts.md)。
- `stack(x,y,w,h,n=3,tone='blue')` 错开叠放 n 层，返回最前层 `{x,y,w,h}` 供绘制内部操作。省略重复层时另标实际层数。
- `graph(nodes,edges,r=10)` 节点为 `[cx,cy,tone]`，边为 `[起点序号,终点序号,color,dash]`，从 0 编号，配色和线型可省。边无箭头。
- `net(x,y,w,h,counts,tones)` 相邻层全连接。传各层节点数数组，填色数组默认蓝、紫、绿循环。

## 连接

- `route(points,opts)` 按 `[[x,y],…]` 连到末端箭头，转角逐点给出。`opts` 可省，支持 `color`、线宽 `sw`（3）、虚线 `dash`（如 `'9 6'`）、箭头长 `tip`（14，设 0 去箭头）。
- `fork(root,ends,bend,opts)` 从一点 `[x,y]` 分到多个端点 `[[x,y],…]`，共用折线的横坐标为 `bend`。设 `vertical:true` 改用纵坐标，`merge:true` 反向汇入根点。折线与各端点间留出箭头长度。

- `bridge([x1,y1],[x2,y2],opts)` 仅用于**对齐的相邻跨区端口**。预留纯白通道，端点放在两边内框各自向内约 24 单位，线段中间的白色底衬断开两侧边框；勿压住对象或文字。支持 route 选项及 gap（通道宽 23）、pad（两端各保留 14 不盖白）。
- `track(lo,hi,n)` 把一段长度等分为 n 格，返回各格中心数组。上下各行用同一数组放置输入、变换和输出；删选或换序后按源索引重取中心。

- `concat(x,y,w,h,[a,b])` 按序拼接两个以上色块数组，并保留分界。源向量用 `AF.vec(...,a)` 和 `AF.vec(...,b)` 传同一批数组。只有另显投影或降维后才能改格数。

## 局部算例

示意印宽 83 mm，每对数值和对应结果同色。

```js
const W=820,H=260;
const a=[2,4,6,10], t=['blue','orange'];
AF.panel(8,8,804,244,'相邻分组（示意）');
AF.slices(48,144,290,48,a,[t[0],t[0],t[1],t[1]]);
AF.label(450,133,'两两取均值');
AF.route([[360,168],[540,168]]);
AF.slices(562,144,210,48,t.map((_,i)=>(a[2*i]+a[2*i+1])/2),t);
```
