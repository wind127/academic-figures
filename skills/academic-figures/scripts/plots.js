// Use inside compose.py. Plot already verified records, never infer missing measurements.
const plots = (() => {
  const palette = ['#2776A5','#BD5B12','#007E83','#A93370','#514988'];
  const dashes = ['none','5 3','2 2','7 2 1 2','9 4'];
  const pt = n => n * W * 25.4 / (72 * widthMM);
  function need(ok, msg) { if (!ok) throw Error(msg); }
  const missing = x => x === 'NA' || x === '';
  function number(x) {
    need(typeof x==='number' || (typeof x==='string' && /^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$/.test(x.trim())), 'Expected decimal, got '+x);
    need(Number.isFinite(+x),'Non-finite number'); return +x;
  }
  function names(a) {
    need(Array.isArray(a) && a.length && a.every(k=>typeof k==='string' && k.trim()) && new Set(a).size===a.length, 'Keys must be unique nonempty strings'); return a;
  }
  function start(o) {
    names([o.id]); need(/^[A-Za-z][\w.-]*$/.test(o.id),'Bad panel ID');
    need([o.x,o.y,o.w,o.h].every(Number.isFinite) && o.w>0 && o.h>0, 'Bad plotting rectangle');
    need(Array.isArray(o.data) && o.data.length,'Empty data'); names(o.data.map(d=>d.id));
    return pt(o.font===undefined?8:number(o.font));
  }
  function axis(ticks,a,b) {
    need(Array.isArray(ticks) && ticks.length>=2 && ticks.every((t,i)=>Number.isFinite(t)&&(!i||t>ticks[i-1])), 'Ascending numeric ticks required');
    const lo=ticks[0],hi=ticks[ticks.length-1];
    return v=>{need(v>=lo&&v<=hi, 'Value outside declared domain: '+v);return a+(v-lo)/(hi-lo)*(b-a);};
  }
  function marker(i,x,y,c) {
    const r=pt(2.1), sw=pt(.72);
    if(i===0) circle(x,y,r,'white',c,sw);
    if(i===1) path('M'+x+' '+(y-r)+'l'+r+' '+2*r+'h'+(-2*r)+'Z',c,sw,'white');
    if(i===2) rect(x-r,y-r,2*r,2*r,'white',c,sw);
    if(i===3) path('M'+x+' '+(y-r)+'l'+r+' '+r+'l'+(-r)+' '+r+'l'+(-r)+' '+(-r)+'Z',c,sw,'white');
    if(i===4) {line(x-r,y-r,x+r,y+r,c,sw);line(x+r,y-r,x-r,y+r,c,sw);}
  }
  function series(o) {
    const f=start(o), {id,data,x,y,w,h,xTicks,yTicks,xLabel,yLabel,kind}=o;
    need(['line','interval','points'].includes(kind),'Unknown series type');
    need(xLabel&&yLabel,'Provide labels and units'); const keys=names(o.keys);
    need(keys.length<=5 && data.every(d=>keys.includes(d.series)) && keys.every(k=>data.some(d=>d.series===k)),'Check series and legend keys');
    const X=axis(xTicks,x,x+w),Y=axis(yTicks,y+h,y);
    const tick=(v,format)=>format?format(v):String(v);
    group(id,()=>{
      for(const v of yTicks) {
        line(x,Y(v),x+w,Y(v),'#CFD4D7',pt(.38));text(x-.55*f,Y(v),tick(v,o.yFormat),f,400,'black','end','Times New Roman,serif');
      }
      for(const v of xTicks) {
        line(X(v),y,X(v),y+h,'#E1E3E5',pt(.36));text(X(v),y+h+.92*f,tick(v,o.xFormat),f,400,'black','middle','Times New Roman,serif');
      }
      if(kind==='interval'){
        need(yTicks[0]<=0 && yTicks[yTicks.length-1]>=0,'Difference chart needs reference zero');
        line(x,Y(0),x+w,Y(0),'#555',pt(.6),'4 3');
      }
      rect(x,y,w,h,'none','#181818',pt(.55));
      text(x+w/2,y+h+2.25*f,xLabel,f);
      const u=x-(o.yGap||3.8*f),v=y+h/2;
      group(id+'-axis',()=>text(u,v,yLabel,f),'rotate(-90 '+u+' '+v+')');
      keys.forEach((k,i)=>{
        const color=palette[i], dash=dashes[i], part=data.filter(d=>d.series===k);
        const points=[]; let prev=null, last=-Infinity;
        group(id+'-s'+i,()=>{
          part.forEach((d,j)=>{
            const a=number(d.x), px=X(a);
            if(kind==='line') need(a>last,'Line series needs strictly increasing x (mark gaps explicitly)'); last=a;
            const tag=id+'-s'+i+'-r'+j;
            if(missing(d.y)) {
              need(kind!=='interval'||[d.lo,d.hi].every(missing),'Missing center with interval');
              bind(tag,[d.id],null,[px,null]);prev=null;return;
            }
            const b=number(d.y),py=Y(b);let value={x:a,y:b};
            if(kind==='interval') {
              const lo=number(d.lo), hi=number(d.hi);
              need(lo<=b&&b<=hi,'Interval must contain estimate'); value.lo=lo;value.hi=hi;
              line(px,Y(lo),px,Y(hi),color,pt(.7));
              for (const t of [lo,hi]) line(px-pt(2),Y(t),px+pt(2),Y(t),color,pt(.7));
            }
            if(kind==='line'&&prev) line(prev[0],prev[1],px,py,color,pt(.85),dash);
            prev=[px,py];points.push(prev);bind(tag,[d.id],value,prev);
          });
          need(points.length,'No observations for '+k);
          for (const p of points) marker(i,p[0],p[1],color);
        });
        if(o.legend) {
          const [lx,ly]=o.legend,cy=ly+i*1.38*f;
          if(kind==='line')line(lx,cy,lx+2.3*f,cy,color,pt(.85),dash);
          if(kind==='interval')line(lx+1.15*f,cy-f*.55,lx+1.15*f,cy+f*.55,color,pt(.7));
          marker(i,lx+1.15*f,cy,color);
          text(lx+2.72*f,cy,k,f,400,'black','start');
        }
      });
    });
  }
  function heat(o) {
    const f=start(o), {id,data,x,y,w,h}=o, rs=names(o.rowKeys),cs=names(o.colKeys);
    need(o.unit && o.rowTitle && o.colTitle,'Supply row, column and color meanings');
    const sw=w/cs.length,sh=h/rs.length,seen=new Set();
    const ratio=axis(o.ticks,0,1);
    function ink(t) {
      const a=[255,255,220],b=[45,165,170],c=[13,36,87];
      return 'rgb('+a.map((v,j)=>Math.round(t<=.5?v+2*t*(b[j]-v):b[j]+(2*t-1)*(c[j]-b[j]))).join(',')+')';
    }
    group(id,()=>{
      data.forEach(d=>{
        const i=rs.indexOf(d.row),j=cs.indexOf(d.col),key=i+'-'+j;
        need(i>=0&&j>=0&&!seen.has(key),'Unknown or duplicate cell '+key);seen.add(key);
        const px=x+j*sw,py=y+i*sh,n=missing(d.value)?null:number(d.value), t=n===null?null:ratio(n);
        const cx=px+sw/2,cy=py+sh/2,tag=id+'-c'+key;
        group(tag,()=>{
          rect(px,py,sw,sh,t===null?'#EDEDED':ink(t));
          if(t===null)line(px,py+sh,px+sw,py,'#606060',pt(.55));
          else if(o.labels!==false) text(cx,cy,o.format?o.format(n):String(n),f,400,t>.60?'white':'black','middle','Times New Roman,serif');
          bind(tag,[d.id],{row:d.row,col:d.col,value:n},[cx,cy]);
        });
      });
      need(seen.size===rs.length*cs.length,'Supply every cell, use NA for missing values');
      rect(x,y,w,h,'none','#222',pt(.52));
      rs.forEach((r,i)=>text(x-.55*f,y+(i+.5)*sh,r,f,400,'black','end'));
      cs.forEach((c,j)=>text(x+(j+.5)*sw,y+h+.9*f,c,f));
      text(x+w/2,y+h+2.3*f,o.colTitle,f);
      text(x-.55*f,y-f,o.rowTitle,f,400,'black','end');
      if (o.colorbar===false) return;
      const sx=x+w+.8*f;
      for(let i=0;i<100;i++)rect(sx,y+h*i/100,.72*f,h/100+(i===99?0:1),ink(1-i/99));
      rect(sx,y,.72*f,h,'none','#222',pt(.45));
      for (const z of o.ticks) text(sx+f,y+h*(1-ratio(z)),String(z),f,400,'black','start');
      text(sx,y-1.2*f,o.unit,f,400,'black','start');
    });
  }
  return {series,heat};
})();
