"""Original landscape and editable SVG / PowerPoint drawing primitives."""
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills" / "academic-figures"
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from scripts import compose
from scripts.native import Canvas, _rgb
from pptx.util import Mm

INK = "#102F41"
MUTED = "#496271"


def landscape():
    """Layers in a 396 x 396 coordinate system. No external artwork."""
    layers = []
    rng = random.Random(7)

    def add(color, *p):
        layers.append((color, list(p)))

    def band(color, y, end):
        add(color, (0,y), (396,y), (396,end), (0,end))

    def ridge(color, path, y):
        add(color, *path, (396,y), (0,y))

    def pine(x, y, height, color):
        points = [(0,1),(-.15,.62),(-.07,.64),(-.21,.37),(-.11,.39),(-.26,.1),
                  (-.04,.14),(-.04,0),(.04,0),(.04,.14),(.26,.1),(.11,.39),
                  (.21,.37),(.07,.64),(.15,.62)]
        add(color, *((x+dx*height,y-dy*height) for dx,dy in points))

    band("#FFE8C0", 0,396)
    band("#FFD698",84,212)
    band("#FFBC84",135,212)
    add("#FA693E", *((261+56*math.cos(k*math.pi/48),87+56*math.sin(k*math.pi/48)) for k in range(96)))
    for x,y,w in [(0,39,80),(51,58,108),(19,66,92),(208,77,82),(283,70,105),(340,62,56)]:
        add("#FFF5DB", (x,y), (x+w*.73,y-4), (x+w,y), (x+w*.2,y+2))
    for x,y,w in [(96,89,15),(134,98,9),(158,78,11)]:
        add("#1B4150",(x-w,y-5),(x-4,y-3),(x,y),(x+6,y-4),(x+w,y-5),(x+4,y),(x,y+5),(x-4,y))
    ridge("#DA7D61", [(0,127),(52,169),(91,139),(157,164),(193,116),(223,139),(251,121),
                      (287,159),(303,145),(354,85),(396,122)],222)
    ridge("#526D81", [(0,159),(27,120),(55,142),(101,108),(125,133),(145,101),(187,149),
                      (218,166),(238,144),(272,170),(312,128),(328,141),(377,101),(396,92)],225)
    add("#FFF1CE",(84,121),(101,108),(113,120),(100,115),(96,120),(94,116))
    add("#FFF1CE",(123,136),(145,101),(173,133),(148,118),(151,130),(140,117))
    ridge("#238C92", [(0,145),(45,161),(76,147),(151,188),(190,163),(219,180),
                      (245,171),(258,181),(305,161),(328,172),(396,128)],230)
    ridge("#14566C",[(0,150),(43,176),(98,174),(139,198),(201,213),(258,199),
                     (272,189),(306,190),(346,171),(396,147)],224)
    band("#75D6C7",215,396)
    for y in [218,224,232,243,257,275,297,323,352,385]:
        left=261-(y-215)*.46
        half=12+(y-215)*.26
        add("#FFF0B2",(left-half,y),(left+half,y),(left+.72*half,y+3),(left-half*.7,y+3))
    for _ in range(26):
        x,y,w=rng.randrange(20,362),rng.randrange(220,378),rng.randrange(8,55)
        add("#38A69F",(x,y),(x+w,y),(x+w*.3,y+2))
    add("#0E6670",(0,186),(101,228),(153,233),(192,245),(0,245))
    add("#0B5861",(264,267),(307,253),(355,251),(396,215),(396,267))
    for x in range(0,139,6):
        pine(x,236,rng.randint(19,48)*(157-x)/130,"#0E6670")
    for x in range(298,401,7):
        pine(x,261,rng.randint(24,68)*(x-278)/117,"#0B5861")
    add("#165168",(0,259),(58,264),(93,275),(140,290),(174,296),(0,304))
    for x in range(0,135,11):
        pine(x,287,rng.randint(33,110)*(149-x)/145,"#165168")
    add("#103A50",(0,309),(45,315),(156,346),(227,388),(331,351),(396,278),(396,396),(0,396))
    for x,y,h in [(317,357,74),(354,337,124),(383,329,93),(291,366,66),(266,381,44),
                  (0,348,122),(50,333,140),(102,354,99),(138,357,46),(168,370,66)]:
        pine(x,y,h,"#103A50")
    for x in range(0,430,21):
        pine(x,410,rng.randrange(41,104) if x<150 or x>265 else rng.randrange(16,58),"#092B3E")
    return layers


