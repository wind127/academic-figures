// Use inside compose.py. Plot already verified records, never infer missing measurements.
const plots = (() => {
  const palette = ['#2776A5','#BD5B12','#007E83','#A93370','#514988'];
  const dashes = ['none','5 3','2 2','7 2 1 2','9 4'];
  const pt = n => n * W * 25.4 / (72 * widthMM);
  // Plot labels have physical sizes. Avoid the method diagram's design-unit thresholds.
  function text(x,y,value,size,weight=400,fill='black',anchor='middle',font='Arial,Microsoft YaHei,sans-serif',role='chart') {
    const numeric=font.startsWith('Times New Roman');
    if(String(value).trim()==='') return;
    const body=numeric?'<tspan data-af-kind="math" font-family="Times New Roman,serif" font-style="normal">'+esc(value)+'</tspan>':esc(value);
    el('text',{x,y,'text-anchor':anchor,'dominant-baseline':'central','font-family':font,
      'font-size':size,'font-weight':weight,fill,'data-af-kind':numeric?'math':'plain',
      'data-af-role':role,'data-af-reverse':fill==='white'?'true':'false'},body);
  }
  function caption(o,f) {
    if(o.caption) text(o.x+o.w/2,o.y+o.h+4.25*f,o.caption,
      pt(result.paperStyle?result.paperStyle.type.panel:9),400,'black','middle',undefined,'panel');
  }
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
    const size=o.font===undefined?(result.paperStyle?result.paperStyle.type.module:8):number(o.font);
    need(size>0,'Nonpositive print size');
    return pt(size);
  }
  function axis(ticks,a,b) {
    need(Array.isArray(ticks) && ticks.length>=2 && ticks.every((t,i)=>Number.isFinite(t)&&(!i||t>ticks[i-1])), 'Ascending numeric ticks required');
    const lo=ticks[0],hi=ticks[ticks.length-1];
    return v=>{need(v>=lo&&v<=hi, 'Value outside declared domain: '+v);return a+(v-lo)/(hi-lo)*(b-a);};
  }
  function marker(i,x,y,c,radius=2.1) {
    const r=pt(radius), sw=pt(.72);
    if(i===0) circle(x,y,r,'white',c,sw);
    if(i===1) path('M'+x+' '+(y-r)+'l'+r+' '+2*r+'h'+(-2*r)+'Z',c,sw,'white');
    if(i===2) rect(x-r,y-r,2*r,2*r,'white',c,sw);
    if(i===3) path('M'+x+' '+(y-r)+'l'+r+' '+r+'l'+(-r)+' '+r+'l'+(-r)+' '+(-r)+'Z',c,sw,'white');
    if(i===4) {line(x-r,y-r,x+r,y+r,c,sw);line(x+r,y-r,x-r,y+r,c,sw);}
  }
  const markers=['circle','triangle','square','diamond','cross'];
  function annotate(fields) {
    const i=elements.length-1;
    elements[i]=elements[i].replace(/>$/,()=>attrs(fields)+'>');
  }
  // Size in print units. Protect complete line segments, whiskers and nested markers.
  function inset(o,f,X,Y,ties) {
    const {x,y,w,h,keys,kind,data}=o, obstacles=[];
    const add=(a,b,c,d,pad)=>obstacles.push([a,b,c,d,pad+pt(1)]);
    for(const k of keys){
      let prev=null;
      for(const row of data.filter(d=>d.series===k)){
        if(missing(row.y)){prev=null;continue;}
        const a=X(number(row.x)),b=Y(number(row.y));
        add(a,b,a,b,pt(2.55+1.55*(ties.get(JSON.stringify([a,b]))-1)));
        if(kind==='interval') add(a,Y(number(row.lo)),a,Y(number(row.hi)),pt(2.4));
        if(kind==='line' && prev) add(...prev,a,b,pt(.5));
        prev=[a,b];
      }
    }
    if(kind==='interval') add(x,Y(0),x+w,Y(0),pt(.4));
    // Conservative advance estimate in em. Final export still needs inspection.
    const em=k=>Array.from(k).reduce((s,c)=>s+(
      /[ilI .,:!|]/.test(c) ? .35 : /[a-z0-9]/.test(c) ? .65 :
      /[A-Z]/.test(c)&&!/[MW]/.test(c) ? .79 : 1.06),0);
    const bw=f*(3.8+Math.max(...keys.map(em))), bh=f*(.4+keys.length*1.38),gap=.68*f;
    const dx=w-2*gap-bw,dy=h-2*gap-bh;
    function blocked(l,t,[a,b,c,d,pad]){
      let lo=0,hi=1;
      for(const [u,v,start,span] of [[a,c,l,bw],[b,d,t,bh]]){
        const min=start-pad,max=start+span+pad;
        if(u===v){if(u<min||u>max)return false;continue;}
        const p=(min-u)/(v-u),q=(max-u)/(v-u);
        lo=Math.max(lo,Math.min(p,q));hi=Math.min(hi,Math.max(p,q));
        if(lo>hi)return false;
      }
      return true;
    }
    if(dx>=0&&dy>=0)for(const [i,j] of [[1,1],[1,0],[0,1],[0,0],[1,.5],[0,.5],[.5,1],[.5,0]]){
      const l=x+gap+i*dx,t=y+gap+j*dy;
      if(obstacles.some(o=>blocked(l,t,o))) continue;
      group(o.id+'-inset',()=>rect(l,t,bw,bh,'white','#555555',pt(.45)));
      return [l+.5*f,t+.89*f];
    }
    throw Error('No clear inset for '+o.id+'. Reserve outer space and pass legend:[x,y] or split panels.');
  }
  function series(o) {
    const f=start(o), {id,data,x,y,w,h,xTicks,yTicks,xLabel,yLabel,kind}=o;
    need(['line','interval','points'].includes(kind),'Unknown series type');
    need([xLabel,yLabel].every(t=>typeof t==='string' && t.trim()),'Provide labels and units'); const keys=names(o.keys);
    need(keys.length<=5 && data.every(d=>keys.includes(d.series)) && keys.every(k=>data.some(d=>d.series===k)),'Check series and legend keys');
    const range=o.xRange||xTicks;
    if(o.xRange){
      need(Array.isArray(range)&&range.length===2,'xRange needs two limits');
      axis(xTicks,x,x+w);
    }
    const X=axis(range,x,x+w),Y=axis(yTicks,y+h,y);
    const tick=(v,format)=>format?format(v):String(v);
    const tickFont=o.tickFont==='times'?'Times New Roman,serif':'Arial,Microsoft YaHei,sans-serif';
    // Nest markers at exact ties. Never jitter coordinates or invent an average.
    const ties=new Map();
    const pointKey=(x,y)=>JSON.stringify([x,y]);
    for(const d of data) if(!missing(d.y)) {
      const k=pointKey(X(number(d.x)),Y(number(d.y)));
      ties.set(k,(ties.get(k)||0)+1);
    }
    const bindings=keys.map(k=>o.roles&&Object.prototype.hasOwnProperty.call(o.roles,k)?o.roles[k]:k);
    if(result.paperStyle) names(bindings);
    group(id,()=>{
      annotate({'data-af-chart':'series','data-af-kind':kind,
        'data-af-axis':JSON.stringify([x,y,w,h,range[0],range[range.length-1],yTicks[0],yTicks[yTicks.length-1]]),
        'data-af-labels':JSON.stringify([xLabel,yLabel])});
      for(const v of yTicks) {
        line(x,Y(v),x+w,Y(v),'#CFD4D7',pt(.38));text(x-.55*f,Y(v),tick(v,o.yFormat),f,400,'black','end',tickFont);
      }
      for(const v of xTicks) {
        line(X(v),y,X(v),y+h,'#E1E3E5',pt(.36));text(X(v),y+h+.92*f,tick(v,o.xFormat),f,400,'black','middle',tickFont);
      }
      if(kind==='interval'){
        need(yTicks[0]<=0 && yTicks[yTicks.length-1]>=0,'Difference chart needs reference zero');
        line(x,Y(0),x+w,Y(0),'#555',pt(.6),'4 3');
      }
      rect(x,y,w,h,'none','#181818',pt(.55));
      if(o.inward){
        const n=pt(2.2),sw=pt(.55);
        for(const v of xTicks){
          line(X(v),y,X(v),y+n,'black',sw);line(X(v),y+h,X(v),y+h-n,'black',sw);
        }
        for(const v of yTicks){
          line(x,Y(v),x+n,Y(v),'black',sw);line(x+w,Y(v),x+w-n,Y(v),'black',sw);
        }
      }
      text(x+w/2,y+h+2.25*f,xLabel,f);
      caption(o,f);
      const u=x-(o.yGap||3.8*f),v=y+h/2;
      group(id+'-axis',()=>text(u,v,yLabel,f),'rotate(-90 '+u+' '+v+')');
      const legend=o.legend==='inside'?inset(o,f,X,Y,ties):o.legend;
      keys.forEach((k,i)=>{
        const key=bindings[i], style=result.paperStyle?AF.role(key):null;
        const part=data.filter(d=>d.series===k), color=style?style.color:palette[i];
        const dash=style?style.dash:dashes[i], shape=style?markers.indexOf(style.marker):i;
        const layer=(name,fn)=>style?AF.entity(key,name,fn):group(name,fn);
        const points=[]; let prev=null, last=-Infinity;
        layer(id+'-s'+i,()=>{
          annotate({'data-af-series':k, 'data-af-marker':markers[shape]});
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
            prev=[px,py];points.push([tag,px,py]);bind(tag,[d.id],value,prev);
          });
          need(points.length,'No observations for '+k);
          for (const [tag,xx,yy] of points) {
            const k=pointKey(xx,yy), n=ties.get(k);
            group(tag,()=>marker(shape,xx,yy,color,2.1+(n-1)*1.55));
            ties.set(k,n-1);
          }
        });
        if(legend) layer(id+'-key'+i,()=>{
          const [lx,ly]=legend,cy=ly+i*1.38*f;
          if(kind==='line')line(lx,cy,lx+2.3*f,cy,color,pt(.85),dash);
          if(kind==='interval')line(lx+1.15*f,cy-f*.55,lx+1.15*f,cy+f*.55,color,pt(.7));
          marker(shape,lx+1.15*f,cy,color);
          text(lx+2.72*f,cy,k,f,400,'black','start');
        });
      });
    });
  }
  function heat(o) {
    const f=start(o), {id,data,x,y,w,h}=o, rs=names(o.rowKeys),cs=names(o.colKeys);
    need(o.unit && o.rowTitle && o.colTitle,'Supply row, column and color meanings');
    const sw=w/cs.length,sh=h/rs.length,seen=new Set();
    const ratio=axis(o.ticks,0,1), tickFont=o.tickFont==='times'?'Times New Roman,serif':'Arial,Microsoft YaHei,sans-serif';
    function ink(t) {
      const a=[255,255,220],b=[45,165,170],c=[13,36,87];
      return 'rgb('+a.map((v,j)=>Math.round(t<=.5?v+2*t*(b[j]-v):b[j]+(2*t-1)*(c[j]-b[j]))).join(',')+')';
    }
    group(id,()=>{
      annotate({'data-af-chart':'heat','data-af-axis':JSON.stringify([x,y,w,h,rs,cs,o.ticks]),
        'data-af-labels':JSON.stringify([o.rowTitle,o.colTitle,o.unit])});
      data.forEach(d=>{
        const i=rs.indexOf(d.row),j=cs.indexOf(d.col),key=i+'-'+j;
        need(i>=0&&j>=0&&!seen.has(key),'Unknown or duplicate cell '+key);seen.add(key);
        const px=x+j*sw,py=y+i*sh,n=missing(d.value)?null:number(d.value), t=n===null?null:ratio(n);
        const cx=px+sw/2,cy=py+sh/2,tag=id+'-c'+key;
        group(tag,()=>{
          rect(px,py,sw,sh,t===null?'#EDEDED':ink(t));
          if(t===null)line(px,py+sh,px+sw,py,'#606060',pt(.55));
          else if(o.labels!==false) text(cx,cy,o.format?o.format(n):String(n),f,400,t>.60?'white':'black','middle',tickFont);
          bind(tag,[d.id],{row:d.row,col:d.col,value:n},[cx,cy]);
        });
      });
      need(seen.size===rs.length*cs.length,'Supply every cell, use NA for missing values');
      rect(x,y,w,h,'none','#222',pt(.52));
      rs.forEach((r,i)=>text(x-.55*f,y+(i+.5)*sh,r,f,400,'black','end'));
      cs.forEach((c,j)=>text(x+(j+.5)*sw,y+h+.9*f,c,f));
      text(x+w/2,y+h+2.3*f,o.colTitle,f);
      caption(o,f);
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
