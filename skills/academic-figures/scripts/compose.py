"""Execute a self-contained SVG recipe in a fresh QuickJS VM. Trusted exporter has no network."""
import csv,json,sys,math,re,base64,hashlib,subprocess,os
from pathlib import Path
from defusedxml import ElementTree as xml
import quickjs
import paper_style
import drawio
from proof import proof
from doctor import node_env
HERE=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check_svg(s):
 root=xml.fromstring(s)
 ids=set()
 for e in root.iter():
  tag=e.tag.split('}')[-1].lower()
  if tag in ('script','foreignobject','set','animate','animatetransform','animatemotion','style','a','object','iframe','link','audio','video','embed'):raise ValueError('No active SVG content or CSS blocks')
  if tag=='image' and e.get('href')!='frame.png':raise ValueError('Use frame() for one local PNG')
  if e.get('id'):
   if e.get('id') in ids:raise ValueError('Duplicate id '+e.get('id')[:50])
   ids.add(e.get('id'))
  for k,v in e.attrib.items():
   key=k.split('}')[-1].lower()
   if key.startswith('on') or (key in ('src','href') and not (v.startswith('#') or v=='frame.png')) or re.search(r'url\(\s*[^#]|@import|javascript:|expression\(|\\',v,re.I):raise ValueError('external or active attribute '+key)
   if re.search(r'\b(NaN|Infinity|undefined)\b',v):raise ValueError('Non-finite or missing attribute '+key)
 return root
def run(src,inp,width,allow=()):
 tables={};sources={}
 style=None
 profile=inp/paper_style.NAME
 if profile.exists() or profile.is_symlink():
  style,sources[profile.name]=paper_style.load_style(profile)
 for p in sorted(inp.glob('*.csv')):
  if p.is_symlink() or p.resolve().parent!=inp.resolve():raise ValueError('bad input')
  with p.open(encoding='utf-8-sig',newline='') as f:
   source=csv.DictReader(f,strict=True)
   keys=source.fieldnames
   if not keys or any(not k.strip() for k in keys) or len(set(keys))!=len(keys):raise ValueError('Missing or duplicate headers: '+p.name)
   tables[p.name]=list(source)
   if any(None in row or None in row.values() for row in tables[p.name]):raise ValueError('Inconsistent row length: '+p.name)
  sources[p.name]=digest(p)
 ctx=quickjs.Context();ctx.set_memory_limit(64*1024**2);ctx.set_time_limit(3);ctx.set_max_stack_size(600000)
 prefix='const tables='+json.dumps(tables,ensure_ascii=False)+';const rows=tables["data.csv"]||[],widthMM='+str(float(width))+';\n'
 prefix+=(HERE/'vector.js').read_text(encoding='utf8')+'\n'
 if style:prefix+=paper_style.inject(style)
 prefix+=(HERE/'plots.js').read_text(encoding='utf8')
 if style or (re.search(r'\bAF\s*[.\[]',src) and not re.search(r'\b(?:const|let|var|class|function)\s+AF\b',src)):prefix+='\n'+(HERE/'structure.js').read_text(encoding='utf8')+'\n'
 if allow:prefix+='\nfunction icon(id,x,y,w,h){used.push([String(id),x,y,w,h]);raw("<!--aficon"+(used.length-1)+"-->")}\n'
 res=json.loads(ctx.eval(prefix+'\n'+src+'\n;result();'))
 W,H=res['W'],res['H']
 if not 0.1<=H/W<=3 or not 50<=width<=400 or not 10<=W<=15000:raise ValueError('Canvas outside range')
 h=round(width*H/W,4)
 s=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{width}mm" height="{h}mm">'+res.pop('svg')+'</svg>'
 check_svg(s)
 if 'href="frame.png"' in s:
  frame=inp/'frame.png'
  if frame.is_symlink() or frame.resolve().parent!=inp.resolve():raise ValueError('bad frame')
  s=s.replace('href="frame.png"','href="data:image/png;base64,'+base64.b64encode(frame.read_bytes()).decode()+'"')
  sources['frame.png']=digest(frame)
 if any(e.get('href')=='frame.png' for e in xml.fromstring(s).iter()):raise ValueError('Use frame() for the approved input')
 if res['used']:
  if not allow or len(res['used'])>80:raise ValueError('asset access denied')
  import library
  for i,(key,x,y,w,hh) in enumerate(res['used']):
   if key not in allow:raise ValueError('lookup first: '+str(key)[:15])
   s=s.replace('<!--aficon'+str(i)+'-->',library.embed(key,x,y,w,hh,'i'+str(i)))
  res['credits']=library.credits(sorted(set(v[0] for v in res['used']),key=int))
 final=xml.fromstring(s)
 ids=[e.attrib['id'] for e in final.iter() if 'id' in e.attrib]
 if len(set(ids))!=len(ids):raise ValueError('Nonunique IDs after attaching icons')
 manifests=[item.get('data-af-paths') for item in final if item.tag.split('}')[-1]=='metadata' and 'data-af-paths' in item.attrib]
 if manifests:
  import path_check
  if len(manifests)!=1:raise ValueError('Declare the critical paths once')
  res['paths']=path_check.check(s,manifests[0])
 if style:res['paper_style']=paper_style.inspect_svg(final,style,sources[profile.name])
 res.update(width_mm=width,height_mm=h,source=sources,recipe_sha256=hashlib.sha256(src.encode()).hexdigest())
 return s,res
