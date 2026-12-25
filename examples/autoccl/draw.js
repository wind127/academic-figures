const W=1800,H=1210;
// Xu et al., AutoCCL, NSDI 2025. Table 2, §§2.3,4.1-4.3, Algorithms 1-2: three implementation fields define a subspace and three resource coordinates vary within it. §5.1-5.3: only Leader profiles/optimizes. §5.3 is a walk-through, not benchmark data.
const ink='#172B40', sub='#3D586F', blue='#22699F', blu='#DFEEFA', teal='#107468', mint='#D8F0E9', org='#AA541B', peach='#FFE5C7', red='#A93142', pink='#FDE4E5', pur='#654B96', lil='#EEE8FA', white='#FFFFFF', grey='#F3F7FA', edge='#ADBFCC';
const t=(x,y,s,f=27,b=0,c=ink)=>text(x,y,s,f,b?700:400,c);
const box=(x,y,w,h,fc,ec,rad=8,sw=2)=>rect(x,y,w,h,fc,ec,sw,rad);
const rt=(p,c=ink,sw=3,tip=14,d='none')=>AF.route(p,{color:c,sw,tip,dash:d});
const arr=(x,y,u,v,c=ink,sw=3,tip=14)=>rt([[x,y],[u,v]],c,sw,tip);
const chip=(x,y,w,h,s,bg,ec,c=ink,f=26,b=1)=>{box(x,y,w,h,bg,ec,6,2);t(x+w/2,y+h/2,s,f,b,c)};
const task={op:'AllGather',m:'40 MB',g:'GPU 0、1'}, cfg1=['Ring','LL','SHM','8','32','2 MB'],cfg2=cfg1.slice();cfg2[4]='64';const keys=['A','P','T','NC','NT','C'];const ms=[16,14];
const xs=[6,566],ycut=832;
group('regions',()=>{AF.panel(6,6,542,810,'(a) 训练中的集合通信测量','green');AF.panel(566,6,1228,810,'(b) AutoCCL 主节点优化器：子空间划分与坐标下降','orange');AF.panel(6,ycut,1788,372,'(c) 配置同步与复用','purple')});
// The timeline shows overlap only, not a measured time series. The repeated w is keyed by primitive, size and group MEMBERS.
group('early-iterations',()=>{
 t(277,109,'DNN 训练早期的并发执行',30,1);
 const x0=119; const row=[[[0,67],[74,128],[134,185]],[[29,78],[94,116],[128,177]]];
 for(let j=0;j<2;j++){
  let a=x0+j*202;
  row.forEach((r,k)=>r.forEach(([p,q],i)=>{let hit=k&&i!==1;let y=k?197:148;box(a+p,y,q-p,38,k?(hit?blue:'#B9D7EA'):mint,k?blue:teal,4,1.8);if(hit)t(a+(p+q)/2,y+17,'w',26,1,white)}));
 }
 t(67,166,'计算',26,1,teal);t(67,215,'通信',26,1,blue);line(312,134,312,241,sub,1.8,'6 5');arr(261,249,521,249,sub,2.1,11);
 line(148,236,107,273,blue,2,'6 5');line(197,236,333,273,blue,2,'6 5');
 box(56,274,456,83,'#F3F9FD',blue,10,2.2);
 [218,343].forEach(x=>line(x,285,x,347,'#8CB4D2',1.6));
 [[136,'通信原语',task.op],[280,'消息大小',task.m],[427,'组成员',task.g]].forEach(([x,h,v])=>{t(x,295,h,25,0,sub);t(x,333,v,27,1,blue)});
 arr(284,358,284,387);
});
group('replica-lookup',()=>{
 box(75,390,437,90,'#F5FAF8',teal,11,2.4);
 t(293,415,'各执行器按任务 w 查本地配置表',26,1);t(293,454,'无调优配置时采用 NCCL 默认值',25,0,sub);
 arr(293,480,293,509);
});
function gpu(x,y,c,col){for(let d=-18;d<=18;d+=9){for(let i of [-1,1]){line(x+d,y+i*24,x+d,y+i*32,c,3.5);line(x+i*24,y+d,x+i*32,y+d,c,3.5)}}box(x-25,y-25,50,50,col,c,6,2.8);box(x-17,y-17,34,34,white,c,3,2);for(let a=0;a<3;a++)for(let b=0;b<3;b++)rect(x-12+9*a,y-12+b*9,6.5,6.5,c)}
const nodes=[['主节点','GPU 0',blue,blu,'x₀'],['工作节点','GPU 1',teal,mint,'x₁']];
group('allgather-exchange',()=>{
 t(292,531,'AllGather：两端汇集全部数据',28,1);
 let py=[596,684];
 nodes.forEach(([name,id,c,bg,s],i)=>{let y=py[i];gpu(102,y,c,bg);t(199,y-15,name,25,1);t(199,y+16,id,25,0,sub);chip(264,y-23,54,46,s,bg,c,c,28);for(let j=0;j<2;j++){let n=nodes[j];chip(397+j*55,y-23,52,46,n[4],n[3],n[2],n[2],28)}});
 py.forEach((y,i)=>{let c=nodes[i][2];arr(320,y,393,y,c,2.6,12);arr(320,y+(i?-7:7),393,py[1-i]+(i?8:-8),c,2.6,12)});
});
group('leader-time',()=>{
 line(77,730,507,730,edge,1.8);circle(104,764,20,white,blue,3);line(104,764,104,750,blue,3);line(104,764,116,769,blue,3);line(98,739,110,739,blue,3);t(261,764,'主节点测得耗时',27,1);t(445,764,ms[1]+' ms',32,1,blue);
});
// Implementation alternatives: enumeration, not a heuristic classifier. Selected options are those of task_2 §5.3.
function topology(cx,cy,ring,c,fc){let n=ring?[[-19,-12],[19,-12],[19,12],[-19,12]]:[[0,-14],[-22,12],[0,12],[22,12]];let e=ring?[[0,1],[1,2],[2,3],[3,0]]:[[0,1],[0,2],[0,3]];e.forEach(([a,b])=>line(cx+n[a][0],cy+n[a][1],cx+n[b][0],cy+n[b][1],c,2.6));n.forEach(([dx,dy])=>circle(cx+dx,cy+dy,5.6,fc,c,2.1))}
group('enumerate-subspaces',()=>{
 t(873,112,'遍历实现参数组合，划分子空间',30,1,blue);
 const opts=[['Ring','Tree'],['LL','LL128','Simple'],['SHM','P2P']];
 opts.forEach((values,i)=>{let y=171+65*i;t(686,y,['算法 A','协议 P','传输方式 T'][i],26,1);let gap=10,ww=(374-gap*(values.length-1))/values.length;
 values.forEach((v,k)=>{let active=v===cfg1[i],x=772+k*(ww+gap),c=active?blue:sub;box(x,y-25,ww,50,active?blu:grey,active?blue:'#A1B3C2',7,active?2.7:1.8);if(i===0)topology(x+49,y,k===0,c,white);t(x+ww/2+(i===0?32:0),y,v,26,active,c)})});
 line(1176,93,1176,332,edge,2,'6 5');
});
// §2.3, §4.2: NC thread blocks process chunks in parallel; within a channel chunks are sequential. Schematic lanes omit middle channels.
group('resource-coordinates',()=>{
 t(1478,112,'利用带宽单峰性，逐维搜索资源参数',30,1,org);
 t(1289,168,'通道数 NC',26,1);t(1490,168,'每块线程数 NT',26,1);t(1685,168,'分块大小 C',26,1);
 const yy=[210,251,315];
 for(let j=0;j<3;j++){let y=yy[j];t(1260,y,['通道 1','通道 2','通道 8'][j],25,0,sub);arr(1311,y,1387,y,org,2.5,12);box(1394,y-16,173,32,'#FFF4E6',org,4,1.9);for(let u=0;u<Number(cfg1[4])/2;u++)for(let v=0;v<2;v++)circle(1405+10*u,y-6+v*12,3.25,org,'none',0);arr(1572,y,1607,y,org,2.5,12);for(let p of [0,1,3])box(1613+37*p,y-16,32,32,peach,org,3,1.8);for(let p=0;p<3;p++)circle(1694+9*p,y,2.4,org,'none',0)}
 [1260,1480,1685].forEach(x=>{for(let k=0;k<3;k++)circle(x,277+k*6,2.1,sub,'none',0)});
});
// Both sets of parameters make a single configuration; current and trial share the same arrays.
function cfgrow(x,y,width,height,vals,withLabels=false){let ww=[1.1,.76,1.12,.80,.80,1.07],sum=ww.reduce((a,b)=>a+b),p=x;
 ww.forEach((v,i)=>{let dx=v*width/sum,c=i===4?red:(i<3?blue:org),fc=i===4?pink:(i<3?blu:peach);if(withLabels)t(p+dx/2,y-23,keys[i],25,1,c);box(p+3,y,dx-6,height,fc,c,5,i===4?3:1.8);t(p+dx/2,y+height/2,vals[i],27,1,i===4?red:ink);p+=dx})}
