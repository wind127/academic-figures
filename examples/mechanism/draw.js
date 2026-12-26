// One step of greedy non-maximum suppression. All coordinates and scores are illustrative.
// Draw at 182 mm. Coordinates are top-left corners in cells, independent of display scale.
const W=1800,H=946;
AF.paper();
const ink='#172637', mute='#8399A8', mark='#147568', reject='#B82D44', white='#FFFFFF';
const boxes=[
  {id:'A',x:1,y:2,n:6,score:.94,color:'#135EA2',fill:'#D5EAF9',dash:'none'},
  {id:'B',x:2,y:3,n:6,score:.89,color:'#B9560E',fill:'#FFE1BB',dash:'13 6'},
  {id:'C',x:6,y:2,n:6,score:.75,color:'#7045A6',fill:'#E9E0F7',dash:'19 5 5 5'}
].sort((a,b)=>b.score-a.score);
const [base,...rest]=boxes, threshold=.50;
function overlap(a,b) {
  const len=k=>Math.max(0,Math.min(a[k]+a.n,b[k]+b.n)-Math.max(a[k],b[k]));
  const w=len('x'),h=len('y'),area=w*h,union=a.n*a.n+b.n*b.n-area,ratio=area/union;
  return {b,w,h,area,union,ratio,keep:ratio<=threshold};
}
const pairs=rest.map(b=>overlap(base,b));
const kept=[base,...pairs.filter(p=>p.keep).map(p=>p.b)];
const label=AF.label, title=(x,y,t)=>label(x,y,t,'module',true);
const math=(x,y,t)=>label(x,y,[{math:t}],'module');
const tint='#65C7BB';
function outline(a,x,y,d,sw) {
  const u=x+d*a.x,v=y+d*a.y,l=d*a.n;
  for(const stroke of [white,a.color]){
    const width=stroke===white?sw+4:sw;
    for(const offset of [0,l]){
      line(u,v+offset,u+l,v+offset,stroke,width,a.dash);
      line(u+offset,v,u+offset,v+l,stroke,width,a.dash);
    }
  }
}
function tag(a,x,y) {
  rect(x-22,y-20,44,40,a.fill,a.color,2.8,6);
  title(x,y,a.id);
}
// Reuse the exact orchard and projection for the candidate set and the survivors.
function scene(name,x,y,d,list) {
  group(name,()=>{
    const X=u=>x+d*u,Y=v=>y+d*v;
    rect(x,y,13*d,10*d,'#F0F6EB',mute,1.8);
    function shape(points,fill,stroke='none',sw=0){
      path(points.replace(/(-?[\d.]+),(-?[\d.]+)/g,(_,u,v)=>X(+u)+' '+Y(+v)),stroke,sw,fill);
    }
    shape('M0,0.65 C3.8,1.8 7.6,0.5 13,0.18 L13,0.54 C7.6,0.92 3.8,2.16 0,1.06 Z','#91684D');
    function leaf(u,v,s,dir) {
      const p=(i,j)=>X(u+dir*i*s)+' '+Y(v+s*j);
      path('M'+p(0,0)+' C'+p(.6,-1.5)+' '+p(2,-1.35)+' '+p(3,-1.05)+' C'+p(2.5,.04)+' '+p(.7,.55)+' '+p(0,0)+'Z','#50876A',1.9,'#9BCC91');
      line(X(u),Y(v),X(u+2.45*s*dir),Y(v-.84*s),'#50876A',2.3);
    }
    leaf(3.5,1.5,.95,-1);leaf(4.2,2.3,.98,1);leaf(9.2,1.4,.84,1);
    leaf(12.9,8.8,1.2,-1);leaf(.12,7.92,.87,1);
    function apple(u,v,s) {
      const p=(i,j)=>X(u+i*s)+' '+Y(v+j*s);
      path('M'+p(0,-1.65)+' C'+p(.1,-2.45)+' '+p(-.39,-3.15)+' '+p(.28,-4.05),'#705139',6);
      path('M'+p(0,-1.77)+' C'+p(-2.83,-3.1)+' '+p(-2.99,.42)+' '+p(-1.58,2.08)+
        ' C'+p(-1,2.79)+' '+p(-.6,2.21)+' '+p(0,2.29)+' C'+p(.51,2.23)+' '+p(1.2,2.82)+' '+p(1.69,1.94)+
        ' C'+p(3.12,-.35)+' '+p(2.53,-3.12)+' '+p(0,-1.77)+'Z','#923E38',2.1,'#ED8370');
      path('M'+p(-1.52,-.15)+' C'+p(-1.54,-.95)+' '+p(-1.14,-1.41)+' '+p(-.63,-1.31),'#FFDBBE',9);
      path('M'+p(.16,1.88)+' C'+p(1.3,2.61)+' '+p(1.83,.48)+' '+p(1.95,-.53)+' C'+p(1.45,.76)+' '+p(1.15,1.36)+' '+p(.16,1.88)+'Z','none',0,'#CF5B51');
    }
    apple(4.23,5.21,1.02);apple(9.24,4.88,.99);
    list.forEach(a=>outline(a,x,y,d,4.8));
    list.forEach(a=>tag(a,X(a.x+(a.id==='C'?a.n:0)),Y(a.y+(a.id==='B'?a.n:0))));
  });
}
group('panels',()=>{
  AF.panel(6,6,532,H-12,'(a) 按置信度选出参照框');
  AF.panel(554,6,692,H-12,'(b) 逐框计算交并比','orange');
  AF.panel(1262,6,532,H-12,'(c) 移除重叠过多的框','purple');
});
title(272,115,'同类目标的候选框（示意）');
scene('candidates',51,158,34,boxes);
group('ranking',()=>{
  title(272,551,'按置信度从高到低排列');
  boxes.forEach((a,i)=>{
    const y=627+78*i;
    if(!i) rect(56,y-34,432,68,'#F2F7FD',base.color,2.5,10);
    tag(a,101,y);
    rect(151,y-13,230,26,'#EAF0F3');
    rect(151,y-13,230*a.score,26,a.color);
    label(431,y,a.score.toFixed(2),'module',!i);
  });
  AF.route([[272,830],[272,857]]);
  title(272,888,'以最高分框 '+base.id+' 为参照');
});
group('geometry-key',()=>{
  title(900,115,'每格面积为 1，并集不重复计算交集');
  [[608,base.fill,base.color,'仅参照框'],[825,tint,mark,'交集'],[985,white,mute,'仅另一候选框']].forEach(([x,f,c,t],i)=>{
    rect(x,160,28,28,f,c,2);
    if(i===2) {rect(x+1,161,13,26,rest[0].fill);rect(x+14,161,13,26,rest[1].fill);}
    if(i===1) circle(x+14,174,4.5,mark,'none');
    text(x+43,174,t,'note',400,'black','start');
  });
});
function compare(p,index) {
  const {b,w,h,area,union,ratio}=p;
  const y=222+350*index, d=32, x=604;
  const inside=(a,i,j)=>i>=a.x && i<a.x+a.n && j>=a.y && j<a.y+a.n;
  group('comparison-'+b.id,()=>{
    title(x+176,y,base.id+' 与 '+b.id);
    const top=y+45;
    for(let i=1;i<12;i++) for(let j=2;j<9;j++){
      const a=inside(base,i,j),other=inside(b,i,j);
      rect(x+(i-1)*d,top+(j-2)*d,d,d,a&&other?tint:a?base.fill:other?b.fill:'#F7F9FA','#ACC0CB',1.5);
      if(a&&other) circle(x+(i-.5)*d,top+(j-1.5)*d,4.5,mark,'none');
    }
    outline(base,x-d,top-d*2,d,3.6); outline(b,x-d,top-d*2,d,3.6);
    label(1100,y,'交集面积','note',true);
    math(1100,y+43,w+' × '+h+' = '+area);
    label(1100,y+107,'并集面积','note',true);
    math(1100,y+150,base.n**2+' + '+b.n**2+' − '+area+' = '+union);
    rect(986,y+193,228,75,'#EFF7F5',mark,2,9);
    math(1100,y+230,area+' / '+union+' ≈ '+ratio.toFixed(2));
    bind('iou-'+b.id,[base.id,b.id],ratio,[1100,y+230]);
  });
}
pairs.forEach(compare);
line(594,535,1206,535,'#B7C6CD',1.8,'10 7');
title(900,888,['交并比（IoU）',{math:' = '},'交集面积',{math:' / '},'并集面积']);
group('threshold',()=>{
  title(1528,115,['交并比',{math:' > '+threshold.toFixed(2)},' 时移除候选框']);
  const x=1370,span=222;
  [0,threshold,1].forEach(t=>{
    label(x+span*t,180,t===threshold?t.toFixed(2):t,'note');
    line(x+span*t,210,x+span*t,385,mute,1.6,'6 6');
  });
  pairs.forEach(({b,ratio,keep},i)=>{
    const y=252+98*i;
    tag(b,1322,y);
    rect(x,y-15,span,30,'#EAF0F3');
    rect(x,y-15,span*ratio,30,b.color);
    label(1644,y,ratio.toFixed(2),'module');
    rect(1693,y-26,76,52,keep?'#E0F6ED':'#FCE8EB',keep?mark:reject,2,7);
    title(1731,y,keep?'保留':'移除');
  });
  line(x+span*threshold,209,x+span*threshold,388,'#172637',3.4,'9 5');
  AF.route([[1528,401],[1528,446]]);
  title(1528,482,'本轮保留 '+kept.map(a=>a.id).join('、'));
});
scene('survivors',1307,515,34,kept);
label(1528,889,'保留框的置信度不变','note');
