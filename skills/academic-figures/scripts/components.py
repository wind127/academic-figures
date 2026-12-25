"""Data-bound SVG fragments for explanatory diagrams. No data defaults.
Coordinates are SVG user units. IDs start with a letter. Use compose() to
make a complete document. In all cases render and inspect at target width.
"""
from __future__ import annotations
from collections import defaultdict
from html import escape
import json
import math
import re
import xml.etree.ElementTree as ET

INK = '#253F4C'
LIGHT = ('#E5F2FD','#FFF0D9','#E2F2EC','#F2EAF8')
DARK = ('#295D89','#935520','#216956','#76509B')

def check(ok, message):
    if not ok:raise ValueError(message)

def number(x):
    check(isinstance(x,(int,float)) and math.isfinite(x),'finite numbers required')
    return format(x,'.12g')

def style(value):
    check(re.fullmatch(r'#[0-9a-fA-F]{6}',value),'use #RRGGBB')
    return value

def tag(name, content='', **attrs):
    fields=[]
    for k,v in attrs.items():
        if v is None:continue
        val=number(v) if isinstance(v,(int,float)) else str(v)
        fields.append(k.replace('_','-')+'="'+escape(val,quote=True)+'"')
    return '<'+name+' '+' '.join(fields)+'>'+content+'</'+name+'>'

def group(id, kind, children, **bind):
    check(re.fullmatch('[A-Za-z][-_a-zA-Z0-9]*',id),'invalid group id')
    fields={'data_'+k:json.dumps(v,ensure_ascii=False,allow_nan=False,separators=(',',':')) for k,v in bind.items()}
    return tag('g',''.join(children),id=id,data_kind=kind,**fields)

def label(text,x,y,size,ink='#111111',anchor='middle'):
    return tag('text',escape(str(text)),x=x,y=y+.33*size,font_size=size,fill=style(ink),
               font_family='Arial, Microsoft YaHei, Noto Sans CJK SC, sans-serif',text_anchor=anchor)

def box(x,y,w,h,fill='#FFFFFF',line=INK,rx=0):
    return tag('rect',x=x,y=y,width=w,height=h,fill=style(fill),stroke=style(line),stroke_width=1,rx=rx)

def text_size(text):
    return sum(1 if ord(c)>255 else .60 for c in str(text))

def compose(width,height,*parts,width_mm=None):
    """Wrap trusted fragments, rejecting duplicate IDs and orphan references."""
    check(width>0 and height>0 and (width_mm is None or width_mm>0),'canvas dimensions must be positive')
    w=width if width_mm is None else number(width_mm)+'mm'
    h=height if width_mm is None else number(width_mm*height/width)+'mm'
    result=tag('svg',''.join(parts),xmlns='http://www.w3.org/2000/svg',width=w,height=h,
               viewBox=f'0 0 {number(width)} {number(height)}')
    tree=ET.fromstring(result)
    ids=[e.get('id') for e in tree.iter() if 'id' in e.attrib]
    check(len(ids)==len(set(ids)),'duplicate object IDs; use distinct instance keys')
    for e in tree.iter():
        for k,v in e.attrib.items():
            if k.split('}')[-1]=='href':check(v.startswith('#') and v[1:] in ids,'unresolved href')
            for t in re.findall(r'url\(#([^)]+)\)',v):check(t in ids,'missing paint or marker')
    return result

