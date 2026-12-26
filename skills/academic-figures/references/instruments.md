# 可编辑的局部结构

在 `draw.js` 中按需组合，参数沿用[结构组件](structure.md)的坐标和配色。用唯一名称的 `group` 包住一个逻辑操作。以下省略 `AF.`。矩形端口对象含 `x,y,w,h,cx,cy` 和四个边中点 `top,bottom,left,right`，每个点为 `[x,y]`。

- `lanes(x,y,w,h,items,{size:26,gap:9})` 返回带原 id 的端口数组。每项用 `{id,label,tone}` 或 `{id,cells:色值数组}`。id 表示位置或对象，行内唯一，标签可以重复。
- `embed(x,y,w,h,[{name,items},…],opts)` 返回各行的端口数组。行名画在 x 左侧，按相同 id 顺序对齐。除 lanes 选项外可设 `gapY` 和行间符号 `op`（默认加号，仅对齐时传空串）。按原文标明相加对象，未知向量不填数值。
- `pick(row,id,to,{side:'bottom',via:[],color:'#A64350'})` 按 id 圈出一项并从指定侧经拐点连到终点，返回该项。先给出口留空。
- `attention(x,y,w,h,n,{mask:'full',query,r:9})` 上排输入、下排输出，标亮可选的第 query 个输出及其依赖，从 0 编号。mask 可传 `'causal'` 或 n 阶 0/1 数组，第 i 行第 j 列的 1 表示输出 i 可看输入 j。连线不表示注意力分值。
- `layers(x,y,w,h,[{name,draw},…],{repeat:1,tone:'blue',size:26,gap:40})` 依次串联操作。draw 接收内区的 x,y,w,h。最多叠三层示意，倍数标出整组实际重复次数。
- `panels(x,y,w,h,[{title,weight,tone},…],gap=16)` 按权重分栏，默认等宽，返回各栏内区端口。 `symbol(kind,x,y,w,h,tone)` 返回图标端口，支持 `phone server document database person record image`。 `link(a,b,opts)` 从端口对象 a 到 b 跨区直连，需同横轴或纵轴，留白及线型同 `bridge`。

## 选取一个位置的状态（示意，82 mm）

```js
const W=780,H=600, ids=['a','b','c','d'], target='c';
AF.paper();
const row=f=>ids.map((id,i)=>({id,...f(i)}));
group('sum',()=>AF.embed(136,28,590,119,[
  {name:'词元',items:row(i=>({label:ids[i]}))},
  {name:'位置',items:row(i=>({label:i+1,tone:'green'}))}
]));
AF.route([[431,151],[431,199]]);
group('encoder',()=>AF.layers(78,205,625,208,[
  {name:'因果注意力',draw:(...b)=>AF.attention(...b,ids.length,
    {mask:'causal',query:ids.indexOf(target)})},
  {name:'前馈网络',draw:(...b)=>AF.net(...b,[3,4,3])}
],{repeat:2}));
group('select',()=>{
  AF.route([[431,416],[431,451]]);
  AF.label(72,480,'隐状态');
  const r=AF.lanes(136,456,590,48,row(i=>({label:[{v:'h'},{sub:i+1}]})));
  AF.pick(r,target,[r[ids.indexOf(target)].cx,550]);
  AF.label(r[ids.indexOf(target)].cx,573,'送入分类器');
});
```

## 对齐相邻分区（示意，88 mm）

```js
const W=860,H=310;
AF.paper();
group('zones',()=>AF.panels(6,6,848,298,[
  {title:'文档采集',weight:2},{title:'存储',tone:'purple'}
]));
group('store',()=>{
  const doc=AF.symbol('document',346,113,139,139);
  const db=AF.symbol('database',645,113,139,139,'purple');
  AF.link(doc,db,{pad:8});
  const p=AF.symbol('person',70,113,139,139,'green');
  AF.route([p.right,doc.left]);
});
```
