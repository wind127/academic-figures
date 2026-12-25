"""Physical-width PDF proof and pixel checks. Requires PyMuPDF, Pillow, NumPy."""
from pathlib import Path
from PIL import Image
import numpy as np, pymupdf as pdf, json, sys, argparse
def proof(src,out,width,dpi=300,page=1):
 out=Path(out)
 if not 0<width<=1000 or not 0<dpi<=2400 or page<1:raise ValueError('Use positive mm, dpi and one-based page')
 if any(out.with_name(out.name+s).exists() for s in ['.png','-gray.png','-view.png','-protan.png','-deutan.png','-proof.json']):raise FileExistsError('Use a new output stem')
 out.parent.mkdir(parents=True,exist_ok=True)
 doc=pdf.open(src); p=doc[page-1];scale=width*72/25.4/p.rect.width
 pix=p.get_pixmap(matrix=pdf.Matrix(scale*dpi/72,scale*dpi/72),alpha=False,colorspace=pdf.csRGB)
 im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
 im.save(out.with_name(out.name+'.png'))
 g=im.convert('L');g.save(out.with_name(out.name+'-gray.png'))
 small=im.copy();small.thumbnail((1250,1550));small.save(out.with_name(out.name+'-view.png'))
 # Approximate severe red- or green-cone impairment in linear sRGB.
 a=np.asarray(small,dtype=np.float32)/255;a=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
 for name,m in [('deutan',[[.367,.861,-.228],[.28,.673,.047],[-.012,.043,.969]]),('protan',[[.152,1.053,-.205],[.115,.786,.099],[-.004,-.048,1.052]])]:
  z=np.clip(a@np.array(m,dtype=np.float32).T,0,1);z=np.where(z<=.0031308,z*12.92,1.055*z**(1/2.4)-.055)
  Image.fromarray(np.rint(z*255).astype('uint8')).save(out.with_name(out.name+'-'+name+'.png'))
 spans=[(round(s['size']*scale,2),s['text'][:42]) for b in p.get_text('dict',flags=pdf.TEXTFLAGS_TEXT)['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text'].strip()]
 lines=[d.get('width')*scale for d in p.get_drawings() if d.get('width')]
 imgs=[round(72*i['width']/max(.001,scale*(i['bbox'][2]-i['bbox'][0]))) for i in p.get_image_info()]
 stats=dict(pages=len(doc),width_mm=round(p.rect.width*25.4/72,2),target_mm=width,dpi=dpi,fonts=[(s[3],s[1]) for s in p.get_fonts()],min_pt=min(spans,default=[None])[0],small=[s for s in spans if s[0]<7],min_line=round(min(lines),3) if lines else None,embedded_dpi=imgs,text_spans=len(spans),blank=g.getextrema()[0]>246)
 doc.close()
 out.with_name(out.name+'-proof.json').write_text(json.dumps(stats,ensure_ascii=False),encoding='utf8')
 return stats
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('pdf');ap.add_argument('out');ap.add_argument('width',type=float);ap.add_argument('--dpi',type=int,default=300);ap.add_argument('--page',type=int,default=1)
 q=ap.parse_args();out=Path(q.out)
 if any(out.parent.glob(out.name+'*.png')):sys.exit('Use a fresh output stem')
 print(proof(q.pdf,q.out,q.width,q.dpi,q.page))
