// Neutral SVG primitives. Units are viewBox units. No DOM or filesystem.
const elements=[], links=[], used=[], groups=[];
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const attrs=o=>Object.keys(o).map(k=>' '+k+'="'+esc(o[k])+'"').join('');
const raw=s=>{elements.push(s)};
const el=(tag,a={},body='')=>raw('<'+tag+attrs(a)+'>'+body+'</'+tag+'>');
function group(id,fn,transform=''){raw('<g id="'+esc(id)+'" transform="'+esc(transform)+'">');groups.push(id);fn();groups.pop();raw('</g>')}
function rect(x,y,w,h,fill='none',stroke='none',sw=1,r=0){el('rect',{x,y,width:w,height:h,fill,stroke,'stroke-width':sw,rx:r})}
function circle(cx,cy,r,fill='none',stroke='black',sw=1){el('circle',{cx,cy,r,fill,stroke,'stroke-width':sw})}
function line(x1,y1,x2,y2,stroke='black',sw=1,dash='none'){el('line',{x1,y1,x2,y2,stroke,'stroke-width':sw,'stroke-dasharray':dash})}
function path(d,stroke='black',sw=1,fill='none',dash='none'){el('path',{d,fill,stroke,'stroke-width':sw,'stroke-dasharray':dash})}
function arrow(x,y,X,Y,color='black',sw=1.5,size=7){
  result.recordRoute('arrow',[[x,y],[X,Y]],size);
  const a=Math.atan2(Y-y,X-x),u=size*Math.cos(a),v=size*Math.sin(a);
  line(x,y,X-.8*u,Y-.8*v,color,sw);
  path('M'+X+','+Y+'l'+(-u-.44*v)+','+(-v+.44*u)+'l'+.88*v+','+(-.88*u)+'Z','none',0,color)
}
function text(x,y,s,size=16,weight=400,fill='black',anchor='middle',font='Arial,Microsoft YaHei,sans-serif'){
 if (text.paper) return text.paper(x,y,s,size,weight,anchor,font);
 el('text',{x,y,'text-anchor':anchor,'dominant-baseline':'central','font-family':font,'font-size':size,'font-weight':weight,fill},esc(s))}
function bind(id,keys,value,xy){links.push({id,keys,value,xy,group:groups.slice()})}
function frame(x,y,w,h){raw('<image href="frame.png" x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" preserveAspectRatio="xMidYMid meet"/>')}
// Preserve logical paths separately from the individual SVG strokes and tips.
// Coordinates are local to the enclosing groups, before their transforms.
result.routes=[];
result.recordRoute=(kind,points,tip,purpose,reason)=>{
  const route={kind,group:groups.slice(),points:points.map(([x,y])=>[x,y]),tip};
  if(purpose)route.purpose=String(purpose);
  if(reason)route.reason=String(reason);
  result.routes.push(route);
};
function result(){return JSON.stringify({W,H,svg:elements.join(''),links,used,routes:result.routes})}