def matrix(id, rows, x=0, y=0, cell=30, *, highlight=(), font=12, color=LIGHT[0], fmt=str):
    """Named cells bound to a rectangular array. Indices are zero-based."""
    rows=[list(row) for row in rows]
    check(rows and rows[0] and all(len(r)==len(rows[0]) for r in rows),'rectangular matrix required')
    check(font>0 and cell>font+4,'cell too small')
    points=set(tuple(p) for p in highlight)
    check(all(0<=i<len(rows) and 0<=j<len(rows[0]) for i,j in points),'highlight out of bounds')
    output=[]
    for i,row in enumerate(rows):
        cells=[]
        for j,v in enumerate(row):
            a,b=x+cell*j,y+cell*i
            text='—' if v is None else fmt(v)
            check(text_size(text)*font<=cell-3,'increase cell or provide explicit numeric format')
            active=(i,j) in points
            cells.append(group(f'{id}-{i}-{j}','cell',[
                box(a,b,cell,cell,color if active else '#FFFFFF'),
                label(text,a+cell/2,b+cell/2,font)],row=i,column=j,value=v,selected=active))
        output.append(group(f'{id}-r{i}','row',cells,index=i))
    return group(id,'matrix',output,shape=[len(rows),len(rows[0])],ports={'in':[x,y+cell*len(rows)/2],'out':[x+len(rows[0])*cell,y+cell*len(rows)/2]})

def intervals(id, labels, spans, x=0, y=0, cell=34, *, row=30, font=12):
    """Equal-width ordered items, then (lane, start, stop, label) spans, half-open.
    An overlap must have its own lane. Empty boundaries are not valid spans.
    """
    check(len(labels)>0 and cell>0 and row>font+6 and font>0,'invalid sequence dimensions')
    out=[];used=defaultdict(set)
    for i,s in enumerate(labels):
        check(text_size(s)*font<=cell-4,'increase cell')
        left=x+i*cell
        out.append(group(f'{id}-i{i}','item',[box(left,y,cell,row),label(s,left+cell/2,y+row/2,font)],index=i,value=s))
    for j,(lane,start,stop,s) in enumerate(spans):
        check(all(isinstance(i,int) for i in (lane,start,stop)) and 0<=start<stop<=len(labels) and lane>=0,'span bounds')
        check(not used[lane].intersection(range(start,stop)),'overlap in one lane')
        used[lane].update(range(start,stop))
        a,b,w=x+start*cell,y+(lane+1)*(row+4),(stop-start)*cell
        check(text_size(s)*font<=w-6,'increase span width')
        out.append(group(f'{id}-s{j}','span',[box(a,b,w,row,LIGHT[lane%4],DARK[lane%4]),
                    label(s,a+w/2,b+row/2,font)],lane=lane,bounds=[start,stop],value=s))
    return group(id,'intervals',out,unit='ordered item',bounds='[start,stop)',item_count=len(labels))

