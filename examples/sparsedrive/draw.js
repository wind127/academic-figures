// Original native vector geometry. All coordinates use the same 1800 x 1004 canvas.
const W=1800,H=1004;
AF.paper();
// The standalone recipe retains the original Chinese labels.
const zh=typeof language==='undefined'||language==='zh';
const tr=(english,chinese)=>zh?chinese:english;
const ink='#1B3247',white='#FFFFFF',muted='#557589',outline='#7593A7',
      blue='#1261AC',sky='#74B9EE',ice='#EAF5FF',org='#B85713',amber='#F9AF5D',sand='#FFF2DE',
      jade='#107966',sea='#DDF4EB',violet='#6959A3',lav='#F2EFFC',red='#BD3045',rose='#FDE7E8';
const big=(x,y,s)=>AF.label(x,y,s,'module',true),
      txt=(x,y,s)=>AF.label(x,y,s,'note'),bold=(x,y,s)=>AF.label(x,y,s,'note',true),
      wire=(p,c=ink,sw=3,tip=14)=>AF.route(p,{color:c,sw,tip}),
      dot=(x,y,r,c)=>circle(x,y,r,c,'none',0),
      dn=(x,y,z,c=ink)=>wire([[x,y],[x,z]],c),
      rt=(x,y,z,c=ink)=>wire([[x,y],[z,y]],c),
      box=(x,y,w,h,f,c=ink,r=12,sw=2.1)=>rect(x,y,w,h,f,c,sw,r),
      tag=(x,y,s,c,f=white,r=21)=>{circle(x,y,r,f,c,2.5);big(x,y,s)},
      link=(a,b,y,col=ink)=>AF.bridge([a,y],[b,y],{color:col,tip:16,sw:3.4,gap:27,pad:10});
function poly(points,f,s='none',sw=1.6){path('M'+points.map(([x,y])=>x+' '+y).join(' L')+' Z',s,sw,f)}
function bez(pp,f='none',s=ink,sw=2.4,d='none'){
  path('M '+pp[0].join(' ')+' '+pp.slice(1).map(p=>p[0]+' '+p.slice(1).join(' ')).join(' '),s,sw,f,d)
}
const toxy=(x,y,k,theta)=>(a,b)=>[x+k*(a*Math.cos(theta)-b*Math.sin(theta)),y+k*(a*Math.sin(theta)+b*Math.cos(theta))];
// Top view. The windscreen and headlamps indicate heading.
function car(id,x,y,k,role='ego',angle=0){
 group(id,()=>{
 const [body,edge,roof]=role==='ego'?[sky,'#114B80','#D7EDFD']:[amber,'#8E4815','#FFF0C5'],glass='#294D66';
 const P=toxy(x,y,k,angle), paint=(arr,f,s='none',w=1.6)=>poly(arr.map(q=>P(...q)),f,s,w);
 for(const j of [-1,1]) for(const i of [-1,1])paint([[23*j,28*i],[30*j,28*i],[30*j,43*i],[23*j,43*i]],glass);
 paint([[-26,47],[-26,-34],[-24,-48],[-17,-54],[0,-56],[17,-54],[24,-48],[26,-34],[26,47],[20,53],[-20,53]],body,edge,2.6);
 paint([[-23,-28],[0,-34],[23,-28],[22,34],[15,43],[-15,43],[-22,34]],glass,edge);
 paint([[-17,-12],[0,-16],[17,-12],[17,23],[0,26],[-17,23]],roof,edge);
 for(const j of [-1,1]){
  paint([[23*j,-25],[32*j,-21],[33*j,-17],[22*j,-18]],edge);
  paint([[9*j,-51],[17*j,-51],[22*j,-46],[21*j,-42],[9*j,-46]],white);
  paint([[10*j,46],[22*j,43],[21*j,49],[10*j,50]],'#AD3440');
  line(...P(17*j,5),...P(24*j,5),body,Math.max(1.8,3*k));
 }
 });
}
function flowtip(x,y,t,c,r=14){
 const p=toxy(x,y,r,t);
 poly([p(0,0),p(-.58,1.05),p(.58,1.05)],c)
}
function turnGlyph(x,y,s,hand,c){
 const P=(a,b)=>[x+s*a,y+s*b];
 if(hand===0){line(...P(0,23),...P(0,-10),c,5*s);flowtip(...P(0,-23),0,c,15*s)}
 else{bez([P(0,23),['L',...P(0,1)],['Q',...P(0,-12),...P(10*hand,-12)],['L',...P(19*hand,-12)]],'none',c,5*s);
 flowtip(...P(29*hand,-12),hand*Math.PI/2,c,15*s)}
}
function tree(x,y,r){
 circle(x,y,r,'#BDDCCB','#79A692',1.6);
 dot(x-r*.17,y-r*.21,r*.67,'#D9EEDF');
 dot(x+r*.16,y+r*.21,r*.43,'#A6D2B8');
}

