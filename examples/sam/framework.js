// SAM image and prompt paths, decoder and multimask outputs.
// Sources: Kirillov et al., ICCV 2023, Fig. 4, supplement Sec. B, Fig. 9.
// Layout diagrams only. The feature tiles are symbolic, not activations.
const blue='#257CAD',jade='#16877E';
const blueP=['#D4EBFA','#9DCDE7','#66AFD6','#328ABC','#1D689A'];
const mintP=['#C7EDE7','#8AD8CD','#4ABCB3','#27998F','#15736F'];
const orangeP=['#FFE3BD','#FABF76','#EC994D','#D87625','#B44B17'];
function tiles(key,cx,cy,n,d,palette,offset=10){
  const side=n*d,x=cx-side/2,y=cy-side/2;
  group(key,()=>{
    for(let i=2;i>0;i--)rect(x+i*offset,y-i*offset,side,side,palette[i-1],palette[4],1.8,2);
    rect(x,y,side,side,WHT);
    for(let i=0;i<n;i++)for(let j=0;j<n;j++){
      const k=(3*i+j+2*i*j+(j*j+i*i)%7)%5;
      rect(x+d*i,y+j*d,d,d,palette[k],WHT,1.15);
    }
    rect(x,y,side,side,'none',palette[4],1.8);
  });
}
function vec(cx,cy,n,sw,h,p){
  for(let i=0;i<n;i++)rect(cx+(i-n/2)*sw,cy-h/2,sw,h,p[(i*3+Math.floor(i/2))%5],WHT,1.5);
  rect(cx-n*sw/2,cy-h/2,n*sw,h,'none',p[4],1.6);
}
function token(x,y,kind,r=13){
  if(kind===0){circle(x,y,r,'#FFD68A','#A95C08',2.3);return}
  if(kind===1){rect(x-r,y-r,2*r,2*r,'#82DAD0','#126865',2.3,3);return}
  if(kind===2){rect(x-r,y-r,2*r,2*r,'#F2F6F8','#8197A8',2.2,3);return}
  path('M '+x+' '+(y-r-2)+' L '+(x+r+2)+' '+y+' L '+x+' '+(y+r+2)+' L '+(x-r-2)+' '+y+' Z','#A74532',2,'#FC9273');
}
const words=(x,y,en,zh,s='module',b=false)=>lab(x,y,L(en,zh),s,b);
const pathInk={color:PEN,sw:3.2,tip:15};
// Use separate, continuous fills only where they carry grouping.
rect(655,78,263,573,'#EAF4FC','none',0,25);
rect(1405,78,380,573,'#EBF7F3','none',0,25);
rect(15,682,1770,370,'#EAF4FC','none',0,24);
group('headings',()=>{
  words(310,39,'Image and prompt encoders','图像编码与提示编码','panel',true);
  words(786,39,'Two-way decoder','双向解码','panel',true);
  words(1160,39,'Dynamic mask head','动态掩码头','panel',true);
  words(1595,39,'Masks and scores','掩码与预测 IoU','panel',true);
});
group('image-path',()=>{
  rect(21,97,214,214,'#EDF5EF','none',0,6);
  insect('image',128,210,.514,false);
  words(128,348,'1024 × 1024','1024 × 1024','note');
  edge(240,204,380,204);
  lab(310,163,'ViT-H/16','note',true);
  words(310,244,'+ conv','+ 卷积','note');
  tiles('cached-grid',442,210,6,19,blueP,8);
  words(449,103,'Image cache','图像特征缓存','module',true);
  lab(447,305,'64 × 64 × 256','note');
  edge(518,204,568,204);
  AF.sum(591,204,22,ink,3);
  edge(591,345,591,227);
  words(542,370,'No-mask vector','无掩码嵌入','note');
  edge(614,204,701,204);
});
group('point-path',()=>{
  const x=121,y=495,s=.48;
  outline(x,y,s,'#DDE7EC');
  glyph(x,y,s).fill(fore,'#B4D1DC');
  pin('foreground',x,y,s,first,14);
  words(x,604,'Positive click','前景点','module',true);
  edge(218,485,266,485);
  vec(311,485,5,16,43,blueP);
  lab(311,430,L('Position','位置'),'note');
  AF.sum(386,485,17,PEN,2.5);
  vec(463,485,5,16,43,orangeP);
  words(463,430,'Type','类型','note');
  edge(512,485,688,485);
  words(600,453,'256-D','256 维','note');
  for(let i=0;i<4;i++)token(303+i*39,575,1,13);
  token(463,575,0,13);
  words(395,622,'4 mask + 1 IoU tokens','掩码向量 × 4 及 IoU 向量 × 1','note');
  AF.route([[502,575],[638,575],[638,485]],{tip:0,color:PEN,sw:3.2});
  dot(638,485,5.5,PEN);
});
group('two-way',()=>{
  tiles('updated-features',780,210,6,21,blueP,8);
  words(786,109,'Image features','图像特征','module',true);
  edge(730,293,730,441,{sw:5,tip:20,color:blue});
  edge(846,441,846,293,{sw:5,tip:20,color:jade});
  lab(787,364,'× 2','panel',true);
  [3,1,1,1,1,0].forEach((k,i)=>token(701+i*34,485,k,12));
  words(786,569,'Token update','向量更新','module',true);
});
group('prediction',()=>{
  edge(873,204,1036,204);
  words(955,161,'Upscale 4×','上采样 4 倍','note');
  tiles('pixel-grid',1116,212,9,16,blueP,8);
  lab(1124,101,'256 × 256 × 32','note',true);
  edge(1211,204,1270,204);
  circle(1294,204,23,WHT,ink,3);
  dot(1294,204,6,'#000000');
  words(1292,141,'Dot product','逐像素点积','note',true);
  edge(1320,204,1403,204);
  AF.route([[902,485],[939,485],[939,427],[1050,427]],pathInk);
  words(992,393,'MLPs','MLP','note');
  for(let i=0;i<3;i++)vec(1125,399+i*28,8,16,21,mintP);
  words(1125,334,'3 mask vectors','3 个掩码向量','module',true);
  words(1125,509,'32-D each','每个 32 维','note');
  AF.route([[1196,427],[1294,427],[1294,229]],pathInk);
  AF.route([[939,485],[939,577],[1050,577]],pathInk);
  dot(939,485,5.5,PEN);
  words(992,543,'MLP','MLP','note');
  for(let i=0;i<3;i++)token(1083+46*i,577,0,13);
  edge(1195,577,1403,577);
  words(1129,622,'IoU estimates','质量预测','note');
});
// A single point selects the three multimask outputs. Their order
// and meanings here are illustrative. The slots do not encode classes.
group('candidate-pairs',()=>{
  for(let i=0;i<3;i++){
    const x=1549,y=192+i*184,s=.605;
    mask('output-'+i,x,y,s,i,true,'#CBD9E1');
    pin('prompt-reference-'+i,x,y,s,first,8.6);
    lab(1720,y-4,[{v:'q'},{sub:i+1}],'panel',true);
  }
});
function graphGroup(key,x,bottomToTop,isSelf=false){
  group(key,()=>{
    const top=807,low=934,n=6,at=(j)=>x+(j-2.5)*37;
    for(let i=0;i<n;i++)for(let j=0;j<n;j++) {
      if(j===2)continue;
      line(at(i),bottomToTop?low:top,at(j),bottomToTop?top:low,'#BCCFDB',1.65);
    }
    for(let i=0;i<n;i++){
      const color=isSelf?'#995939':bottomToTop?jade:blue;
      const target=at(2),sx=at(i),from=bottomToTop?low:top,ty=bottomToTop?top+18:low-18;
      const t=(ty-from)/(bottomToTop?top-low:low-top);
      line(sx,from,sx+(target-sx)*t,ty,color,2.9);
    }
    const ty=bottomToTop?top+16:low-16;
    const m=bottomToTop?1:-1;
    path('M '+at(2)+' '+ty+' l -8 '+m*13+' l 16 0 Z','none',0,isSelf?'#995939':bottomToTop?jade:blue);
    for(let i=0;i<n;i++){
      const k=[3,1,1,1,1,0][i];
      const image=(v,y)=>rect(v-13,y-13,26,26,blueP[(i+1)%4],blue,2.1,2);
      if(isSelf)token(at(i),top,k,12);else image(at(i),top);
      token(at(i),low,k,12);
    }
  });
}
group('decoder-detail',()=>{
  // arrows in the bipartite sketches indicate information into a query
  const xs=[180,509,835,1161,1584];
  const labels=[L('Token self-attention','向量自注意力'),L('Tokens read image','向量读取图像'),L('Token MLP','逐向量 MLP'),L('Image reads tokens','图像读取向量'),L('Final image read','向量再读图像')];
  xs.forEach((x,i)=>lab(x,741,labels[i],'module',true));
  graphGroup('self',xs[0],false,true);
  graphGroup('read-pixels',xs[1],false);
  graphGroup('write-pixels',xs[3],true);
  graphGroup('final-read',xs[4],false);
  for(let i=0;i<6;i++){
    const x=xs[2]+(i-2.5)*37,k=[3,1,1,1,1,0][i];
    token(x,807,k,12);token(x,934,k,12);
    line(x,823,x,915,'#558888',2.6);
    for(let j=-1;j<=1;j++)rect(x-13,864+j*15,26,11,['#97D3D1','#5FA8A0','#21776C'][j+1],'none',0,2);
  }
  for(let i=0;i<4;i++)edge(xs[i]+125,871,xs[i+1]-125,871);
  path('M 56 968 L 56 986 L 1284 986 L 1284 968',PEN,2.8);
  words(669,1020,'Two-way block × 2','双向注意力块 × 2','module',true);
  words(1584,1006,'Once after both blocks','两轮后执行一次','note');
});
AF.checkPaths({nodes:{image:[21,97,214,214],cache:[385,137,130,130],add:[591,204,22],
  dense:[434,345,229,54],updated:[707,131,159,143],up:[1044,124,160,160],
  vectors:[1061,388,128,79],dot:[1294,204,23],pairs:[1405,78,380,573],
  scores:[1069,562,121,30],point:[26,425,185,132],encoding:[271,462,232,46],tokens:[688,467,198,36]},
  edges:[['image','cache'],['cache','add'],['dense','add'],['add','updated'],['updated','up'],
   ['up','dot'],['vectors','dot'],['dot','pairs'],['scores','pairs'],['point','encoding'],['encoding','tokens']]});
