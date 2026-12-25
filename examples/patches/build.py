"""Measure the mean RGB in unmasked patches of an original vector landscape."""
from pathlib import Path
from statistics import mean
import sys
import argparse
import json
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artwork import INK, MUTED, render, clip

MASK = {2, 6, 7}  # choose three one-based positions in a 3 x 3 grid


def layout(label, box, poly, group, picture, push, layers):
    if len(MASK) != 3 or not MASK.issubset(range(1,10)):
        raise ValueError("This layout accepts exactly three positions from 1 to 9.")
    # Rasterize our original vector layers only to compute the example's RGB values.
    raster=Image.new("RGB",(396,396))
    brush=ImageDraw.Draw(raster)
    for color,polygon in layers:
        brush.polygon(polygon,fill=color)
    def averages(i):
        left=(i-1)%3*132
        top=(i-1)//3*132
        return [round(mean(channel)) for channel in zip(*(raster.getpixel((u,v))
                for u in range(left,left+132) for v in range(top,top+132)))]

    for x,letter,title in [(40,"A","Input image"),(535,"B","Masked patches"),(1030,"C","Visible features")]:
        box(x,30,48,48,INK)
        label(x+24,54,letter,28,True,"#FFFFFF",42)
        label(x+68+161,54,title,34,True,INK,322)
    group("landscape",lambda:picture(40,130,396))

    for x in (455,950):
        poly([(x,324),(x+38,324),(x+38,315),(x+60,328),(x+38,341),(x+38,332),(x,332)],INK)

    def patch(i):
        x=535+(i-1)%3*135
        y=130+(i-1)//3*135
        if i in MASK:
            box(x,y,126,126,"#E5EBEF")
            for offset in range(-108,126,18):
                p=clip([(0,offset),(126,126+offset),(126,129+offset),(0,offset+3)],(0,0,126,126))
                poly([(x+u,y+v) for u,v in p],"#C6D2D9")
        else:
            picture(x,y,126,i)
        box(x,y,34,34,INK if i not in MASK else "#788A94")
        label(x+17,y+17,str(i),23,True,"#FFFFFF",33)
    for i in range(1,10):
        group(f"patch-{i}",lambda:patch(i))

    colors=["#E86146","#089585","#276BB7"]
    for j,key in enumerate("RGB"):
        label(1181+j*103,106,key,22,True,colors[j],64)
    data={}
    for pos,i in enumerate(k for k in range(1,10) if k not in MASK):
        y=130+pos*68
        label(1045,y+28,str(i),24,True,INK,30)
        group(f"visible-{i}",lambda:picture(1074,y,56,i))
        rgb=averages(i)
        data[str(i)]=rgb
        for j,a in enumerate(rgb):
            x=1141+j*103
            label(x+40,y+15,str(a),26,False,INK,80)
            box(x,y+36,80,10,"#E1E8EC")
            box(x,y+36,80*a/255,10,colors[j])
        push("bind",f"feature-{i}",[f"patch-{i}"],rgb,[1141,y+36])
    for x,caption in [(238,"396 × 396 pixels"),(733,"3 of 9 patches hidden"),(1238,"Mean RGB per patch")]:
        label(x,584,caption,27,False,MUTED,420)
    print(json.dumps(data))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("new_output_directory",type=Path)
    render(p.parse_args().new_output_directory, 1480, 636, 178, 3, layout, Path(__file__).parent)
