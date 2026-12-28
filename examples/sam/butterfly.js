// Original vector specimen. The same contours define all mask overlays.
// The click coordinates are relative to the thorax, in illustration units.
const ink='#152E40',dark='#102A40',WHT='#FFFFFF', PEN='#284153';
const round2=x=>Math.round(x*100)/100;
const L=(en,zh)=>chinese?zh:en;
const lab=(x,y,v,s='module',b=false)=>AF.label(x,y,v,s,b);
const edge=(x,y,a,b,o={})=>AF.route([[x,y],[a,b]],{sw:3.3,tip:15,color:PEN,...o});
const dot=(x,y,r,c)=>circle(x,y,r,c,'none',0);
const first=[sharedExample.eyeX,sharedExample.eyeY];
const next=[sharedExample.secondX,sharedExample.secondY];
const fore='M 4 7 C 14 -32 35 -76 78 -108 C 106 -128 156 -151 183 -143 C 204 -134 184 -91 175 -74 C 166 -57 171 -47 159 -34 C 151 -24 156 -14 144 -7 C 130 1 129 11 111 13 C 74 15 35 10 4 7 Z';
const hind='M 6 -4 C 58 -21 112 -18 128 -2 C 152 14 162 32 149 45 C 150 58 144 69 129 72 C 128 87 114 94 101 93 C 95 111 77 104 70 110 C 57 129 46 130 45 122 C 49 110 48 104 43 105 C 28 106 21 95 21 84 C 3 72 4 29 6 -4 Z';
const abdomen='M -4 -26 C -18 -14 -12 7 -6 26 C -8 47 -5 72 0 81 C 6 70 8 44 6 26 C 12 11 17 -10 4 -26 Z';
const antenna='M 3 -33 C 16 -60 31 -72 40 -83';
function glyph(x,y,s,side=1,angle=0) {
  const co=Math.cos(angle),si=Math.sin(angle);
  function xy(a,b) {return [round2(x+s*(side*a*co-b*si)),round2(y+s*(side*a*si+b*co))];}
  function fill(d,paint,stroke='none',sw=0) {
    const cmd=d.replace(/(-?\d+(?:\.\d+)?) +(-?\d+(?:\.\d+)?)/g,(_,a,b)=>xy(+a,+b).join(' '));
    path(cmd,stroke,sw*s,paint);
  }
  return {fill,spot:(a,b,r,c)=>dot(...xy(a,b),round2(s*r),c),xy};
}
function body(x,y,s,base,detail=false){
  const {fill,spot}=glyph(x,y,s);
  fill(abdomen,base);
  spot(0,-31,9,base);
  for (const k of [-1,1]){
    const t=glyph(x,y,s,k);
    t.fill(antenna,'none',base,3.1);
    t.spot(40,-83,3.4,base);
    if(detail){
      t.spot(5,-33,2.7,'#57A5B0');
      t.fill('M 3 -20 C 9 -12 8 0 4 9 C 4 -4 3 -9 3 -20 Z','#33788A');
      for(let j=0;j<5;j++) t.spot(4,28+8*j,1.55,'#9FD6D9');
    }
  }
}
function insect(key,x,y,s,fine=true){
  group(key,()=>{
    for(const side of [-1,1]) group(key+(side<0?'-left':'-right'),()=>{
      const {fill,spot}=glyph(x,y,s,side);
      fill(hind,dark);
      fill('M 10 3 C 80 -4 127 -1 140 28 C 140 42 129 50 114 54 C 111 66 101 72 89 72 C 82 85 65 86 54 83 C 24 108 11 62 10 3 Z','#0A6988');
      fill('M 12 3 C 76 -6 106 4 126 14 C 102 18 74 13 48 11 C 74 17 114 25 135 31 C 110 44 64 29 21 10 C 35 25 75 37 111 50 C 96 69 49 41 16 12 C 49 51 68 52 88 65 C 64 74 50 65 16 18 C 28 49 49 67 56 77 C 32 86 17 49 12 3 Z','#1BBAB8');
      fill('M 13 9 C 39 27 58 39 86 48 C 67 55 43 38 13 9 Z','#9DE6CE');
      fill('M 64 15 C 90 20 104 22 127 30 C 121 36 87 27 64 15 Z','#85E2DB');
      for (const [a,b,r] of [[138,45,4.7],[120,61,7],[97,79,8.5],[73,91,8],[48,94,5.4],[32,84,3.5]]){
        spot(a,b,r,'#FDB154');if(r>5){spot(a,b,r*.62,'#C74F28');spot(a-1,b,r*.38,dark)}
      }
      if(fine)for (const p of [[145,37],[134,59],[115,76],[101,86],[85,92],[59,103],[32,95],[24,78],[43,84]])spot(...p,2.45,'#FFF5C7');
      fill(fore,dark);
      fill('M 11 1 C 29 -52 73 -99 134 -124 C 122 -108 85 -78 63 -60 C 81 -68 106 -96 150 -110 C 137 -86 125 -59 101 -50 C 79 -41 41 -17 19 -8 C 55 -18 97 -50 137 -54 C 129 -34 98 -23 68 -15 C 60 -13 37 -7 18 -4 C 74 -10 106 -19 134 -27 C 128 -8 109 -2 80 -2 C 58 -1 35 -2 11 1 Z','#197DA3');
      fill('M 10 0 C 29 -42 46 -66 81 -91 C 85 -82 57 -60 38 -33 C 64 -59 82 -82 108 -92 C 88 -59 63 -43 32 -22 C 65 -37 89 -55 116 -59 C 103 -36 52 -19 18 -9 C 57 -12 93 -36 121 -37 C 106 -17 58 -10 18 -5 C 46 -5 78 -13 111 -16 C 99 0 66 1 10 0 Z','#19BCC3');
      fill('M 26 -19 C 57 -41 67 -53 88 -63 C 79 -47 44 -27 26 -19 Z','#9AE8D7');
      fill('M 30 -11 C 65 -24 74 -27 90 -32 C 82 -22 53 -15 30 -11 Z','#A7F2DA');
      fill('M 78 -96 C 101 -112 125 -125 155 -132 C 141 -123 117 -112 96 -100 Z','#459AB4');
      for(const p of [[176,-131,4],[163,-122,6],[151,-115,4.7],[140,-109,3.6],[172,-105,3.6],[165,-91,3.3],[157,-76,4.2],[150,-61,3.5],[144,-45,4.7],[140,-33,3.1],[130,-17,4],[114,-4,3.1]])spot(...p,'#FCF2CF');
      if (fine) {
        fill('M 12 2 C 46 6 78 6 101 2 C 84 9 45 11 12 2 Z','#266080');
        for (const p of [[111,-110],[122,-115],[134,-120],[153,-131],[177,-117],[163,-66],[154,-51],[146,-32],[133,-15],[115,4],[102,5]])spot(...p,1.9,'#6CCFD2');
      }
      const [cx,cy]=first;
      for (const [r,c] of [[25.5,dark],[22,'#FEAD38'],[17,'#FF7025'],[13,dark],[7.8,'#4388BC']]) spot(cx,cy,r,c);
      spot(cx+2,cy-4,4.7,'#F7F8E7');
    });
    body(x,y,s,dark,fine);
  });
}
function clickAt(key,x,y,r) {
  AF.entity('click',key,t=>{
    circle(x,y,r+1,'#FFFFFF','#172637',Math.max(1.5,r*.12));
    dot(x,y,r*.84,t.color);
    line(x-r*.47,y,x+r*.47,y,'#FFFFFF',r*.19);
    line(x,y-r*.47,x,y+r*.47,'#FFFFFF',r*.19);
  });
}
function pin(key,x,y,s,p,r){clickAt(key,x+s*p[0],y+s*p[1],r)}
function outline(x,y,s,color){
  for(const side of [-1,1]) {
    const {fill}=glyph(x,y,s,side);
    fill(hind,color);fill(fore,color);
  }
  body(x,y,s,color);
}
function mask(key,x,y,s,which,context=true,backdrop='#DDE7EC') {
  group(key,()=>{
    if(context && which!==2) outline(x,y,s,backdrop);
    AF.entity('mask',key+'-foreground',r=>{
      if(which===0)dot(x+s*first[0],y+s*first[1],25.5*s,r.color);
      if(which===1)glyph(x,y,s).fill(fore,r.color);
      if(which===2)outline(x,y,s,r.color);
    });
  });
}
