"""Fail closed on unexplained part changes and any unmasked pixel differences."""
import argparse,json,zipfile,posixpath,hashlib
from defusedxml.ElementTree import fromstring
from pathlib import Path
import numpy as np
from PIL import Image
def compare(a,b,rects):
 im=np.array(Image.open(a).convert('RGBA'));new=np.array(Image.open(b).convert('RGBA'))
 if im.shape!=new.shape:raise ValueError('dimensions')
 diff=(im!=new).any(axis=2);total=int(diff.sum())
 for x,y,r,d in rects:
  if not(0<=x<r<=im.shape[1] and 0<=y<d<=im.shape[0]):raise ValueError('mask')
  diff[y:d,x:r]=False
 Y,X=np.where(diff)
 return dict(changed=total,protected=len(X),bbox=[int(X.min()),int(Y.min()),int(X.max()+1),int(Y.max()+1)] if len(X) else [])
def parts(p):
 with zipfile.ZipFile(p) as z:
  if len(z.namelist())!=len(set(z.namelist())):raise ValueError('duplicate ZIP part')
  files={n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()}
  edges={};ext=[]
  for n in files:
   if n.endswith('.rels'):
    base,fn=posixpath.split(n);base=posixpath.dirname(base);src=posixpath.join(base,fn[:-5])
    edges[src]={}
    for r in fromstring(z.read(n)):
     dst=r.get('Target')
     if r.get('TargetMode')=='External':ext.append([src,dst]);continue
     target=posixpath.normpath(posixpath.join(base,dst)).lstrip('/')
     if target not in files:raise ValueError('missing '+target)
     edges[src][r.get('Id')]=target
  main='ppt/presentation.xml'
  slides=[edges[main][next(v for k,v in r.attrib.items() if k.endswith('}id'))] for r in fromstring(z.read(main)).findall('./{*}sldIdLst/{*}sldId')]
  return files,slides,edges,ext
def impact(p,q,allowed):
 a,s,g,x=parts(p);b,t,h,y=parts(q)
 if not s or not allowed or any(j<1 or j>len(s) for j in allowed):raise ValueError('Invalid display page')
 changed={k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
 def closure(r,edges):
  todo=[r];seen=set()
  while todo:
   u=todo.pop()
   if u in seen:continue
   seen.add(u);todo+=list(edges.get(u,{}).values())
   base,name=posixpath.split(u);seen.add(posixpath.join(base,'_rels',name+'.rels'))
  return seen
 pages=[j for j,u in enumerate(t,1) if j not in allowed and changed&(closure(u,g)|closure(u,h))]
 return dict(reordered=s!=t,indirect=pages,changed=sorted(changed),extra=sorted(changed-{v for j,v in enumerate(t,1) if j in allowed}),external_changed=x!=y)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('before');p.add_argument('after');p.add_argument('--pages',nargs='+',type=int);p.add_argument('--rect',action='append',nargs=4,type=int,default=[])
 a=p.parse_args()
 if a.pages:
  r=impact(a.before,a.after,a.pages);bad=any(r[k] for k in ('reordered','indirect','extra','external_changed'))
 else:r=compare(a.before,a.after,a.rect);bad=r['protected']
 print(json.dumps(r,ensure_ascii=False));raise SystemExit(1 if bad else 0)