group('current-configuration',()=>{
 rt([[614,346],[614,357],[1144,357],[1144,346]],blue,2.5,0);rt([[1207,346],[1207,357],[1750,357],[1750,346]],org,2.5,0);
 arr(879,357,879,389,blue);arr(1478,357,1478,389,org);
 let a=[600,1193];a.forEach((x,j)=>{let w=559;for(let k=0;k<3;k++){let i=3*j+k;let c=i===4?red:(j?org:blue);box(x+k*187,397,180,58,i===4?pink:(j?peach:blu),c,7,i===4?3:2);t(x+k*187+90,425,keys[i]+' = '+cfg1[i],27,1,c)}});
 t(1174,487,'任务 w 的当前配置',27,1);
 line(606,486,1017,486,edge,2);line(1336,486,1750,486,edge,2);
});
group('profile-history',()=>{
 t(792,542,'按配置记录耗时',29,1);
 box(606,581,362,202,white,'#7996AF',9,2.2);rect(608,583,358,57,grey);rect(608,706,358,73,'#EBF5FB');
 line(606,641,968,641,'#7996AF',1.7);line(606,705,968,705,'#7996AF',1.7);line(809,581,809,783,'#7996AF',1.7);
 t(706,610,'历史表：w',26,1);t(887,610,'耗时',26,1);t(706,673,'上次试验',26);t(887,673,ms[0]+' ms',27);t(706,743,'本次试验',26,1,blue);t(887,743,ms[1]+' ms',28,1,blue);
 AF.bridge([506,763],[604,763],{gap:28,sw:3.8,tip:16});
});
group('one-step-coordinate-descent',()=>{
 t(1348,542,'调优期间，任务 w 每执行一次就搜索一步',28,1);
 arr(969,675,998,675);
 path('M1002 675 L1145 573 L1288 675 L1145 777 Z',ink,2.5,'#F7F9FC');t(1145,654,'带宽是否超过',26,1);t(1145,692,'子空间最优值？',25,1);
 line(1288,675,1309,675,ink,3);rt([[1309,675],[1309,620],[1360,620]],teal,3.2,14);t(1339,593,'是',25,1,teal);
 rt([[1309,675],[1309,734],[1360,734]],sub,2.8,14);t(1339,760,'否',25,1,sub);circle(1309,675,4.3,ink,'none',0);
 box(1365,571,350,97,'#EDF9F5',teal,11,2.4);t(1540,598,'更新最优配置',27,1,teal);t(1540,640,'沿当前维度按带宽增幅调整',25);
 box(1365,686,350,97,grey,sub,11,2.1);t(1540,715,'保留最优配置',27,1);t(1540,754,'切换维度，重置步长',25);
});
// §5.2-5.3. The example follows the improvement path; NT=64 is a trial, never claimed to be the winner.
group('trial-versus-final',()=>{
 rect(1740,790,27,123,white);rt([[1715,620],[1753,620],[1753,734]],teal,3.1,0);line(1715,734,1753,734,sub,3.1);circle(1753,734,5.1,ink,'none',0);rt([[1753,734],[1753,937],[1696,937]],ink,3.3,16);t(1460,864,'调优期间按任务保存搜索进度',26,1,pur);t(1460,937,'候选配置示例：NT 从 32 增至 64',28,1,teal);cfgrow(1181,1003,576,50,cfg2,true);
 line(1192,1072,1750,1072,edge,1.7);
 t(1470,1103,'三维均无提升：记录最优值，切换子空间',25,0,sub);
 t(1470,1151,'遍历结束：复用各子空间中带宽最高的配置',25,1);
});
group('coordinator',()=>{
 box(831,979,278,108,'#F5F0FC',pur,12,2.4);t(970,1010,'主节点协调器',28,1,pur);t(970,1054,'组内原子广播',27,1);
 arr(1176,1029,1112,1029,pur,3.4,16);
 rt([[1187,1150],[970,1150],[970,1090]],pur,3.1,14);
});
group('replicated-configs',()=>{
 t(448,940,'各节点同步更新本地配置表',29,1);
 let yy=[1016,1121];nodes.forEach(([name,id,c,bg],i)=>{let y=yy[i];gpu(155,y,c,bg);t(264,y-16,name,25,1);t(264,y+17,id,25,0,sub);box(343,y-36,383,72,'#FCFAFE',pur,7,2.1);line(433,y-36,433,y+36,pur,1.9);t(388,y,'w',29,1,blue);let p=446;keys.forEach((k,j)=>{let w=[34,34,34,50,50,34][j];box(p,y-20,w,40,j<3?blu:peach,j<3?blue:org,3,1.5);t(p+w/2,y,k,25,1,j<3?blue:org);p+=w+5;})});
 AF.fork([831,1032],[[730,1016],[730,1121]],783,{color:pur,sw:3.4,tip:15});
});
group('next-call',()=>{
 rect(32,784,27,126,white);t(285,864,'下次执行 w 时读取新配置',26,1,pur);rt([[116,1121],[46,1121],[46,435],[72,435]],pur,3.4,15,'10 6');line(46,1016,116,1016,pur,3.4,'10 6');circle(46,1016,5,pur,'none',0);
});