// Small schematic parts for vector.js. All coordinates are in the caller's viewBox.
const AF = (() => {
  const ink = '#172637', white = '#FFFFFF';
  const sheet = result.paperStyle;
  const roleStyles = new Set(sheet ? Object.values(sheet.roles) : []);
  function role(key) {
    if (!sheet || typeof key!=='string' || !Object.prototype.hasOwnProperty.call(sheet.roles,key))
      throw Error('AF.role: supply paper-style.json and a registered key: '+key);
    return sheet.roles[key];
  }
  // Keep the group (including its ID) in editable output. Bind every occurrence,
  // so the auditor can check the paint actually used by each descendant.
  function entity(key,id,draw) {
    const style=role(key);
    if (typeof id!=='string' || !id || /\s/.test(id) || typeof draw!=='function')
      throw Error('AF.entity: expected a unique group id and callback');
    raw('<g'+attrs({id,'data-af-entity':key})+'>');
    groups.push(id);
    try { return draw(style); }
    finally { groups.pop(); raw('</g>'); }
  }
  // Keep the same symbol in a path, its detail view and its legend.
  // Emit simple editable primitives; the checker reads their actual coordinates.
  function roleMark(key,id,x,y,radius) {
    if (![x,y,radius].every(Number.isFinite) || radius<=0)
      throw Error('AF.roleMark: finite centre and positive radius required');
    return entity(key,id,r=>{
      const a=radius, w=a*.34, c=r.color;
      const i=elements.length-1;
      elements[i]=elements[i].replace(/>$/,' data-af-symbol="mark">');
      if (r.marker==='circle') circle(x,y,a,white,c,w);
      else if (r.marker==='square') rect(x-a,y-a,2*a,2*a,white,c,w);
      else if (r.marker==='cross') {
        line(x-a,y-a,x+a,y+a,c,w);
        line(x+a,y-a,x-a,y+a,c,w);
      } else {
        const vertices=r.marker==='triangle' ? [[x,y-a],[x+a,y+a],[x-a,y+a]]
          : [[x,y-a],[x+a,y],[x,y+a],[x-a,y]];
        path('M'+vertices.map(p=>p.join(' ')).join(' L')+' Z',c,w,white);
      }
    });
  }
  function roleLine(key,id,points,width=3) {
    if (!Array.isArray(points) || points.length<2 || !Number.isFinite(width) || width<=0 ||
        points.some(p=>!Array.isArray(p) || p.length!==2 || !p.every(Number.isFinite)) ||
        points.every(p=>p[0]===points[0][0] && p[1]===points[0][1]))
      throw Error('AF.roleLine: distinct points and a positive width required');
    return entity(key,id,r=>{
      const i=elements.length-1;
      elements[i]=elements[i].replace(/>$/,' data-af-symbol="line">');
      path('M'+points.map(p=>p.join(' ')).join(' L'),r.color,width,'none',r.dash);
    });
  }
  // Paper tint, object fill, outline. Assign meanings in the calling figure.
  const tones = {
    green:  ['#F5F8EE', '#D6EDE3', '#187768'],
    orange: ['#FBE5D6', '#FFDBAE', '#B25719'],
    purple: ['#F8F2FE', '#EAE2F8', '#674D98'],
    blue:   ['#E9F4FC', '#DAEBF9', '#256CA4'],
    red:    ['#FFF3F1', '#FBDDE1', '#A64350'],
    gray:   ['#F7FAFC', '#EDF2F6', '#536D82']
  };
  function paint(t, i = 1) {
    if (roleStyles.has(t)) return i===2?t.color:t.fill;
    if (Object.prototype.hasOwnProperty.call(tones, t)) return tones[t][i];
    if (/^#[0-9a-f]{6}$/i.test(t)) return i === 2 ? ink : t;
    throw Error('AF: unknown fill ' + t);
  }
  function span(w,h) {
    if (!(w > 0 && h > 0)) throw Error('AF: insufficient space');
  }
  // Activate once before drawing. Keep existing recipes reproducible unless opted in.
  // Reference: 341.3 mm source slide placed at 182 mm, rounded to print pt.
  function paper(overrides={}) {
    // A shared example is non-visual and may be attached by the job runner.
    if (elements.some(e=>!e.startsWith('<metadata data-af-example=')) || text.paper)
      throw Error('Call AF.paper() once before drawing');
    const pt={panel:9.6,part:10.13,module:8,note:7.47,system:10.93};
    if (sheet) Object.assign(pt,sheet.type);
    for (const [key,value] of Object.entries(overrides)) {
      if (sheet && value!==pt[key]) throw Error('AF.paper: change shared print sizes in paper-style.json');
      if (!Object.prototype.hasOwnProperty.call(pt,key) || !(Number.isFinite(value) && value>0))
        throw Error('AF.paper: expected a role and print size in pt');
      pt[key]=value;
    }
    const units=W*25.4/(72*widthMM);
    // Numeric sizes from existing component calls are grouped by design tier.
    function tier(size) {
      if (typeof size==='string' && Object.prototype.hasOwnProperty.call(pt,size)) return size;
      if (!(Number.isFinite(size) && size>0)) throw Error('AF.paper: invalid size or role');
      return size>=32?'panel':size>=27?'module':'note';
    }
    const bodyFont='Arial,Microsoft YaHei,sans-serif', formula='Times New Roman,serif';
    function spanOf(run) {
      if (typeof run==='string' || typeof run==='number') run={plain:run};
      const kinds=['plain','math','v','sub','sup'].filter(k=>run!=null && run[k]!=null);
      if (kinds.length!==1) throw Error('Expected plain, math, v, sub or sup');
      const kind=kinds[0], value=run[kind];
      if (!['string','number'].includes(typeof value) || !String(value)) throw Error('Expected nonempty inline text');
      const shifted=kind==='sub'||kind==='sup';
      const italic=kind==='v'||(shifted&&run.italic===true);
      const a={'data-af-kind':kind,'font-family':kind==='plain'?bodyFont:formula,
               'font-style':italic?'italic':'normal'};
      if (shifted) {
        a['font-size']='75%';
        a['baseline-shift']=kind==='sub'?'-46%':'23%';
      }
      return '<tspan'+attrs(a)+'>'+esc(value)+'</tspan>';
    }
    text.paper=(x,y,value,size,weight,anchor,font)=>{
      const role=tier(size), px=pt[role]*units;
      const mixed=Array.isArray(value);
      if (mixed && !value.length) throw Error('Expected at least one inline run');
      const body=mixed?value.map(spanOf).join(''):esc(value);
      el('text',{x,y,'data-af-role':role,'text-anchor':anchor,'dominant-baseline':'central',
         'font-family':!mixed && /Times New Roman/i.test(font)?formula:bodyFont,
         'font-size':px,'font-weight':role==='part'?700:weight,fill:'#000000'},body);
    };
  }
  function label(cx,cy,s,size = 28,bold = false,color = ink) {
    text(cx,cy,s,size,bold ? 700 : 400,color);
  }
  // A branch may own the outline, never the mathematical sign.
  function sum(cx,cy,r,stroke=ink,sw=3) {
    if (!(r>sw && sw>0)) throw Error('AF.sum needs room for a visible sign');
    circle(cx,cy,r,white,stroke,sw);
    const d=r*.57;
    line(cx-d,cy,cx+d,cy,'#000000',sw);
    line(cx,cy-d,cx,cy+d,'#000000',sw);
  }
  function focus(x,y,w,h,color = '#A64350') {
    span(w,h);
    const side = (a,b,c,d) => line(a,b,c,d,color,2.4,'9 6');
    side(x,y,x+w,y); side(x+w,y,x+w,y+h);
    side(x+w,y+h,x,y+h); side(x,y+h,x,y);
  }
  function panel(x,y,w,h,title,tone = 'green') {
    span(w-20,h-74);
    rect(x,y,w,h,paint(tone,0));
    focus(x,y,w,h,ink);
    rect(x+10,y+64,w-20,h-74,white,ink,2,18);
    label(x+w/2,y+32,title,33,true);
  }
  function chip(x,y,w,h,s,tone = 'blue',size = 26) {
    span(w,h);
    rect(x,y,w,h,paint(tone),paint(tone,2),2,5);
    label(x+w/2,y+h/2,s,size,true);
  }
  function slices(x,y,w,h,labels,colors = 'blue',gap = 7) {
    const n = labels.length;
    if (!n || (Array.isArray(colors) && colors.length !== n)) throw Error('AF: check slice count');
    const step = (w+gap)/n;
    labels.forEach((s,i) => chip(x+step*i,y,step-gap,h,s,Array.isArray(colors) ? colors[i] : colors));
  }
  function matrix(x,y,w,h,rows) {
    span(w,h);
    if (!rows.length || !rows[0].length || rows.some(r => !Array.isArray(r) || r.length !== rows[0].length))
      throw Error('AF: rectangular array of fills required');
    const a = w/rows[0].length, b = h/rows.length;
    rows.forEach((r,i) => r.forEach((c,j) => rect(x+j*a,y+i*b,a,b,paint(c))));
    for (let i=1; i<rows.length; i++) line(x,y+i*b,x+w,y+i*b,white,1.5);
    for (let j=1; j<rows[0].length; j++) line(x+j*a,y,x+j*a,y+h,white,1.5);
    rect(x,y,w,h,'none','#364D61',1.8);
  }
  function vec(x,y,w,h,colors) { matrix(x,y,w,h,[colors]); }
  function stack(x,y,w,h,n = 3,tone = 'blue') {
    if (!Number.isInteger(n) || n<1) throw Error('AF: positive layer count required');
    const dx = 10, dy = 8, a = w-dx*(n-1), b = h-dy*(n-1);
    span(a,b);
    for (let i=n-1; i>=0; i--)
      rect(x+dx*i,y+dy*(n-1-i),a,b,paint(tone,i ? 1 : 0),paint(tone,2),2.2,10);
    return {x,y:y+h-b,w:a,h:b};
  }
  function graph(nodes,edges,r = 10) {
    edges.forEach(([u,v,color = '#8BA3B9',dash = 'none']) => {
      if (!nodes[u] || !nodes[v] || u === v) throw Error('AF: check edge endpoints');
      line(nodes[u][0],nodes[u][1],nodes[v][0],nodes[v][1],color,1.9,dash);
    });
    nodes.forEach(([x,y,t = 'blue']) => circle(x,y,r,paint(t),paint(t,2),2.3));
  }
  function net(x,y,w,h,counts,colors = ['blue','purple','green']) {
    if (counts.length < 2 || counts.some(n => !Number.isInteger(n) || n<1) || !colors.length)
      throw Error('AF: check layer sizes and colors');
    const nodes = [], edges = [], max = Math.max(...counts);
    const r = Math.min(10,w/(counts.length*3),h/(max*2.5));
    span(w-2*r,h-2*r);
    const step = (h-2*r)/Math.max(1,max-1);
    counts.forEach((n,i) => {
      const start = nodes.length;
      for (let j=0; j<n; j++) {
        for (let k=start-(counts[i-1] || 0); k<start; k++) edges.push([k,nodes.length]);
        nodes.push([x+r+i*(w-2*r)/(counts.length-1),y+h/2+(j-(n-1)/2)*step,colors[i%colors.length]]);
      }
    });
    graph(nodes,edges,r);
  }
  function route(points,{color = ink,sw = 3,dash = 'none',tip = 14,purpose,reason} = {},kind = 'route') {
    const p = points.filter(([x,y],i) => !i || x!==points[i-1][0] || y!==points[i-1][1]);
    if (p.length<2) throw Error('AF: empty route');
    result.recordRoute(kind,points,tip,purpose,reason);
    for (let i=1; i<p.length; i++) {
      const [x,y] = p[i-1], [u,v] = p[i];
      if (!tip || i<p.length-1) { line(x,y,u,v,color,sw,dash); continue; }
      const len = Math.hypot(u-x,v-y), scale = Math.min(tip,0.8*len)/len;
      const a = (u-x)*scale, b = (v-y)*scale;
      line(x,y,u-.8*a,v-.8*b,color,sw,dash);
      path('M '+u+' '+v+' L '+(u-a-.44*b)+' '+(v-b+.44*a)+' L '+(u-a+.44*b)+' '+(v-b-.44*a)+' Z','none',0,color);
    }
  }
  // Draw a shared trunk only once. Reverse the arrows for fan-in.
  function fork(root,ends,bend,opts = {}) {
    if (ends.length<2) throw Error('AF: fork needs at least two branches');
    const i = opts.vertical ? 0 : 1, point = v => i ? [bend,v] : [v,bend];
    const joint = point(root[i]), slots = [root[i],...ends.map(p => p[i])];
    const plain = {...opts,tip:0};
    if (Math.min(...slots) < Math.max(...slots))
      route([point(Math.min(...slots)),point(Math.max(...slots))],plain,'fork');
    route(opts.merge ? [joint,root] : [root,joint],opts.merge ? opts : plain,'fork');
    ends.forEach(p => route(opts.merge ? [p,point(p[i])] : [point(p[i]),p],opts.merge ? plain : opts,'fork'));
    circle(joint[0],joint[1],4,opts.color || ink,'none',0);
  }
  // Leave a gap in two adjacent panel borders. Keep channel clear of other content.
  function bridge(from,to,opts={}) {
    const [a,b]=from,[c,d]=to;
    if ((a!==c && b!==d) || (a===c && b===d)) throw Error("AF.bridge requires distinct aligned endpoints");
    const gap=opts.gap??23, pad=opts.pad??14, length=Math.abs(c-a)+Math.abs(d-b);
    if (!(gap>0 && pad>=0 && 2*pad<length)) throw Error("AF.bridge needs clear edges and room for its arrow");
    if (a===c) rect(a-gap/2,Math.min(b,d)+pad,gap,length-2*pad,white);
    else rect(Math.min(a,c)+pad,b-gap/2,length-2*pad,gap,white);
    route([from,to],opts);
  }
  function track(lo,hi,n) {
    if (!Number.isInteger(n) || n<1 || !(hi>lo)) throw Error("AF.track requires a positive extent and a count");
    return Array.from({length:n},(_,i)=>lo+(i+.5)*(hi-lo)/n);
  }
  function concat(x,y,w,h,parts) {
    if (!Array.isArray(parts) || parts.length<2 || parts.some(p=>!Array.isArray(p)||!p.length))
      throw Error('AF.concat needs at least two nonempty fill arrays');
    const cells=parts.flat();
    vec(x,y,w,h,cells);
    let index=0;
    for (const part of parts.slice(0,-1)) {
      index+=part.length;
      const u=x+w*index/cells.length;
      line(u,y,u,y+h,ink,2.3);
    }
  }
  // Ports belong to the drawn geometry. Callers can route by identity, even
  // after a row is reordered, without duplicating a second list of centers.
  function ports(x,y,w,h) {
    span(w,h);
    const cx=x+w/2,cy=y+h/2;
    return {x,y,w,h,cx,cy,top:[cx,y],bottom:[cx,y+h],left:[x,cy],right:[x+w,cy]};
  }
  // One monotone flow through objects of unequal size. Work on their shared
  // interval rather than bending at every object's geometric center.
  function spine(nodes,{vertical=false,at,across=false,...opts}={}) {
    if (!Array.isArray(nodes) || nodes.length<2 ||
        nodes.some(n=>!n || ![n.x,n.y,n.w,n.h].every(Number.isFinite) || n.w<=0 || n.h<=0))
      throw Error('AF.spine needs at least two finite, positive boxes');
    const [x,y,w,h]=vertical?['y','x','h','w']:['x','y','w','h'];
    const lo=Math.max(...nodes.map(n=>n[y])),hi=Math.min(...nodes.map(n=>n[y]+n[h]));
    const pos=at??(lo+hi)/2, tip=opts.tip??14, pad=across?(opts.pad??14):0;
    if (!Number.isFinite(pos) || !(lo<pos && pos<hi))
      throw Error('AF.spine: align the boxes to share an interior port');
    const pt=u=>vertical?[pos,u]:[u,pos];
    const joints=nodes.slice(1).map((n,i)=>{
      const a=nodes[i][x]+nodes[i][w],b=n[x];
      if (!(tip>0 && pad>=0 && b-a>Math.max(2*pad,tip*1.25)))
        throw Error('AF.spine: leave a clear gap in reading order');
      return [pt(a),pt(b)];
    });
    for (const [a,b] of joints) {
      if (across) bridge(a,b,opts);
      else route([a,b],opts);
    }
    return joints;
  }

  // Mark the smaller angle between actual rays. Cubic segments of at most
  // 90 degrees stay editable and use the same endpoints as the source drawing.
  function angle(center,from,to,r,{color=ink,sw=3}={}) {
    if (![center,from,to].every(p=>Array.isArray(p) && p.length===2 && p.every(Number.isFinite))
        || ![r,sw].every(v=>Number.isFinite(v) && v>0))
      throw Error('AF.angle needs finite points and positive radius and width');
    const [x,y]=center;
    const direction=([u,v])=>{
      if (Math.hypot(u-x,v-y)<r) throw Error('AF.angle: radius exceeds ray');
      return Math.atan2(v-y,u-x);
    };
    const a=direction(from),d=direction(to)-a;
    const sweep=Math.atan2(Math.sin(d),Math.cos(d));
    if (Math.abs(sweep)<1e-9) throw Error('AF.angle: coincident rays');
    const step=sweep/(Math.abs(sweep)>Math.PI/2?2:1),k=4/3*Math.tan(step/4);
    const point=(t,b=0)=>[x+r*(Math.cos(t)-b*Math.sin(t)),y+r*(Math.sin(t)+b*Math.cos(t))];
    let cmd='M '+point(a).join(' ');
    for (let i=0;i<(step===sweep?1:2);i++) {
      const t=a+i*step,u=t+step;
      cmd+=' C '+[...point(t,k),...point(u,-k),...point(u)].join(' ');
    }
    path(cmd,color,sw,'none');
    return {degrees:Math.abs(sweep)*180/Math.PI,mid:point(a+sweep/2)};
  }

  // Two categorical masks in the same coordinate frame. The two black
  // strokes distinguish removals and additions even on a grayscale proof.
  function delta(x,y,w,h,before,after,{kept='blue',added='green',removed='orange'}={}) {
    const binary=m=>Array.isArray(m) && m.length && m.every(row=>
      Array.isArray(row) && row.length && row.length===m[0].length && row.every(v=>v===0||v===1));
    if (!binary(before) || !binary(after) || before.length!==after.length ||
        before[0].length!==after[0].length || ![x,y,w,h].every(Number.isFinite))
      throw Error('AF.delta requires two aligned rectangular 0/1 masks');
    const dw=w/before[0].length,dh=h/before.length,size=Math.min(dw,dh);
    if (size<16) throw Error('AF.delta: enlarge the cells or show a smaller region');
    const fills=[white,paint(added),paint(removed),paint(kept)];
    const states=['empty','added','removed','kept'];
    return before.map((row,i)=>row.map((v,j)=>{
      const key=2*v+after[i][j],a=ports(x+j*dw,y+i*dh,dw,dh);
      rect(a.x,a.y,dw,dh,fills[key],'#536D82',1.5);
      if (key===1 || key===2) {
        const s=Math.min(size*.25,11);
        line(a.cx-s,a.cy,a.cx+s,a.cy,'#000000',2.4);
        if (key===1) line(a.cx,a.cy-s,a.cx,a.cy+s,'#000000',2.4);
      }
      return {...a,state:states[key]};
    }));
  }

  function panels(x,y,w,h,parts,gap=16) {
    const sum=parts.reduce((n,p)=>n+(p.weight??1),0);
    if (!parts.length || gap<0 || parts.some(p=>!((p.weight??1)>0)))
      throw Error('AF.panels requires positive weights and a nonnegative gap');
    const space=w-gap*(parts.length-1);
    return parts.map(p=>{
      const width=space*(p.weight??1)/sum;
      panel(x,y,width,h,p.title,p.tone);
      const inner=ports(x+10,y+64,width-20,h-74);
      x+=width+gap;
      return inner;
    });
  }
  function lanes(x,y,w,h,items,{size=26,gap=9}={}) {
    const ids=new Set(items.map(p=>p.id));
    if (gap<0 || ids.size!==items.length || items.some(p=>p.id==null || p.id===''))
      throw Error('AF.lanes needs unique nonempty ids');
    const step=w/items.length;
    span(step-gap,h);
    return track(x,x+w,items.length).map((cx,i)=>{
      const {id,label:s,cells,tone='blue'}=items[i];
      const a=ports(cx-(step-gap)/2,y,step-gap,h);
      if (Array.isArray(cells) && cells.length && s==null) vec(a.x,y,a.w,h,cells);
      else if (s!=null && cells==null) chip(a.x,y,a.w,h,s,tone,size);
      else throw Error('AF.lanes needs label or a nonempty cells array');
      return {...a,id};
    });
  }
  function embed(x,y,w,h,rows,opts={}) {
    const {size=26,gapY=size*1.35,op='+'}=opts;
    if (!rows.length || gapY<0) throw Error('AF.embed needs nonempty rows');
    const ids=rows[0].items.map(p=>p.id);
    const height=(h-gapY*(rows.length-1))/rows.length;
    span(w,height);
    return rows.map(({name,items},i)=>{
      if (items.length!==ids.length || items.some((p,j)=>p.id!==ids[j]))
        throw Error('AF.embed requires identical positional ids in all rows');
      const v=y+i*(height+gapY);
      if (name) text(x-12,v+height/2,name,size,700,ink,'end');
      const cells=lanes(x,v,w,height,items,opts);
      if (i && op) cells.forEach(a=>label(a.cx,v-gapY/2,text.paper?[{math:op}]:op,size,true));
      return cells;
    });
  }
  function pick(row,id,to,{side='bottom',via=[],color='#A64350',...opts}={}) {
    const a=row.find(p=>p.id===id);
    if (!a || !['top','bottom','left','right'].includes(side))
      throw Error('AF.pick requires a known id and side');
    rect(a.x-2,a.y-2,a.w+4,a.h+4,'none',color,3.3,4);
    route([a[side],...via,to],{color,...opts});
    return a;
  }
  function link(a,b,opts={}) {
    const vertical=a.cx===b.cx;
    const from=vertical ? (a.cy<b.cy ? a.bottom:a.top) : (a.cx<b.cx ? a.right:a.left);
    const to=vertical ? (a.cy<b.cy ? b.top:b.bottom) : (a.cx<b.cx ? b.left:b.right);
    const axis=vertical?1:0;
    if ((to[axis]-from[axis])*(vertical?b.cy-a.cy:b.cx-a.cx)<=0)
      throw Error('AF.link requires separate objects');
    bridge(from,to,opts);
  }

  // A mask specifies allowed dependencies, never a fabricated score.
  function attention(x,y,w,h,n,{mask='full',query,r=9}={}) {
    const xs=track(x,x+w,n);
    if (!(r>0 && 2*r<w/n && h>2*r) ||
        (query!=null && (!Number.isInteger(query) || query<0 || query>=n)) ||
        !(['full','causal'].includes(mask) || (Array.isArray(mask) && mask.length===n &&
          mask.every(row=>Array.isArray(row) && row.length===n && row.every(v=>v===1||v===0)))))
      throw Error('AF.attention requires space, a valid query and an n by n mask');
    const input=xs.map(u=>[u,y+r]),output=xs.map(u=>[u,y+h-r]);
    const joins=(i,j)=>mask==='full' || (mask==='causal'?j<=i:mask[i][j]);
    const order=xs.map((_,i)=>i).filter(i=>i!==query);
    if (query!=null) order.push(query);
    order.forEach(i=>input.forEach(([u,v],j)=>{
      if (joins(i,j)) line(u,v,...output[i],i===query?'#256CA4':'#A9BFCE',i===query?2.8:1.7);
    }));
    input.forEach(([u,v])=>circle(u,v,r,paint('green'),paint('green',2),2));
    output.forEach(([u,v],i)=>circle(u,v,r,paint('blue',i===query?2:1),paint('blue',2),2));
    return {input,output};
  }
  function layers(x,y,w,h,steps,{repeat=1,tone='blue',size=26,gap=40}={}) {
    if (!Number.isInteger(repeat) || repeat<1 || !steps.length || gap<8)
      throw Error('AF.layers requires operations, positive repeat and space for connectors');
    const front=stack(x,y,w,h,Math.min(3,repeat),tone);
    const pad=13, count=steps.length, header=repeat>1?size*1.5:0;
    const width=(front.w-2*pad-(count-1)*gap)/count, height=front.h-2*pad-header;
    span(width-2*pad,height-2*pad-size*1.25);
    if (repeat>1) label(front.x+front.w/2,front.y+header/2+5,'× '+repeat,size,true);
    return steps.map(({name,draw},i)=>{
      const a=ports(front.x+pad+i*(width+gap),front.y+pad+header,width,height);
      rect(a.x,a.y,width,height,white,paint(tone,2),2.1,10);
      if (i) route([[a.x-gap+1,a.cy],[a.x-2,a.cy]]);
      draw(a.x+pad,a.y+pad,width-2*pad,height-2*pad-size*1.25);
      label(a.cx,a.y+height-pad-size/2,name,size,true);
      return a;
    });
  }
  // Recognizable silhouettes drawn entirely with native-compatible primitives.
  function symbol(kind,x,y,w,h,tone='blue') {
    const a=ports(x,y,w,h), s=Math.min(w,h)/100;
    const edge=paint(tone,2), fill=paint(tone), detail=roleStyles.has(tone)?edge:paint('green',2);
    const p=(u,v)=>[a.cx+(u-50)*s,a.cy+(v-50)*s];
    const box=(u,v,b,d,c=white,stroke=edge,r=5)=>rect(...p(u,v),b*s,d*s,c,stroke,3*s,r*s);
    const dot=(u,v,r,c)=>circle(...p(u,v),r*s,c,'none',0);
    const shape=(d,c='none',stroke=edge)=>path(d.replace(/(\d+),(\d+)/g,(_,u,v)=>p(+u,+v).join(',')),stroke,3*s,c);
    if (kind==='phone') {
      box(21,3,58,94,white,edge,10);
      box(26,15,48,64,fill,'none',3);
      box(40,8,20,3,edge,'none',1);
      dot(50,88,4,edge);
      shape('M31,26 L62,26 L62,43 L42,43 L34,50 L34,43 L31,43 Z',edge,'none');
      [39,47,55].forEach(u=>dot(u,35,1.9,white));
      box(43,54,26,14,detail,'none',4);
    } else if (kind==='server') {
      for (let i=0;i<3;i++) {
        const y0=18+27*i;
        shape('M7,'+y0+' L21,'+(y0-12)+' L93,'+(y0-12)+' L79,'+y0+' Z',fill);
        shape('M79,'+y0+' L93,'+(y0-12)+' L93,'+(y0+10)+' L79,'+(y0+22)+' Z',edge);
        box(7,y0,72,22,white,edge,2);
        for (let k=0;k<3;k++) box(15+7*k,y0+5,3,12,edge,'none',0);
        dot(64,y0+11,4,detail);
      }
    } else if (kind==='document') {
      shape('M17,5 L63,5 L84,26 L84,95 L17,95 Z',white);
      shape('M63,5 L63,26 L84,26 Z',fill);
      box(27,18,22,11,edge,'none',2);
      [46,46,31].forEach((d,i)=>box(27,43+15*i,d,5,edge,'none',1));
    } else if (kind==='database') {
      shape('M10,20 L10,80 C10,100 90,100 90,80 L90,20 Z',fill);
      el('ellipse',{cx:a.cx,cy:p(50,20)[1],rx:40*s,ry:14*s,fill:white,stroke:edge,'stroke-width':3*s});
      shape('M10,40 C10,60 90,60 90,40 M10,60 C10,80 90,80 90,60');
    } else if (kind==='person') {
      circle(...p(50,27),21*s,fill,edge,3*s);
      shape('M8,93 Q8,56 50,56 Q92,56 92,93 Z',edge);
      shape('M38,56 L50,75 L62,56 Z',white,'none');
    } else if (kind==='record') {
      box(3,21,94,58);
      box(10,28,20,44,edge,'none',2);
      [36,48,60].forEach((v,i)=>box(39,v,i===2?30:48,5,i===2?detail:edge,'none',1));
    } else if (kind==='image') {
      box(4,14,92,72,fill);
      dot(67,34,9,white);
      shape('M10,80 L37,43 L56,65 L70,50 L90,80 Z',edge,'none');
    } else throw Error('AF.symbol: unsupported kind '+kind);
    return a;
  }
  // Write only declarative geometry and example conditions. No visible objects.
  const exampleKeys = new Set();
  let pathsDeclared = false;
  function checkPaths(spec) {
    if (pathsDeclared || !spec || !spec.nodes || !Array.isArray(spec.edges) || !spec.edges.length)
      throw Error("AF.checkPaths: declare {nodes,edges} once, with at least one edge");
    el("metadata", {"data-af-paths": JSON.stringify(spec)});
    pathsDeclared = true;
  }
  function example(key, fields) {
    const atom = v => Number.isFinite(v) || typeof v === "boolean" ||
                      (typeof v === "string" && v.length > 0 && v.length <= 48);
    if (typeof key !== "string" || !key.trim() || key.length > 48 || exampleKeys.has(key) ||
        !fields || Array.isArray(fields) || typeof fields !== "object" ||
        !Object.keys(fields).length || Object.keys(fields).length > 24 ||
        !Object.entries(fields).every(([k,v]) => k.trim() && k.length <= 48 && atom(v)))
      throw Error("AF.example: use a unique short key and simple named scalar fields");
    const copy = Object.freeze({...fields});
    exampleKeys.add(key);
    el("metadata", {"data-af-example": JSON.stringify([key, copy])});
    return copy;
  }
  return {paper,checkPaths,example,role,entity,roleMark,roleLine,panel,label,sum,chip,slices,vec,matrix,stack,graph,net,focus,route,fork,bridge,track,concat,
          ports,spine,angle,delta,panels,lanes,embed,pick,link,attention,layers,symbol};
})();