def graph(id, nodes, edges, *, radius=14, font=13, legend=None):
    """Circular labelled nodes, directed edges grouped by relationship.
    nodes = {key: (cx,cy,label)}. edges = [(source,target,relationship),...].
    legend = (left,top) or None. In-loop and reverse edges get their own paths.
    """
    check(nodes and radius>=font*.62 and font>0,'node dimensions')
    kinds=list(dict.fromkeys(e[2] for e in edges))
    check(len(kinds)<=4,'define additional independent line codes')
    items=list(nodes)
    for i,n in enumerate(items):
        x,y,t=nodes[n]
        check(text_size(t)*font<=radius*1.72,'label wider than node')
        for m in items[:i]:
            a,b,_=nodes[m]
            check(math.hypot(a-x,b-y)>=2*radius+14,'nodes overlap or leave no space for arrow')
    paths=defaultdict(list)
    for j,(src,dst,rel) in enumerate(edges):
        check(src in nodes and dst in nodes and rel,'unresolved relation')
        paths[frozenset((src,dst))].append((j,src,dst,rel))
    def stroke(d,theta,end,rel):
        k=kinds.index(rel)
        tipx,tipy=end
        u,v=math.cos(theta),math.sin(theta)
        pa=tag('path',d=d,stroke=DARK[k],stroke_width=1.7,stroke_dasharray=(None,'7 4','2 3','8 3 2 3')[k],fill='none')
        pts=[(tipx,tipy),(tipx-8*u+3*v,tipy-8*v-3*u),(tipx-8*u-3*v,tipy-8*v+3*u)]
        return pa+tag('polygon',points=' '.join(number(x)+','+number(y) for x,y in pts),fill=DARK[k])
    out=[]
    for bundle in paths.values():
        for p,(j,src,dst,rel) in enumerate(bundle):
            x,y,_=nodes[src];a,b,_=nodes[dst]
            if src==dst:
                reach=radius*(2.1+p)
                f=radius/math.sqrt(2)
                tip=(x+f,y-f)
                d=f'M{x-f},{y-f} C{x-reach},{y-1.6*reach} {x+reach},{y-1.6*reach} {tip[0]},{tip[1]}'
                phi=math.atan2(1.6*reach-f,f-reach)
            else:
                ux,uy=a-x,b-y
                dist=math.hypot(ux,uy)
                side=1 if items.index(src)<items.index(dst) else -1
                offset=side*(p-(len(bundle)-1)/2)*max(radius*2,34)
                cx,cy=(x+a)/2-uy*offset/dist,(y+b)/2+ux*offset/dist
                alpha,phi=math.atan2(cy-y,cx-x),math.atan2(b-cy,a-cx)
                start=x+radius*math.cos(alpha),y+radius*math.sin(alpha)
                tip=a-radius*math.cos(phi),b-radius*math.sin(phi)
                d=f'M{start[0]},{start[1]} Q{cx},{cy} {tip[0]},{tip[1]}'
            out.append(group(f'{id}-e{j}','edge',[stroke(d,phi,tip,rel)],source=src,target=dst,relation=rel))
    for i,(k,(x,y,t)) in enumerate(nodes.items()):
        out.append(group(f'{id}-n{i}','node',[tag('circle',cx=x,cy=y,r=radius,stroke=INK,stroke_width=1.4,
                         fill='#FFFFFF'),label(t,x,y,font)],key=k,center=[x,y],value=t))
    if legend:
        x,y=legend
        for k,t in enumerate(kinds):
            a=y+k*(font+8)
            out.append(group(f'{id}-legend{k}','legend',[stroke(f'M{x},{a} H{x+40}',0,(x+40,a),t),
                        label(t,x+48,a,font,anchor='start')],relation=t))
    return group(id,'graph',out,relations=kinds,radius=radius)

def mix(id, labels, values, weights, x=0, y=0, *, cell=62, row=30, font=13, normalized=True, fmt=str):
    """Show individual products, their signed values and a linked sum.
    Pass normalized=False for unnormalised linear combinations. fmt affects labels only.
    """
    check(len(labels)==len(values)==len(weights)>0,'unaligned contributions')
    check(all(map(math.isfinite, [*values,*weights])),'non-finite number')
    check(not normalized or (min(weights)>=0 and math.isclose(math.fsum(weights),1,abs_tol=1e-10,rel_tol=0)),'invalid normalized weights')
    products=[v*w for v,w in zip(values,weights)]
    total=math.fsum(products)
    check(row>font+6 and cell>font*2 and font>0,'increase spacing')
    out=[]
    def text(s,c,r):
        check(text_size(s)*font<=cell-4,'increase column width or provide fmt')
        return label(s,x+(c+.5)*cell,y+(r+.5)*row,font)
    for j,(n,v,w,p) in enumerate(zip(labels,values,weights,products)):
        children=[box(x,y+j*row,cell,row,LIGHT[j%4]),text(n,0,j),text(fmt(v),1,j),text('×',2,j),text(fmt(w),3,j),text('=',4,j),
                  box(x+cell*5,y+j*row,cell,row,LIGHT[j%4]),text(fmt(p),5,j)]
        out.append(group(f'{id}-term{j}','term',children,key=n,value=v,weight=w,product=p))
    n=len(labels)
    out.append(group(id+'-sum','sum',[text('Σ',4,n),box(x+cell*5,y+n*row,cell,row),text(fmt(total),5,n)],value=total))
    return group(id,'linear-combination',out,normalized=normalized,total=total)