def clip(points, bounds):
    """Clip each colored polygon to its tile for editable PPTX freeforms."""
    for dim, bound, sign in [(0,bounds[0],1),(1,bounds[1],1),(0,bounds[2],-1),(1,bounds[3],-1)]:
        out = []
        for a,b in zip(points[-1:]+points[:-1],points):
            inside=lambda p: (p[dim]-bound)*sign >= 0
            if inside(a)!=inside(b):
                t=(bound-a[dim])/(b[dim]-a[dim])
                out.append(tuple(u+(v-u)*t for u,v in zip(a,b)))
            if inside(b):
                out.append(b)
        points=out
    return points


def render(dest, W, H, WIDTH_MM, grid, layout, folder):
    S = WIDTH_MM / W
    canvas = Canvas(WIDTH_MM,H*S)
    canvas.deck.core_properties.author = 'wind127'
    canvas.deck.core_properties.last_modified_by = 'wind127'
    elements = []
    count = 0
    def push(op,*args):
        elements.append(op+"("+",".join(json.dumps(a,ensure_ascii=False) for a in args)+");")
    def name():
        nonlocal count
        count+=1
        return f"piece-{count}"
    def label(x,y,value,size=25,bold=False,color=INK,width=310,rotation=0):
        shape=canvas.text(name(),(x-width/2)*S,(y-size*.69)*S,width*S,1.38*size*S,value,
                    size=size*S*72/25.4,bold=bold,color=color)
        if rotation:
            shape.rotation = rotation
            push("raw",f'<g transform="rotate({rotation} {x} {y})">')
        push("text",x,y,value,size,700 if bold else 400,color)
        if rotation:
            push("raw","</g>")
    def box(x,y,w,h,fill):
        canvas.shape(name(),x*S,y*S,w*S,h*S,fill=fill,stroke=None)
        push("rect",x,y,w,h,fill)
    def poly(points,fill):
        pts=[(round(x,2),round(y,2)) for x,y in points]
        if len(set(pts))<3:
            return
        coords=[(round(x*100),round(y*100)) for x,y in pts]
        builder=canvas.slide.shapes.build_freeform(*coords[0],scale=Mm(S)/100)
        builder.add_line_segments(coords[1:],close=True)
        shape=builder.convert_to_shape()
        shape.name=name()
        shape.fill.solid()
        shape.fill.fore_color.rgb=_rgb(fill)
        shape.line.fill.background()
        shape.shadow.inherit=False
        push("path","M"+" L".join(f"{x} {y}" for x,y in pts)+"Z","none",0,fill)
    def group(groupname,fn):
        start=len(canvas.slide.shapes)
        push("raw",f'<g id="{groupname}">')
        fn()
        push("raw","</g>")
        shape=canvas.slide.shapes.add_group_shape(list(canvas.slide.shapes)[start:])
        shape.name=groupname

    layers=landscape()
    def picture(x,y,size,tile=None):
        left,top,side=(0,0,396) if tile is None else ((tile-1)%grid*(396/grid),(tile-1)//grid*(396/grid),396/grid)
        for color,polygon in layers:
            cut=clip(polygon,(left,top,left+side,top+side))
            poly([(x+(u-left)*size/side,y+(v-top)*size/side) for u,v in cut],color)

    layout(label, box, poly, group, picture, push, layers)
    src=f"const W={W},H={H};\n"+"\n".join(elements)
    compose.build(src,folder,dest,WIDTH_MM)
    canvas.save(dest/"figure.pptx")
