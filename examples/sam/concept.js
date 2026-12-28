// Botanical context is separate from the selected object.
function habitat(){
  const leaf=(x,y,s,angle,a,b)=>{
    const {fill}=glyph(x,y,s,1,angle);
    fill('M 0 0 C -10 -39 0 -84 91 -111 C 88 -34 57 -7 0 0 Z',a);
    fill('M 0 0 C 9 -32 45 -53 91 -111 C 42 -46 40 -11 0 0 Z',b);
  };
  function flower(x,y,r){
    for(let i=0;i<9;i++){
      const {fill}=glyph(x,y,r,1,i*2*Math.PI/9);
      fill('M 0 1 C -15 -20 -15 -38 -5 -47 C 0 -52 6 -48 9 -42 C 17 -29 10 -9 0 1 Z',i%3?'#ED8061':'#F49974');
      fill('M 0 0 C -6 -9 -5 -22 -2 -31 C 0 -15 6 -9 0 0 Z','#DB5742');
    }
    dot(x,y,r*15,'#7F412F');dot(x,y,r*11,'#EB9B32');
    for(let i=0;i<8;i++) dot(x+Math.cos(i*.7854)*r*10,y+Math.sin(i*.7854)*r*10,r*2.5,'#FFDD71');
  }
  group('garden',()=>{
    path('M 51 401 C 39 253 111 138 256 130 C 395 116 538 142 588 287 C 655 479 511 674 346 684 C 137 698 57 554 51 401 Z','none',0,'#EDF5EF');
    leaf(159,626,1.5,-1.29,'#C1DED3','#A0D1C1');
    leaf(232,644,1.05,-2,'#8DC5AD','#75B499');
    leaf(125,580,1.05,-.3,'#82BD9C','#599D84');
    leaf(441,639,1.6,.12,'#A3CEBB','#7EB59B');
    leaf(476,610,.97,.91,'#549785','#34796F');
    leaf(529,524,1.1,-.48,'#82B29D','#5A9489');
    leaf(540,480,.84,-1.23,'#A1CEB8','#74B399');
    leaf(222,633,1.1,1.24,'#BCDCC8','#88C3AC');
    leaf(410,646,.8,1.35,'#A2C8B6','#6CAB97');
    path('M 49 411 C 106 540 68 640 291 695','#4C8B7B',4,'none');
    path('M 568 422 C 613 609 474 676 370 692','#4C8B7B',4,'none');
    flower(129,563,1.21);flower(534,561,.87);flower(203,636,.63);
    for(const [x,y,r] of [[56,483,9],[81,510,6],[70,559,4],[73,593,6],[99,627,9],[114,650,5],[562,629,9],[578,610,4],[592,582,6],[599,484,7],[550,402,8],[264,164,5],[390,175,6]])dot(x,y,r,'#EDB54B');
  });
}
// Kirillov et al., ICCV 2023, Figs. 3–4 and supplementary Sec. B.
// A second prompt requests a new single-mask result, never a
// set intersection or a filter over the previous three outputs.
const bx=316,by=401,bs=1.45;
group('one-prompt',()=>{
  lab(318,53,L('One foreground click','一个前景点'),'part',true);
  habitat();
  insect('input-butterfly',bx,by,bs);
  pin('initial-click',bx,by,bs,first,19);
  lab(318,752,L('Click inside the eyespot','点击前翅上的眼斑'),'module',false);
});
group('multimask',()=>{
  lab(972,53,L('Three possible masks','三种可能的掩码'),'part',true);
  AF.fork([606,395],[188,405,622].map(y=>[748,y]),679,{sw:3.4,tip:16,color:PEN});
  const names=[L('Eyespot','眼斑'),L('Forewing','前翅'),L('Butterfly','整只蝴蝶')];
  for(let i=0;i<3;i++) {
    const cx=904,cy=202+210*i,s=.716;
    mask('candidate-'+i,cx,cy,s,i);
    pin('same-point-'+i,cx,cy,s,first,11);
    lab(1143,cy-6,names[i],'module',true);
  }
  lab(972,752,L('Each mask includes the click','三个掩码都包含该点'),'module');
});
group('additional-positive',()=>{
  lab(1514,53,L('A second foreground click','再加一个前景点'),'part',true);
  const cx=1514,cy=256,s=1.06;
  insect('two-point-input',cx,cy,s,false);
  pin('retained-click',cx,cy,s,first,15);
  pin('new-click',cx,cy,s,next,15);
  edge(cx,406,cx,493);
  text(cx+28,449,L('Re-decode','重新解码'),'note',500,'black','start');
  mask('two-point-output',cx,606,.738,2);
  lab(cx,752,L('One mask spans both wings','一个掩码覆盖双翅'),'module');
});

AF.checkPaths({nodes:{twoClicks:[1310,102,408,304],singleMask:[1372,493,284,208]},
               edges:[['twoClicks','singleMask']]});