// A common road plan for the large panel and the chosen output. Its curbs,
// lane dividers and both vehicle origins follow the same scaling transform.
const ego=[819,745],other=[1112,369];
const branch=[{id:'A',raw:0.5,hit:true,at:[854,480],end:451,curve:[[819,745],['C',811,639,798,529,854,480],['C',901,439,970,451,1147,451]]},
 {id:'B',raw:0.4,hit:false,at:[855,562],end:536,curve:[[819,745],['C',818,640,821,591,855,562],['C',902,524,982,536,1147,536]]},
 {id:'C',raw:0.1,hit:false,at:[872,637],end:611,curve:[[819,745],['C',825,701,844,656,872,637],['C',921,604,1011,611,1147,611]]}];
const carMotion=[[[1112,369],['C',961,369,944,391,854,480],['C',785,549,678,543,678,764]],
 [[1112,369],['C',978,369,893,354,854,291],['Q',838,264,838,212]]];
function roadway(id,px=0,py=0,scale=1,short=false){
 group(id,()=>{
 const P=(x,y)=>[px+x*scale,py+y*scale], R=(x,y,w,h,f)=>rect(...P(x,y),w*scale,h*scale,f),
       L=(a,b,c,d,f,w,dash='none')=>line(...P(a,b),...P(c,d),f,Math.max(1.7,w*scale),dash);
 const curve=(arr,f,c='none',w=2.1,dash='none')=>bez([P(...arr[0]),...arr.slice(1).map(q=>[q[0],...q.slice(1).map((v,i)=>v*scale+(i%2?py:px))])],f,c,w,dash);
 const corner='#E5F2E9',road='#E1E9EF',kerb='#7992A0',ash='#B4C5D1';
 R(550,194,662,621,corner);
 R(592,194,346,621,road);
 const curb=[[938,194],['L',938,243],['Q',938,316,1015,316],['L',1212,316],['L',1212,666],['L',1015,666],['Q',938,666,938,739],['L',938,815]];
 curve(curb,road,kerb,Math.max(1.8,2.8*scale));
 L(592,194,592,815,kerb,2.8);
 // Lane markings and pedestrian crossings remain below all trajectory strokes.
 L(756,194,756,314,'#B38B3D',3.3);L(765,194,765,314,'#B38B3D',3.3);
 L(756,665,756,815,'#B38B3D',3.3);L(765,665,765,815,'#B38B3D',3.3);
 L(966,425,1212,425,'#B38B3D',3.2);
 L(657,447,657,674,ash,2.7,'12 11'); L(965,497,1212,497,white,5.4,'22 12');L(965,574,1212,574,white,5.4,'22 12');
 for(const yy of [256,684]) for(let i=0;i<14;i++) R(607+i*23,yy,14,36,white);
 for(let i=0;i<13;i++) R(1035,331+i*25,33,14,white);
 if(!short){
   for(const [xx,yy,r] of [[987,241,22],[1057,260,31],[1162,238,22],[995,761,28],[1077,720,20],[1160,760,29]])tree(...P(xx,yy),r*scale);
   for(const y of [231,767]){L(708,y-20,708,y+7,'#8CA1AF',6);flowtip(...P(708,y+22),Math.PI,'#8CA1AF',17*scale)}
   curve(carMotion[1],'none',org,6,'14 9');curve(carMotion[0],'none',org,6,'14 9');
   flowtip(...P(838,212),0,org,17);flowtip(...P(678,764),Math.PI,org,17);
 }
 for(const a of branch){
   if(short&&a.id!==winner.id)continue;
   curve(a.curve,'none',white,(short?15:11)*scale);
   curve(a.curve,'none',blue,(short?9:6.4)*scale);
   flowtip(...P(1147,a.end),Math.PI/2,blue,(short?24:18)*scale);
   if(!short){tag(...P(1180,a.end),a.id,blue);if(!a.hit)circle(...P(...a.at),9,white,blue,4)}
   if(short){
    const pts=a.curve.flatMap((p,i)=>i?[[p[1],p[2]],[p[3],p[4]],[p[5],p[6]]]:[p]);
    const at=(x,t)=>x[0]*(1-t)**3+3*x[1]*t*(1-t)**2+3*x[2]*t*t*(1-t)+x[3]*t**3;
    for(const [n,t]of [[0,.30],[0,.55],[0,.83],[3,.16],[3,.49],[3,.80]]){
      dot(...P(...[0,1].map(i=>at(pts.slice(n,n+4).map(a=>a[i]),t))),6.2,blue);
    }
   }
 }
 if(!short){
   circle(...P(842,257.75),9,white,org,4);
   const [u,v]=P(...branch[0].at);
   circle(u,v,34,white,red,3);
   circle(u,v,26,rose,red,2);
   line(u-12,v-12,u+12,v+12,'#000000',6); line(u-12,v+12,u+12,v-12,'#000000',6);
 }
 car(id+'-ego',...P(...ego),scale);
 car(id+'-other',...P(...other),scale,'other',-Math.PI/2);
 box(...P(550,194),662*scale,621*scale,'none',outline,0,1.8);
 });
}
// SparseDrive, May 2024, §3.3, Fig. 4, Appendix B.2. The mechanism is
// illustrated with Fig. 4's THREE illustrated scores, separate from six modes.
// A collision flag belongs to the example. No trained model outputs are guessed.
branch.forEach(a=>a.newScore=a.hit?0:a.raw);
const winner=branch.reduce((a,b)=>a.newScore>b.newScore?a:b);
if(winner.id!=='B'||branch[0].at.join()!==carMotion[0][1].slice(-2).join())throw Error('check the example');
group('zones',()=>{
 AF.panel(6,6,486,992,tr('(a) Parallel path decoding','(a) 并行解码多模态轨迹'),'green');
 AF.panel(508,6,746,992,tr('(b) Check right turns for collisions','(b) 右转候选的碰撞检查'),'orange');
 AF.panel(1270,6,524,992,tr('(c) Rescore and select a path','(c) 重评分后选择轨迹'),'purple');
});
group('parallel-input',()=>{
 big(zh?249:280,108,tr('Spatiotemporal features','时空交互后的实例特征'));
 AF.fork([101,111],[[82,166],[82,573]],42,{tip:13});
});
function decode(prefix,y,isEgo){
 const f=isEgo?ice:sand,c=isEgo?blue:org;
 group(prefix+'-decode',()=>{
  const a=y+14;
  big(zh?153:264,a,isEgo?tr('Plan the ego car’s path','自车规划'):tr('Predict other cars’ paths','周车预测'));
  txt(153,a+50,isEgo?tr('Ego features','自车特征'):tr('Car features','周车特征'));
  txt(360,a+50,isEgo?tr('Plan queries','规划模式查询'):tr('Motion queries','运动模式查询'));
  box(83,a+77,140,45,f,c,7);
  const sub=isEgo?'e':'d';
  AF.label(153,a+96,[{v:'F'},{sub}],'module');
  // Mode queries from Sec. B.2 are summed with the corresponding instance feature.
  box(289,a+77,142,45,f,c,7);
  AF.label(360,a+96,[{v:'MQ'},{sub:isEgo?'p':'m'}],'module');
  AF.sum(256,a+99,18,c,2.4);
  dn(256,a+127,a+180,c);bold(315,a+151,'MLP');
 });
}
decode('vehicle',152,false);
decode('ego',559,true);
group('vehicle-forecast',()=>{
 const source=[389,425];
 for(let i=0;i<6;i++){
   const y=379+i*20;
   const c=(i===0||i===4)?org:'#B6BFC7';
   bez([source,['C',263,425,230,y,106,y]],'none',c,(i===0||i===4)?4.5:2.5);
   dot(106,y,5.8,c);
 }
 car('agent-input',389,425,.77,'other',-Math.PI/2);
 txt(262,509,tr('6 paths per car, 12 steps each','每辆周车 6 条，各 12 个时刻'));
});
group('ego-forecast',()=>{
 for(let k=-1;k<=1;k++){
  const c=k===1?blue:'#90AABC';
  for(let i=0;i<6;i++){
   const x=k?265+k*(117+i*12):264+(i-2.5)*14,y=k?833+(i-2.5)*16:802;
   bez([[264,903],['C',264,852,264+(x-264)*.45,y,x,y]],'none',c,k===1?3.1:2.2);
   dot(x,y,4.5,c)
  }
 }
 car('ego-input',264,901,.65);
 txt(124,909,tr('Left','左转'));bold(402,909,tr('Right','右转'));txt(264,773,tr('Straight','直行'));
 txt(253,956,tr('6 plans per command, 6 steps each','每个指令 6 条，各 6 个时刻'));
});
group('intersection-caption',()=>{
 bold(881,113,tr('Check the two most likely paths for each other car','每辆周车取置信度最高的 2 条预测轨迹'));
 line(565,160,619,160,org,6,'14 9');txt(689,160,tr('Other car','周车预测'));
 line(774,160,827,160,blue,6.4);txt(896,160,tr('Ego plans','自车候选'));
 circle(989,160,9,white,blue,4);txt(1109,160,tr('Same time step','同一时刻位置'));
});
roadway('same-time-check');
group('impact-callout',()=>{
 box(604,368,200,64,white,red,10);big(704,400,tr('Collision','同一时刻碰撞'));
 line(790,432,825,458,red,2.8);
});
group('drive-command',()=>{
 box(550,847,353,58,ice,blue,10);
 bold(632,876,tr('Command','驾驶指令'));turnGlyph(736,876,.85,1,blue);
 big(828,876,tr('Right','右转'));
 rt(904,876,965,blue);bold(1091,876,tr('Keep right turns','保留右转候选'));
 txt(881,950,tr('Three of the six right turns are shown','右转候选仅绘 3 条（示意）'));
});
group('scores',()=>{
 big(1532,118,tr('Set scores to 0 for collisions','预测碰撞则置零，否则保留原分'));
 box(1307,156,456,307,white,outline,10,1.7);
 bold(1351,194,tr('Path','轨迹'));bold(1468,194,tr('Original','原始分'));bold(1663,194,tr('Adjusted','调整后'));
 const bar=(x,y,v,c)=>{
  const w=100*v/.5;
  rect(x,y-13,100,26,'#EBF0F4');
  if(v>0)rect(x,y-13,w,26,c);else line(x,y-15,x,y+15,c,4);
  bold(x+128,y,v===0?'0':v.toFixed(1));
 };
 branch.forEach((a,i)=>{
  const y=250+i*84;
  if(a.id===winner.id)box(1318,y-35,434,70,sea,jade,8);
  tag(1351,y,a.id,i===0?red:i===1?jade:blue,i===0?rose:white);
  bar(1396,y,a.raw,blue);rt(1552,y,1581,ink);bar(1595,y,a.newScore,i===0?red:i===1?jade:blue);
  bind('right-'+a.id,['Fig4',a.id],{before:a.raw,hit:a.hit,after:a.newScore},[1351,y]);
 })
 dn(1532,463,510);
 big(1532,538,tr('Select the top-scoring path','取调整后得分最高的轨迹'));
});
const outScale=.61;
roadway('chosen-path',1532-881*outScale,578-194*outScale,outScale,true);
group('path-id',()=>{tag(1615,901,winner.id,jade,white,22);bold(1679,901,tr('wins','入选'))});

group('pass-modes',()=>{
 link(440,546,435,org);link(451,546,876,blue);link(1213,1307,334);
});
