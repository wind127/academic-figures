const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const [src,dst,w,h]=process.argv.slice(2);
 const b=await chromium.launch({headless:true,executablePath:process.env.AF_CHROME||undefined,args:['--disable-background-networking','--disable-sync','--disable-crash-reporter']});
 try{
 const page=await b.newPage({offline:true,javaScriptEnabled:false,viewport:{width:Math.round(w*96/25.4),height:Math.round(h*96/25.4)}});
 await page.route('**/*',r=>r.abort());
 const svg=fs.readFileSync(src,'utf8');
 const css='@page{size:'+w+'mm '+h+'mm;margin:0}html,body{margin:0;padding:0}body>svg{display:block;print-color-adjust:exact;-webkit-print-color-adjust:exact}';
 await page.setContent('<!doctype html><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src data:; style-src \'unsafe-inline\'"><style>'+css+'</style>'+svg,{waitUntil:'load'});
 const info=await page.evaluate(async()=>{
 await document.fonts.ready;
 const root=document.querySelector('body>svg'),box=root.getBoundingClientRect(),rows=[],outside=[],overlap=[],geometry=[];
 for(const e of root.querySelectorAll('text,rect,circle,path,line,polygon,polyline,image,ellipse')){
  if(e.closest('defs,clipPath,marker,pattern,symbol,mask'))continue;
  const r=e.getBoundingClientRect();if(!(r.width||r.height))continue;
  const item=[e.tagName,e.textContent.slice(0,80),r.left,r.top,r.right,r.bottom,e.closest('g[id]')?.id||''];
  if(r.left<-.4||r.top<-.4||r.bottom>box.bottom+.4||r.right>box.right+.4)outside.push(item);
  if(['rect','line'].includes(e.tagName)){
   const type=e.tagName==='rect'?'rect':r.width<.1?'v':r.height<.1?'h':null;
   if(type && getComputedStyle(e).stroke!=='none') geometry.push([type,...item.slice(2)]);
  }
  if(e.tagName==='text'){
   for(const a of rows)if(Math.min(a[4],r.right)-Math.max(a[2],r.left)>1&&Math.min(a[5],r.bottom)-Math.max(a[3],r.top)>2)overlap.push([a[1],item[1]]);
   rows.push(item)
  }
 }
 return {outside,overlap,rows,geometry,viewport:[box.left,box.top,box.width,box.height]}
 });
 if(info.overlap.length){
   try{ info.ink=await page.evaluate(require('./ink.cjs')) }
   catch{ info.ink={note:'No glyph proof available. Inspect original overlaps.'} }
 }
 await page.pdf({path:dst,preferCSSPageSize:true,printBackground:true,tagged:false});
 console.log(JSON.stringify(info))
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
