"""Offline vector library. Search by semantic terms; inspect, compose and verify.
Only explicitly approved, self-contained SVG files enter the collection.
Maintenance always produces a separate snapshot. No network or Office automation.
"""
from __future__ import annotations
import argparse
import hashlib
import html
import json
import math
import re
import sys
import unicodedata
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / 'assets'
# Navigation uses the original category numbers, independent of icon IDs and style.
TOPICS = {
    '网络与安全': (1, 2, 4, 8, 17, 23, 25, 55, 80),
    '终端与通用图形': (3, 9, 14, 15, 22, 38, 53, 54),
    '数据与计算': (18, 19, 20, 21, 24, 32, 71, 72, 73, 78, 81),
    '科研仪器与理化': (27, 29, 33, 34, 79),
    '医疗与康复': (28, 56, 57, 58),
    '工业与制造': (26, 44, 45, 46, 47, 48),
    '能源与建筑': (30, 39, 40, 49, 50, 51, 62),
    '交通与航天': (35, 36, 37, 42, 52),
    '地球与环境': (31, 63, 64, 65, 74),
    '农业与生态': (41, 66, 67, 68),
    '教育、商务与服务': (43, 59, 60, 70),
    '媒体与文体': (12, 61, 69, 75, 76, 77),
}
_BY_CATEGORY = {f'{code:02}': title for title, codes in TOPICS.items() for code in codes}

def topic_for(category):
    return _BY_CATEGORY.get(category.partition('_')[0], '其他')

TERMS = {'MIT', 'Apache-2.0', 'CC0 1.0', 'CC BY 4.0', 'Public Domain'}
SVG = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG)
ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
ET.register_namespace('dc','http://purl.org/dc/elements/1.1/')
ET.register_namespace('rdf','http://www.w3.org/1999/02/22-rdf-syntax-ns#')
ET.register_namespace('cc','http://creativecommons.org/ns#')
LINK = re.compile(r'url\(\s*["\']?#([^"\'\s)]+)["\']?\s*\)', re.I)
LOCAL = re.compile(r'[A-Za-z][A-Za-z0-9_-]*')
NO = re.compile(r'商标|品牌|图标原包|公开分发|真实数据|实测|实验结果|(?:^|\s)(?:logo|brand|trademark|experimental results|real data)(?:$|\s)')
def check(ok, message):
    if not ok:
        raise ValueError(message)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def asset(root, ref, kind):
    p = Path(root) / ref
    ext = r'icons/[0-9]{3,9}\.svg' if kind=='icon' else r'licenses/[A-Za-z0-9_.+-]+\.txt'
    check(re.fullmatch(ext, ref) and Path(root).resolve() in p.resolve().parents and not p.is_symlink(),
          'invalid asset path: '+ref)
    return p

def table(root=ROOT):
    return json.loads((Path(root)/'catalog.json').read_text(encoding='utf8'))

def key(i):
    return str(i).zfill(3)

def show(i, root=ROOT):
    found = next((r for r in table(root) if r['id']==key(i)), None)
    check(found is not None, f'inactive or unknown ID: {i}')
    return found

def word(text):
    return ' '.join(re.sub(r'[\s\,·_\-\/，]+',' ',unicodedata.normalize('NFKC',str(text)).casefold()).replace('wi fi','wifi').strip().split())

def search(query, limit=5, *, tier=None, category=None, topic=None, style=None,
           license=None, width_mm=None, scope='per-asset', root=ROOT, rows=None, variants=False):
    """Return concise results with paths relative to assets/. An empty list is a valid answer."""
    q=word(query)
    if scope!='per-asset' or not q or NO.search(q) or limit<1:
        return []
    raw=q
    q=re.sub(r'(?:\s*(?:图标|图示|图形)|(?:^|\s)(?:icon|symbol))$','',q).strip()
    if not q:return []
    ranked=[]
    for r in (rows if rows is not None else table(root)):
        if r['rights']!=scope or r['license'] not in TERMS:continue
        if topic and topic_for(r['category'])!=topic:continue
        if (tier and tier!=r['tier']) or (category and not r['category'].startswith(category)):continue
        if (style and style not in (r['style'],r['look'])) or (license and r['license']!=license):continue
        name=word(r['name'])
        words=[word(t) for t in r['tags']]
        if q.isdecimal():
            if key(q)!=r['id']:continue
            score=1000
        elif raw==name or q==name:score=600
        elif raw in words or q in words:score=550
        elif raw in (topic_for(r['category']),r['category'].partition('_')[2]):score=150
        else:
            pos=[name,*words]
            def has(t):
                if t in pos:return 4
                if t in (word(r['style']),word(r['look'])):return 2
                if re.search(r'[\u4e00-\u9fff]',t):
                    return 3 if len(t)>=2 and any(t in w for w in pos) else 0
                return 2 if any(t in w.split() for w in pos) else 0
            matches=[has(t) for t in q.split()]
            if min(matches)==0:continue
            score=65*min(matches)+sum(matches)
        if width_mm is not None and float(width_mm)<r['inspect_mm']:score-=55
        if r['look']=='线稿':score+=4
        if r['risk']:score-=2
        ranked.append((-score,len(name),int(r['id']),r))
    result=[]
    seen=set()
    for _,_,i,r in sorted(ranked):
        if not variants and r['family'] in seen:continue
        seen.add(r['family'])
        result.append({k:r[k] for k in ('id','name','style','tier','category','role','path','license','risk','inspect_mm')})
        if len(result)>=limit:break
    return result