def build(src,inp,dest,width,allow=()):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=False)
 (dest/'draw.js').write_bytes(src.encode())
 s,meta=run(src,Path(inp),width,allow)
 if 'data-af-chart=' in s and 'data.csv' not in meta['source']:
  raise ValueError('An experimental chart requires a verified data.csv. No data, no export.')
 svg=dest/'figure.svg';svg.write_text(s,encoding='utf8')
 pdf=dest/'figure.pdf'
 q=subprocess.run(['node',str(HERE/'export.cjs'),str(svg),str(pdf),str(width),str(meta['height_mm'])],env=node_env(),capture_output=True,text=True,encoding='utf8',timeout=50,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 if q.returncode:raise RuntimeError('Export failed: '+(q.stderr or str(q.returncode)).splitlines()[0][:180])
 meta.update(json.loads(q.stdout))
 pr=proof(pdf,dest/'figure',width)
 if pr['pages']!=1 or pr['blank']:raise ValueError('PDF page count or blank')
 meta['outputs']={p.name:digest(p) for p in [pdf,svg,dest/'figure.png']}
 try:
  diagram=drawio.convert(svg,dest/'figure.drawio')
 except (ValueError,OverflowError) as exc:
  # Custom SVG may use effects outside the editable subset. Keep the print exports.
  meta['drawio_error']=str(exc)[:260]
 else:
  meta['outputs'][diagram.name]=digest(diagram)
 (dest/'mapping.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),encoding='utf8')
 summary=dict(min_pt=pr['min_pt'],outside=meta['outside'][:6],text_pairs_to_review=meta['overlap'][:10],mappings=len(meta['links']),assets=meta['used'])
 if 'drawio_error' in meta:summary['drawio_error']=meta['drawio_error']
 else:summary['drawio']=diagram.name
 if 'data-af-chart=' in s:
  import evidence
  summary['evidence']=evidence.check(inp,dest)
 if 'paper_style' in meta:summary['paper_style']=paper_style.brief(meta['paper_style'])
 return summary
if __name__=='__main__':
 summary=build(Path(sys.argv[1]).read_text(encoding='utf8'),sys.argv[2],sys.argv[3],float(sys.argv[4]),set(sys.argv[5:]))
 print(summary)
 if summary.get('paper_style',{}).get('issues'):raise SystemExit('Review paper_style in mapping.json. Draft retained.')
