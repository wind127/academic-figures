// Refine intersecting text rectangles. This is a screen proof in the export
// engine only. Preserve raw alerts even when individual glyphs are disjoint.
module.exports=async function locate() {
 const root=document.querySelector('body>svg'), box=root.getBoundingClientRect();
 const labels=[];
 for(const e of root.querySelectorAll('text')){
   if(e.closest('defs,clipPath,marker,pattern,symbol,mask')) continue;
   const r=e.getBoundingClientRect();
   if(!(r.width&&r.height))continue;
   labels.push({e,r});
 }
 const scale=5, tiles=[], pairs=[], width=1536;
 let x=0,y=0,h=0;
 function tile(t){
   if(t.image)return t.image;
   const {e,r}=t;
   if(e.children.length)return null;
   const left=Math.floor(r.left*scale)-5,top=Math.floor(r.top*scale)-5;
   const w=Math.ceil(r.right*scale)-left+5,v=Math.ceil(r.bottom*scale)-top+5;
   if(w>width||v>500)return null;
   if(x+w>width){y+=h;x=h=0}
   if(y+v>4096)return null;
   const m=e.getScreenCTM();if(!m)return null;
   const n=e.cloneNode(true),s=getComputedStyle(e);
   for(const k of ['font-family','font-size','font-style','font-weight','dominant-baseline','text-anchor','letter-spacing','word-spacing']){
      n.setAttribute(k,s.getPropertyValue(k));
   }
   n.removeAttribute('style');n.setAttribute('fill','black');n.setAttribute('stroke','none');
   n.setAttribute('transform','matrix('+[m.a*scale,m.b*scale,m.c*scale,m.d*scale,m.e*scale+x-left,m.f*scale+y-top].join(' ')+')');
   tiles.push(new XMLSerializer().serializeToString(n));
   t.image={x,y,w,v,left,top};
   x+=w;h=Math.max(h,v);
   return t.image;
 }
 for(let i=0;i<labels.length;i++)for(let j=0;j<i;j++){
   const a=labels[i],b=labels[j],r=a.r,q=b.r;
   if(Math.min(r.right,q.right)-Math.max(r.left,q.left)<=1 ||
      Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top)<=2)continue;
   pairs.push([b,a]);if(pairs.length>=128)return {note:'Too many pairs. Inspect the full proof.'};
   tile(a);tile(b);
 }
 if(!pairs.length)return {pairs:[]};
 const height=Math.max(1,y+h);
 const canvas=document.createElement('canvas');canvas.width=width;canvas.height=height;
 const ctx=canvas.getContext('2d',{willReadFrequently:true});
 const pic=new Image();
 pic.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="'+width+'" height="'+height+'">'+tiles.join('')+'</svg>');
 await pic.decode();ctx.drawImage(pic,0,0);
 const data=ctx.getImageData(0,0,width,height).data;
 function ink(t,i,j){return i>=t.left&&i<t.left+t.w&&j>=t.top&&j<t.top+t.v&&data[4*((t.y+j-t.top)*width+t.x+i-t.left)+3]>=96}
 function check(t,u){
   if(!t||!u)return 'inspect';
   let near=false;
   for(const a of [t,u]){
     let found=false;
     for(let j=a.top;j<a.top+a.v&&!found;j++)for(let i=a.left;i<a.left+a.w;i++)if(ink(a,i,j)){found=true;break}
     if(!found)return 'inspect';
   }
   for(let j=Math.max(t.top,u.top-3);j<Math.min(t.top+t.v,u.top+u.v+3);j++)
    for(let i=Math.max(t.left,u.left-3);i<Math.min(t.left+t.w,u.left+u.w+3);i++){
      if(!ink(t,i,j))continue;
      if(ink(u,i,j))return 'ink-overlap';
      if(!near)for(let b=-3;b<=3&&!near;b++)for(let a=-3;a<=3;a++)
        if(a*a+b*b<=9&&ink(u,i+a,j+b)){near=true;break}
    }
   return near?'near':'box-only';
 }
 const unit=root.viewBox.baseVal.width/box.width;
 const out=pairs.map(([a,b])=>[check(a.image,b.image),a.e.textContent.slice(0,28),b.e.textContent.slice(0,28),
  Math.round((b.r.left+b.r.width/2-box.left)*unit),Math.round((b.r.top+b.r.height/2-box.top)*unit),b.e.closest('g[id]')?.id||'']);
 return {pairs:out.sort((a,b)=>['ink-overlap','near','inspect','box-only'].indexOf(a[0])-['ink-overlap','near','inspect','box-only'].indexOf(b[0]))};
};
