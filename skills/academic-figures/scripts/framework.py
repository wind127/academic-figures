"""Build an editable method diagram and locate common proof-reading risks."""
import argparse
import hashlib
import json
from pathlib import Path
from pptx import Presentation

import compose
import editable


def inspect_layout(meta, proof):
    """Use browser-measured boxes in CSS pixels. Warnings, not a score."""
    left, top, width, height = meta["viewport"]
    dx, dy = meta["W"] / width, meta["H"] / height
    hits = []
    # Ignore incidental touches at the edge of the font's bounding box.
    for _, value, x, y, u, v, group in meta["rows"]:
        if not value.strip():
            continue
        px, py = (u+x)/2, (v+y)/2
        pad = (v-y)*0.20
        for kind, a, b, c, d, _ in meta["geometry"]:
            h = min(u-0.4, c) - max(x+0.4, a) > 1.0 and any(y+pad < e < v-pad for e in [b,d])
            w = min(v-pad, d) - max(y+pad, b) > 1.0 and any(x+0.4 < e < u-0.4 for e in [a,c])
            if h or w:
                hits.append([value,group,round((px-left)*dx),round((py-top)*dy),kind])
                break
    ink=meta.get('ink',{})
    return dict(glyph_pairs=ink.get('pairs',[]),glyph_note=ink.get('note',''),
                check_line_through_label=hits, check_below_7pt=proof['small'],
                check_outside=meta['outside'], check_text_pairs=meta['overlap'],
                min_line_pt=proof['min_line'],min_pt=proof['min_pt'])


def finalize(folder):
    p=Path(folder)
    meta=json.loads((p/'mapping.json').read_text(encoding='utf8'))
    proof=json.loads((p/'figure-proof.json').read_text(encoding='utf8'))
    checks=inspect_layout(meta,proof)
    deck=p/'figure.pptx'
    try:
        if deck.exists():
            raise FileExistsError('Choose a new output directory')
        editable.convert(p/'figure.svg',deck)
        prs=Presentation(deck)
        page=prs.slides[0].element
        ids=[e.get('id') for e in page.xpath(".//p:cNvPr")]
        if len(prs.slides)!=1 or len(set(ids))!=len(ids) or page.xpath(".//p:pic"):
            raise ValueError('Unexpected page count, duplicate object IDs or bitmap')
        checks['native']=dict(text=len(page.xpath('.//a:t')),groups=len(page.xpath('.//p:grpSp')),
                              sha256=hashlib.sha256(deck.read_bytes()).hexdigest())
    except (ValueError,KeyError,TypeError,NotImplementedError,OverflowError) as exc:
        checks['native_error']=str(exc)[:260]
    with (p/'review.json').open('x',encoding='utf8') as f:
        json.dump(checks,f,ensure_ascii=False,indent=2)
    return {k:(v[:8] if isinstance(v,list) else v) for k,v in checks.items()}


def build(src,inp,dest,width=182,allow=()):
    overview=compose.build(src,inp,dest,width,allow)
    overview["review"]=finalize(dest)
    return overview


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path)
    ap.add_argument('inputs',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('width',type=float,nargs='?',default=182)
    ap.add_argument('icons',nargs='*')
    a=ap.parse_args()
    res=build(a.source.read_text(encoding='utf-8-sig'),a.inputs,a.output,a.width,set(a.icons))
    print(json.dumps(res,ensure_ascii=False))
    if 'native_error' in res['review']:
        raise SystemExit('Native export incomplete. See review.json. SVG and PDF retained.')