def inspect_svg(b):
    """Static allow list for the collection's SVG subset. No external DTD or CSS."""
    check(len(b)<=4_000_000, 'asset too large')
    s=b.decode('utf-8-sig')
    check(not re.search(r'<!(?:DOCTYPE|ENTITY)|<\?xml-stylesheet|\x00|(?:file:/|[A-Za-z]:[\\/]\\|/home/|/Users/)',s,re.I),
          'invalid signature or private path')
    tree=ET.fromstring(s, parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
    check(tree.tag=='{'+SVG+'}svg','SVG required')
    vb=[float(x) for x in re.split(r'[,\s]+',tree.get('viewBox','').strip())]
    check(len(vb)==4 and all(map(math.isfinite,vb)) and min(vb[2:])>0, 'invalid viewBox')
    ids=set(); refs=set(); shapes=0
    tags=set('svg g title desc defs path rect ellipse circle polygon polyline line linearGradient radialGradient stop filter feGaussianBlur clipPath pattern text tspan metadata'.split())
    for e in tree.iter():
        if not isinstance(e.tag,str):continue
        tag=e.tag.split('}')[-1]
        if e.tag.startswith('{'+SVG+'}'):
            check(tag in tags,'unsupported SVG element '+tag)
            if tag in ('path','circle','rect','polygon','line','polyline','ellipse'):shapes+=1
        else:
            check(e.tag.startswith(('{http://purl.org/dc/elements/1.1/','{http://www.w3.org/1999/02/22-rdf-syntax-ns#',
                                    '{http://creativecommons.org/ns#','{http://web.resource.org/cc/')), 'foreign namespace '+e.tag)
        for k,v in e.attrib.items():
            k=k.split('}')[-1].lower()
            check(not k.startswith('on') and k not in ('base','src','class'), 'active attribute '+k)
            if k=='id':
                check(v not in ids, 'duplicate id: '+v)
                ids.add(v)
            elif k=='href':
                check(v.startswith('#'),'external href')
                refs.add(v[1:])
            if k in ('style','stroke','fill','filter','clip-path','marker','mask','cursor','color-profile') or 'url' in v.casefold():
                check(not re.search(r'@|\\|/\*|expression\(|url\s*\(',LINK.sub('',v),re.I), 'unsafe CSS reference')
                refs.update(LINK.findall(v))
    check(shapes>0 and not refs-ids, f'empty or dangling references: {refs-ids}')
    return tree

def read(r, root):
    b=asset(root,r['path'],'icon').read_bytes()
    check(digest(b)==r['sha256'],'icon digest mismatch: '+r['id'])
    return b

def embed(i, x, y, width, height, instance, *, ink=None, root=ROOT):
    """Inline in an SVG with a document-unique instance name. Keep normal parent styles."""
    check(LOCAL.fullmatch(instance) and all(map(math.isfinite,(x,y,width,height))) and min(width,height)>0,
          'invalid instance or bounds')
    r=show(i,root)
    tree=inspect_svg(read(r,root))
    prefix='af'+r['id']+'_'+instance+'_'
    changed=0
    if ink:
        check(r['look'] in ('单色','线稿') and re.fullmatch(r'#[a-fA-F0-9]{6}',ink),
              'recolouring is limited to plain solid/line icons and #RRGGBB')
    for e in tree.iter():
        if not isinstance(e.tag,str):continue
        for k,v in list(e.attrib.items()):
            if k=='id':v=prefix+v
            elif k.split('}')[-1]=='href':v='#'+prefix+v[1:]
            elif k in ('aria-labelledby','aria-describedby'):v=' '.join(prefix+a for a in v.split())
            elif ink and k in ('stroke','fill') and v.casefold() in ('#000000','#000','#203442','#315e81','black'):
                changed+=1
                v=ink
            e.set(k,LINK.sub(lambda m:'url(#'+prefix+m.group(1)+')',v))
    check(not ink or changed,'no designated paint slot for this icon')
    tree.set('data-asset',r['id'])
    tree.set('data-instance',instance)
    if ink:
        tree.set('data-ink',ink)
        tree.insert(0,ET.Comment(' Ink changed to '+ink+' '))
    for k,v in zip(('x','y','width','height'),(x,y,width,height)):tree.set(k,str(v))
    tree.set('preserveAspectRatio','xMidYMid meet')
    if 'fill' not in tree.attrib:tree.set('fill','#000000')
    if 'stroke' not in tree.attrib:tree.set('stroke','none')
    return ET.tostring(tree, encoding='unicode')

def credits(ids,root=ROOT,note=''):
    lines=['Artwork sources and changes · academic figures',note]
    files={}
    rows={r['id']:r for r in table(root)}
    for i in dict.fromkeys(map(key,ids)):
        r=rows[i]
        lines.extend(['',f"{i} · {r['name']} · {r['source']}",r['author'],r['url'],r['upstream'],r['origin'],r['evidence'],r['license'],r['change']])
        if r['license']=='CC BY 4.0':lines.append('https://creativecommons.org/licenses/by/4.0/')
        for k,h in r['terms'].items():
            b=asset(root,k,'license').read_bytes()
            check(digest(b)==h,'license digest mismatch')
            files[k]=b.decode('utf-8-sig')
    for k,t in sorted(files.items()):lines.extend(['',k,t])
    return '\n'.join(lines)

def validate(root=ROOT,rows=None,*,page=True):
    root=Path(root)
    rows=table(root) if rows is None else rows
    ids=set(); hashes=set(); terms={}; icons=set(); license_text={}
    for r in rows:
        i=r['id']
        check(re.fullmatch(r'[0-9]{3,9}',i) and i not in ids and i==key(int(i)) and int(i)>0 and i not in ('108','158'),'duplicate or invalid ID '+i)
        check(r['path']=='icons/'+i+'.svg' and r['sha256'] not in hashes,'duplicate asset or mismatched path '+i)
        check(r['license'] in TERMS and r['rights']=='per-asset' and r['terms'] and r['author'] and r['change']
              and r['url'].startswith('https://') and r['review'] and r['source'] and r['name']
              and r['family'] and r['category'] and r['tier'] in ('general','domain') and r['tags']
              and re.fullmatch('[a-f0-9]{64}',r['upstream_hash']), 'unapproved record '+i)
        b=read(r,root)
        inspect_svg(b)
        for k,h in r['terms'].items():
            if k not in terms:
                b=asset(root,k,'license').read_bytes()
                check(len(b)>40 and b.decode('utf8').strip(),'empty license')
                terms[k]=digest(b)
                license_text[k]=b.decode('utf-8-sig').casefold()
            check(h==terms[k],'invalid license digest '+k)
        terms_text=' '.join(license_text[k] for k in r['terms'])
        signature={'MIT':'permission is hereby granted','Apache-2.0':'apache license','CC BY 4.0':'attribution 4.0 international','CC0 1.0':'cc0','Public Domain':'public domain'}
        check(signature[r['license']] in terms_text,'mismatched license family for '+i)
        ids.add(i);hashes.add(r['sha256']);icons.add(r['path'])
    for part,refs in (('licenses',terms),('icons',icons)):
        found={p.relative_to(root).as_posix() for p in (root/part).rglob('*') if p.is_file()}
        check(set(refs)==found,'orphan files or missing entries in '+part)
    for r in rows:check(set(r['near']).issubset(ids),'inactive cross-reference '+r['id'])
    if page:
        check((root/'index.html').read_text(encoding='utf8')==render(rows),'stale offline index')
        check((root/'attribution.txt').read_text(encoding='utf8')==credits(sorted(ids,key=int),root).replace('\r\n','\n'),'stale credits')
    return dict(items=len(ids),licenses=len(terms),scope='per-asset')

def render(rows):
    src=r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'">
<title>Academic Figures · 学术图形</title>
<style>
:root{color-scheme:light;--ink:#172f34;--teal:#10645b;--muted:#536a6b;--line:#d8e0df;--paper:#f7f9f8;--light:#e2f3ed}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:14px/1.6 "Segoe UI","Microsoft YaHei",sans-serif}
input,select,button,a{font:inherit;line-height:1.45;color:inherit}a{color:var(--teal);text-underline-offset:4px}
button,select,a.btn{background:white;border:1px solid #c9d7d5;border-radius:7px;cursor:pointer;padding:8px 13px}button:hover,a.btn:hover{border-color:#3d857c;background:#eaf6f1}
button:disabled{opacity:.37;cursor:default}button:focus-visible,select:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid #6eaea7;outline-offset:2px}
button[aria-pressed=true],button.primary,a.btn.primary{color:#fff;background:var(--teal);border-color:var(--teal)}
header{background:#152f33;color:#fcfffc;display:flex;align-items:center;justify-content:space-between;gap:20px;padding:18px 3.5%}
header a{color:#d5e7e3;font-size:13px}.brand{display:flex;align-items:center;gap:12px;font-size:19px;font-weight:650;letter-spacing:.04em}
.brand svg{color:#a0dec4}.brand small{font:12px/1.1 Consolas,monospace;letter-spacing:.1em;color:#aacbc5;margin-left:8px}
main{width:93%;max-width:1660px;margin:28px auto 58px}
nav,.row,.tools,.pager,.filters{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.search{display:flex;align-items:center;background:white;flex:1;min-width:min(310px,100%);border:1px solid #bbcfc9;border-radius:9px;padding:0 16px;gap:12px}
.search:focus-within{border-color:var(--teal);box-shadow:0 0 0 3px #d4efe4}.search input{min-width:0;width:100%;border:none;background:transparent;padding:11px 0;font-size:16px;outline:none}
kbd{font-size:14px;border:1px solid var(--line);background:#f4f6f5;padding:1px 6px;border-radius:4px;color:var(--muted)}
.filters{margin:13px 0 26px}.filters select{min-width:96px;max-width:100%;padding:8px 12px}
.space{flex:1}#list{display:grid;grid-template-columns:repeat(auto-fill,minmax(165px,1fr));gap:13px}
.card{position:relative;border:1px solid #d6e1de;background:#fff;border-radius:10px;overflow:hidden;transition:box-shadow .12s}
.card:hover,.card:focus-within{box-shadow:0 4px 18px #10473a12;border-color:#58988d}.card.chosen{border-color:var(--teal);box-shadow:0 0 0 1px var(--teal)}
.icon{width:100%;border:0;padding:16px;text-align:left;display:block;background:white;border-radius:0}
.icon:hover{background:#fcfefd}.icon:focus-visible{outline-offset:-3px}
.icon img{width:100%;height:90px;object-fit:contain;display:block;margin:9px 0 20px}
.icon strong,.icon small{display:block;white-space:nowrap;text-overflow:ellipsis;overflow:hidden}
.icon strong{font-size:15px}.icon small{font-size:12px;margin-top:4px}
.num{font:13px/1 Consolas,monospace;letter-spacing:.04em;color:var(--muted)}small,.muted{color:var(--muted)}
.pin{position:absolute;right:9px;top:9px;line-height:1;width:27px;height:27px;padding:0;font-size:19px;border:1px solid var(--line)}
h1,h2,h3,p{margin:0}h1{font-size:20px}h2{font-size:22px;margin:8px 0}h3{font-size:15px;line-height:1.5}
#results{display:flex;align-items:center;justify-content:space-between;margin-bottom:13px;gap:10px}
.pager{justify-content:center;gap:12px 24px;margin-top:23px}
.pager .row{gap:16px;flex-wrap:nowrap}
#jumpForm{display:flex;align-items:stretch;gap:8px}
#pageNumber{width:62px;padding:0 5px;border:1px solid #bbcfc9;border-radius:7px;background:white;text-align:center;font-variant-numeric:tabular-nums}
#pageNumber::placeholder{color:var(--muted)}
#jumpForm button:hover{background:#0b514a}
@media(max-width:480px){.pager{gap:12px}.pager .row{gap:8px}#jumpForm{gap:6px}#pageNumber{width:52px;font-size:16px}#pageNumber::placeholder{font-size:13px}}
@media(max-width:345px){.pager{gap:8px}.pager button{padding-inline:8px}}
#empty{padding:60px 0;text-align:center;color:var(--muted)}[hidden]{display:none!important}
body.gray img{filter:grayscale(1)}
dialog{width:min(920px,94%);max-height:90vh;border:0;padding:24px;border-radius:16px;color:inherit;box-shadow:0 18px 60px #0002}
dialog::backdrop{background:#09242686}
.cols{display:grid;gap:29px;grid-template-columns:.9fr 1.1fr;margin-top:21px}
.view{border:1px solid var(--line);padding:30px 18px;display:grid;place-items:center;min-height:258px;border-radius:9px;background:#fff}
.view img{height:210px;width:100%;object-fit:contain}
dd{margin:0;overflow-wrap:anywhere}dt{color:var(--muted)}dl{display:grid;grid-template-columns:75px 1fr;gap:10px 12px;margin:0}
.path{display:block;overflow-wrap:anywhere;font:13px/1.4 Consolas,monospace;margin:18px 0}
.note{padding:12px 14px;border-left:3px solid #c39859;background:#fff8eb;margin-top:16px;border-radius:4px;font-size:13px;color:#695025}
.btn{text-decoration:none;display:inline-block}#compareGrid{display:flex;flex-wrap:wrap;gap:12px;margin:16px 0}
.choice{flex:1;min-width:min(160px,100%);overflow:hidden}.choice .view{min-height:152px;padding:12px}.choice img{height:140px}.choice p{margin:9px 0}
#tip{position:fixed;bottom:23px;left:50%;transform:translateX(-50%);z-index:4;padding:10px 16px;color:white;background:var(--ink);border-radius:9px}
#width{max-width:100%}.details{font-size:13px;margin-top:12px}.foot{margin-top:20px;border-top:1px solid var(--line);padding-top:16px}
@media(max-width:690px){.brand small,kbd,.space{display:none}header{padding:15px 4%}.brand{font-size:17px}.filters,.tools{gap:7px}.filters select{max-width:49%}.tools .search{flex-basis:100%}main{margin-top:16px}#list{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.icon{padding:12px}.icon img{height:78px}.icon strong{font-size:14px}.cols{grid-template-columns:1fr;gap:16px}dialog{padding:16px}.view{min-height:160px;padding:12px}.view img{height:135px}h1{font-size:18px}.filters{margin-bottom:18px}.filters select,button{font-size:13px;padding:7px 10px}.muted{font-size:12px}}
</style>
</head>
<body>
<header><div class="brand"><svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h10v10H4zM4 26V16l10 10zM21 17v10m-5-5h10"/><circle cx="21" cy="9" r="5"/></g></svg>学术图形库<small>ACADEMIC FIGURES</small></div><a href="attribution.txt">署名与许可</a></header>
<main>
<div class="tools"><label class="search"><svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg><input id="q" type="search" aria-label="搜索素材" autocomplete="off" placeholder="搜索名称、英文别名或编号"><kbd>/</kbd></label>
<button id="gray" aria-pressed="false">灰度预览</button><button id="compare" disabled>并排比较 · 0</button></div>
<div class="filters"><select id="topic" aria-label="主题"><option value="">全部主题</option></select>
<select id="category" aria-label="类别"><option value="">全部类别</option></select>
<select id="look" aria-label="外观"><option value="">全部外观</option></select>
<select id="tier" aria-label="分层"><option value="">通用与领域</option><option value="general">通用</option><option value="domain">领域</option></select>
<select id="license" aria-label="许可"><option value="">全部许可</option></select>
<select id="inspect_mm" aria-label="标注印宽"><option value="">全部标注印宽</option></select>
<button id="reset">重置筛选</button></div>
<div id="results"><h1 id="total" aria-live="polite"></h1><span class="muted" id="slice"></span></div>
<section id="list" aria-label="图标"></section>
<p id="empty" hidden>没有合适的匹配。尝试更明确的对象名称，或根据实际关系独立构造。</p>
<nav class="pager" aria-label="素材分页">
<div class="row"><button id="prev">上一页</button><span id="page" class="num" aria-live="polite"></span><button id="next">下一页</button></div>
<form id="jumpForm"><input id="pageNumber" inputmode="numeric" enterkeyhint="go" autocomplete="off" placeholder="页码" aria-label="跳转页码" aria-describedby="page"><button type="submit" class="primary">跳转</button></form>
</nav>
<p class="foot muted">点击图标查看来源、印宽提醒和下载入口。用「＋」选择最多四项。概念符号仅说明角色，实测图须从数据绘制。对外使用前复核所选素材的权利范围和署名方式。</p>
</main>
<dialog id="modal"><div class="row"><h2 id="title"></h2><span class="space"></span><button id="close" aria-label="关闭">关闭 ×</button></div><div id="body"></div></dialog>
<div id="tip" role="status" hidden></div>
<script>
'use strict';
const rows=/*CATALOG*/[], by=new Map(rows.map(r=>[r.id,r])), $=id=>document.getElementById(id), pins=new Set(), size=32;
let page=1,pages=1,timer;
function el(tag,text,cls){let x=document.createElement(tag);if(text!=null)x.textContent=text;if(cls)x.className=cls;return x}
function button(text,fn,cls){let x=el('button',text,cls);x.onclick=fn;return x}
function image(r){let im=el('img');im.alt=r.name;im.src=r.path;return im}
function link(text,to,cls){let a=el('a',text,cls);a.href=to;return a}
function norm(t){return t.normalize('NFKC').toLowerCase().trim().replace(/[\s,·_\-\/，]+/g,' ').replaceAll('wi fi','wifi')}
function tip(text){$('tip').textContent=text;$('tip').hidden=false;clearTimeout(timer);timer=setTimeout(()=>$('tip').hidden=true,2200)}
const topics=/*TOPICS*/{}, filters=['topic','category','look','tier','license','inspect_mm'];
const field=(r,k)=>k==='topic'?topics[r.category]:String(r[k]);
function choices(k,items){
 const counts=new Map(),select=$(k);
 for(const r of items){const v=field(r,k);counts.set(v,(counts.get(v)||0)+1)}
 select.length=1;
 const values=[...counts.keys()];
 if(k==='category'||k==='inspect_mm')values.sort((a,b)=>parseInt(a)-parseInt(b));
 else if(k!=='topic')values.sort((a,b)=>counts.get(b)-counts.get(a));
 for(const v of values){
  const title=k==='inspect_mm'?v+' mm':v.replace('_',' ');
  select.add(new Option(title+'  ('+counts.get(v)+')',v))
 }
}
for(const k of filters)if(k!=='tier')choices(k,rows);
function subcategories(){
 const topic=$('topic').value;
 choices('category',topic?rows.filter(r=>field(r,'topic')===topic):rows)
}
function match(r,q,raw){
 if(!q)return 1;
 if(/^\d+$/.test(q))return r.id===q.padStart(3,'0')?900:0;
 if(/商标|品牌|图标原包|公开分发|真实数据|实测|实验结果|\b(?:logo|brand|trademark|experimental results|real data)\b/.test(q))return 0;
 let ts=[r.name,...r.tags].map(norm);
 if(ts[0]===q||ts[0]===raw)return 600;
 if(ts.includes(q)||ts.includes(raw))return 550;
 if(raw===topics[r.category]||raw===r.category.split('_').slice(1).join('_'))return 150;
 let scores=q.split(' ').map(t=>ts.includes(t)?4:[r.style,r.look].map(norm).includes(t)?2:
  /[\u4e00-\u9fff]/.test(t)?(t.length>=2&&ts.some(w=>w.includes(t))?3:0):ts.some(w=>w.split(' ').includes(t))?2:0);
 return Math.min(...scores)?Math.min(...scores)*65+scores.reduce((a,b)=>a+b):0
}
function select(id){
 if(pins.has(id))pins.delete(id);else if(pins.size===4){tip('可比较四项，请先取消一项。');return}else pins.add(id);
 let card=$('c'+id);if(card){card.classList.toggle('chosen',pins.has(id));let b=card.lastChild;b.textContent=pins.has(id)?'✓':'＋';b.setAttribute('aria-pressed',String(pins.has(id)))}
 $('compare').disabled=!pins.size;$('compare').textContent='并排比较 · '+pins.size
}
function update(){
 let raw=norm($('q').value),q=raw.replace(/(?:\s*(?:图标|图示|图形)|(?:^|\s)(?:icon|symbol))$/,'').trim();
 let data=rows.filter(r=>filters.every(k=>!$(k).value||$(k).value===field(r,k))).map(r=>[r,raw&&!q?0:match(r,q,raw)]).filter(p=>p[1]>0);
 if(q)data.sort((a,b)=>b[1]-a[1]||a[0].name.length-b[0].name.length)
 let n=data.length;pages=Math.max(1,Math.ceil(n/size));page=Math.max(1,Math.min(pages,page));let first=(page-1)*size;
 $('total').textContent=n+' 枚图形';$('slice').textContent=n?'显示 '+(first+1)+'–'+Math.min(first+size,n):'';$('empty').hidden=!!n;$('page').textContent=page+' / '+pages;
 $('prev').disabled=page===1;$('next').disabled=page===pages;
 $('jumpForm').hidden=pages===1;$('pageNumber').value='';$('tip').hidden=true;
 let list=$('list');list.replaceChildren();
 for(let [r] of data.slice(first,first+size)){
  let yes=pins.has(r.id),card=el('div',null,yes?'card chosen':'card');card.id='c'+r.id;
  let icon=button('',()=>openItem(r),'icon');icon.title=r.name;icon.append(el('span',r.id,'num'),image(r),el('strong',r.name),el('small',r.look+' · '+r.license));
  let pin=button(yes?'✓':'＋',()=>select(r.id),'pin');pin.setAttribute('aria-label','比较 '+r.name);pin.setAttribute('aria-pressed',String(yes));card.append(icon,pin);list.append(card)
 }
}
function modal(title){$('title').textContent=title;$('body').replaceChildren();if(!$('modal').open)$('modal').showModal();$('modal').scrollTop=0}
function openItem(r){
 modal(r.id+'　'+r.name);
 let cols=el('div',null,'cols'),left=el('div'),view=el('div',null,'view'),bar=el('div',null,'row'),path=el('code',r.path,'path');view.append(image(r));
 let local=location.protocol==='file:',get=link(local?'打开 SVG':'下载 SVG',r.path,'btn primary');
 if(local){get.target='_blank';get.rel='noopener noreferrer';get.title='在新标签页打开，可用另存为保存 SVG'}else get.download=r.id+'.svg';
 let copy=button('复制路径',async()=>{
 try{await navigator.clipboard.writeText(r.path);copy.textContent='已复制'}catch(e){let sel=getSelection();sel.removeAllRanges();sel.selectAllChildren(path);copy.textContent='已选中，请手动复制'}
 });
 let choose=button(pins.has(r.id)?'取消选择':'加入比较',()=>{select(r.id);choose.textContent=pins.has(r.id)?'取消选择':pins.size===4?'已满四项':'加入比较'});
 bar.append(get,copy,choose);left.append(view,path,bar);
 let right=el('div'),dl=el('dl');
 function add(k,v){let dd=el('dd');if(typeof v==='string')dd.textContent=v;else dd.append(v);dl.append(el('dt',k),dd)}
 add('主题',topics[r.category]);add('类别',r.category.replace('_',' ')+' · '+r.style);add('检索词',r.tags.filter(t=>norm(t)!==norm(r.name)).join(' / '));add('用途',r.role);
 if(r.screen)add('屏幕区域','按 SVG 原始坐标，左上角 ('+r.screen.slice(0,2).join(', ')+')，宽 × 高 '+r.screen.slice(2).join(' × '));
 add('署名',r.author);let source=link(r.source+' ↗',r.url);source.target='_blank';source.rel='noreferrer noopener';add('原始来源',source);
 let legal=el('div',r.license+' ');for(let t of Object.keys(r.terms))legal.append(link(t.split('/').pop(),t),document.createTextNode(' '));add('许可文件',legal);
 add('变更',r.change);add('试插记录',r.history||'新件另查');right.append(dl,el('p','小于 '+r.inspect_mm+' mm 建议放大核对。'+(r.risk||'复核灰度、细节和实际导出。'),'note'));
 if(r.near.length){let near=el('p','近似外观　','details');r.near.forEach(id=>near.append(button(id,()=>openItem(by.get(id)))));right.append(near)}
 cols.append(left,right);$('body').append(cols)
}
function compare(){
 modal('同宽比较');let row=el('div',null,'row'),slide=el('input'),value=el('span','原尺寸预览');slide.type='range';slide.min=4;slide.max=32;slide.value=16;slide.id='width';slide.setAttribute('aria-label','标称宽度');
 row.append(el('span','标称宽度'),slide,value);let grid=el('div');grid.id='compareGrid';for(let id of pins){
 let r=by.get(id),div=el('div',null,'choice'),v=el('div',null,'view');v.append(image(r));div.append(v,el('p',id+' · '+r.name),el('p',r.style,'muted'),button('查看详情',()=>openItem(r)));grid.append(div)}
 slide.oninput=()=>{value.textContent=slide.value+' mm';grid.querySelectorAll('img').forEach(i=>{i.style.width=i.style.height=slide.value+'mm'})};
 $('body').append(row,grid,el('p','按浏览器 CSS 尺寸预览，以同样的正方形画框容纳完整图形。实际纸样须单独确认。','muted'),button('清空选择',()=>{for(let i of [...pins])select(i);$('modal').close()}));
 slide.oninput()
}
$('compare').onclick=compare;$('close').onclick=()=>$('modal').close();
$('gray').onclick=()=>{$('gray').setAttribute('aria-pressed',String(document.body.classList.toggle('gray')))};
for(let k of ['q',...filters])$(k).oninput=()=>{if(k==='topic')subcategories();page=1;update()};
$('reset').onclick=()=>{for(let k of ['q',...filters])$(k).value='';subcategories();page=1;update()};
function goToPage(target){page=target;update();window.scrollTo(0,0)}
$('prev').onclick=()=>goToPage(page-1);
$('next').onclick=()=>goToPage(page+1);
$('pageNumber').oninput=()=>{$('tip').hidden=true};
$('jumpForm').onsubmit=e=>{
 e.preventDefault();
 const input=$('pageNumber'),text=input.value.normalize('NFKC').trim(),target=Number(text);
 if(!/^\d+$/.test(text)||target<1||target>pages){
  tip('请输入 1 到 '+pages+' 之间的整数页码');input.focus();input.select();return
 }
 input.blur();goToPage(target)
};
document.addEventListener('keydown',e=>{if(e.key==='/'&&!$('modal').open&&e.target.tagName!=='INPUT'){e.preventDefault();$('q').focus()}});
update();
if(by.has(location.hash.slice(1)))openItem(by.get(location.hash.slice(1)))
</script>
</body></html>'''
    payload=json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    topics={r['category']:topic_for(r['category']) for r in rows}
    return src.replace('/*TOPICS*/{}',json.dumps(topics)).replace('/*CATALOG*/[]',payload)

def write(p,s):
    p.write_bytes(s.encode('utf8'))

def rebuild(root,rows):
    validate(root,rows,page=False)
    write(root/'catalog.json',json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n')
    write(root/'index.html',render(rows))
    write(root/'attribution.txt',credits(sorted((r['id'] for r in rows),key=int),root).replace('\r\n','\n'))

def snapshot(root,out,add=None,withdraw=(),reason=''):
    """Issue a fresh review snapshot. Never mutate or replace the source version."""
    root=Path(root).resolve(); out=Path(out).resolve()
    check(not out.exists() and root not in out.parents,'choose a fresh sibling directory')
    validate(root)
    cut=set(map(key,withdraw)); existing=table(root)
    prev=json.loads((root/'changes.json').read_text(encoding='utf8')) if (root/'changes.json').exists() else {}
    retired=set(prev.get('retired',[]))|cut
    check(cut.issubset(r['id'] for r in existing) and (not cut or reason.strip()),'invalid withdrawal')
    stage=Path(add).resolve() if add else None
    incoming=table(stage) if stage else []
    check(all(int(r['id'])>630 and r['id'] not in retired for r in incoming),'retired or historic ID')
    if incoming:
        validate(stage,incoming,page=False)
        for r in incoming:
            check(all(r.get('approval',{}).get(k) for k in ('authority','source','semantic','rights','dual','print','duplicates')),
                  'manual checks and evidence references required')
    remaining=[r for r in existing if r['id'] not in cut]
    rows=sorted(remaining+incoming,key=lambda r:int(r['id']))
    check(len({r['id'] for r in rows})==len(rows) and len({r['sha256'] for r in rows})==len(rows),'duplicate ID or digest')
    files={}
    for src,records in ((root,remaining),(stage,incoming)):
        for r in records:
            r['near']=[n for n in r['near'] if n not in cut]
            for ref in (r['path'],*r['terms']):
                p=asset(src,ref,'icon' if ref==r['path'] else 'license')
                check(ref not in files or files[ref].read_bytes()==p.read_bytes(),'license filename collision')
                files[ref]=p
    out.mkdir(parents=True)
    for ref,p in files.items():
        d=out/ref
        d.parent.mkdir(exist_ok=True)
        d.write_bytes(p.read_bytes())
    rebuild(out,rows)
    receipt=validate(out)
    changes=dict(parent=digest((root/'catalog.json').read_bytes()),current=digest((out/'catalog.json').read_bytes()),
                 added=[r['id'] for r in incoming],withdrawn=sorted(cut,key=int),reason=reason,retired=sorted(retired,key=int))
    write(out/'changes.json',json.dumps(changes,ensure_ascii=False,indent=2))
    return {**receipt,**changes}

def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path,default=ROOT)
    cmds=p.add_subparsers(dest='action',required=True)
    s=cmds.add_parser('search');s.add_argument('query');s.add_argument('--limit',type=int,default=5)
    for k in ('category','topic','style','tier','license','scope'):s.add_argument('--'+k)
    s.add_argument('--width-mm',type=float)
    s.add_argument('--variants',action='store_true')
    s=cmds.add_parser('show');s.add_argument('i')
    s=cmds.add_parser('credits');s.add_argument('ids',nargs='+');s.add_argument('--note',default='')
    s=cmds.add_parser('validate')
    s=cmds.add_parser('inspect');s.add_argument('path',type=Path)
    s=cmds.add_parser('snapshot');s.add_argument('out',type=Path);s.add_argument('--add',type=Path)
    s.add_argument('--withdraw',nargs='+',default=[]);s.add_argument('--reason',default='')
    d=vars(p.parse_args())
    action=d.pop('action')
    if action=='inspect':
        inspect_svg(d['path'].read_bytes())
        return {'static':'ok'}
    if action=='search' and not d['scope']:d.pop('scope')
    return globals()[action](**d)

if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf8')
    try:
        value=cli()
        print(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2))
    except (KeyError,ValueError,TypeError,OSError,ET.ParseError) as err:
        raise SystemExit(str(err))
