"""Build an editable method diagram and locate common proof-reading risks."""
import argparse
import hashlib
import json
from pathlib import Path
from pptx import Presentation

import compose
import editable
import visual_review
from routing import inspect_routes
from typography import inspect_type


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
    checks={'routes': inspect_routes(meta)}
    if 'drawio_error' in meta:
        checks['drawio_error'] = meta['drawio_error']
    elif 'figure.drawio' in meta.get('outputs', {}):
        checks['drawio'] = {'sha256': meta['outputs']['figure.drawio']}
    checks["visual"] = visual_review.inspect_svg(p/"figure.svg")
    if 'paths' in meta:
        checks['paths'] = meta['paths']
    if "paper_style" in meta:
        checks["paper_style"] = meta["paper_style"]
    checks.update(inspect_layout(meta, proof))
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
        checks['typography'] = inspect_type(p/'figure.svg', p/'figure.pdf', page)
    except (ValueError,KeyError,TypeError,NotImplementedError,OverflowError) as exc:
        checks['native_error']=str(exc)[:260]
    with (p/'review.json').open('x',encoding='utf8') as f:
        json.dump(checks,f,ensure_ascii=False,indent=2)
    # Keep the actionable summary near the start for bounded preview tools.
    summary = {}
    for key in ("native_error", "paths", "typography", "routes"):
        if key not in checks:
            continue
        item = checks[key]
        if isinstance(item, dict):
            item = {k: (v[:3] if isinstance(v, list) else v) for k, v in item.items()}
        summary[key] = item
    for key, value in checks.items():
        if key not in summary:
            summary[key] = value[:8] if isinstance(value, list) else value
    if "paper_style" in summary:
        summary["paper_style"] = summary.pop("paper_style")
    return summary


def style_issues(review):
    return (bool(review.get("paper_style", {}).get("issues"))
            or review.get("paths", {}).get("status") == "fail"
            or bool(review.get("visual", {}).get("issues"))
            or bool(review.get("visual", {}).get("dividers"))
            or not review.get("typography") or bool(review["typography"]["issues"])
            or bool(review["routes"]["warnings"]))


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
    ap.add_argument('--check-style', action='store_true',
                    help='Exit nonzero after saving if style or possible dividers need review')
    a=ap.parse_args()
    res=build(a.source.read_text(encoding='utf-8-sig'),a.inputs,a.output,a.width,set(a.icons))
    print(json.dumps(res,ensure_ascii=False))
    if 'native_error' in res['review']:
        raise SystemExit('Native export incomplete. See review.json. SVG and PDF retained.')
    if res['review'].get('paper_style',{}).get('issues'):
        raise SystemExit('Review paper_style in review.json. Draft retained.')
    if a.check_style and style_issues(res['review']):
        raise SystemExit('Review typography, routes and visual checks in review.json. Draft retained.')
