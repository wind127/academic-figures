"""An original pretraining schematic based on He et al. (CVPR 2022), section 3.

https://arxiv.org/abs/2111.06377
The 4 x 4 grid is a teaching example. No model code, weights or predictions.
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artwork import INK, MUTED, render, clip

W, H = 1940, 765
TEAL = "#056B69"
ORANGE = "#BA4019"
WHITE = "#FFFFFF"


def layout(label, box, poly, group, picture, push, layers):
    keep = random.Random(60).sample(range(1, 17), 4)
    masked = sorted(set(range(1, 17)) - set(keep))

    def arrow(x, end, y, stroke=INK, h=9):
        tip = min(27,(end-x)*.45)
        poly([(x,y-h/2),(end-tip,y-h/2),(end-tip,y-h*1.55),(end,y),
              (end-tip,y+h*1.55),(end-tip,y+h/2),(x,y+h/2)],stroke)

    def frame(x,y,w,h,col,t):
        for a,b,c,e in [(x,y,w,t),(x,y+h-t,w,t),(x,y,t,h),(x+w-t,y,t,h)]:
            box(a,b,c,e,col)

    def center(x,y,value,size,bold=False,color=INK,width=230):
        label(x,y,value,size,bold,color,width)

    def stage(x,w,index,title):
        box(x,34,54,54,INK)
        center(x+27,61,index,35,True,WHITE,50)
        center(x+54+(w-54)/2,61,title,37,True,INK,w-54)

    stage(38,418,"A","Random masking")
    stage(555,444,"B","Visible tokens")
    stage(1102,344,"C","Restore order")
    stage(1557,350,"D","Masked loss")

    # The full image is a locator. Only the four highlighted patches advance.
    def original():
        picture(38,154,416)
        for a in (104,208,312):
            box(38+a-2,154,4,416,WHITE)
            box(38,154+a-2,416,4,WHITE)
        for i in keep:
            x=38+(i-1)%4*104
            y=154+(i-1)//4*104
            frame(x+1,y+1,102,102,WHITE,8)
            frame(x+1,y+1,102,102,TEAL,5)
            box(x+1,y+1,46,38,TEAL)
            center(x+24,y+20,str(i),30,True,WHITE,46)

    group("source-patches",original)
    arrow(472,535,362)
    center(246,124,"4 × 4 patch grid",30,False,MUTED,400)
    center(246,615,"Keep 4 of 16",34,True,TEAL,398)

    # Token glyphs identify order and scope, not actual embeddings.
    center(776,124,"Patch tokens only",30,False,MUTED,430)
    def encoder():
        for off,col in [(14,"#8CC6C1"),(7,"#BCE0DB"),(0,TEAL)]:
            box(695+off,161-off,177,400,col)
        center(784,334,"ViT",35,True,WHITE,170)
        center(784,378,"encoder",34,True,WHITE,171)
        for j in range(4):
            box(722+33*j,224,24,56,"#A3DCCF" if j%2 else "#E3FAEF")
            box(722+33*j,434,24,56,"#E3FAEF" if j%2 else "#A3DCCF")

    group("visible-only-encoder",encoder)
    for row,i in enumerate(keep):
        def visible():
            y=154+row*108
            picture(555,y,92,i)
            box(555,y,46,38,TEAL)
            center(578,y+19,str(i),30,True,WHITE,46)
            arrow(656,688,y+46,INK,6)
            arrow(891,924,y+46,INK,6)
            box(932,y+9,72,74,TEAL)
            center(968,y+46,str(i),32,True,WHITE,72)
        group(f"visible-{i}",visible)
    center(780,615,"Encode 4 patches",34,True,TEAL,450)
    arrow(1022,1085,362)

    center(1270,124,"Add mask tokens",30,False,MUTED,350)
    center(1735,124,"Predict all 16",30,False,MUTED,360)

    def token(i, loss):
        x=(1567 if loss else 1103)+(i-1)%4*85
        y=196+(i-1)//4*85
        if loss:
            if i in keep:
                box(x,y,78,78,"#ECF1F3")
                box(x+25,y+37,28,4,"#708490")
            else:
                box(x,y,78,78,"#FFE1CE")
                for b in range(-72,78,17):
                    points=clip([(0,b),(78,78+b),(78,82+b),(0,b+4)],(0,0,78,78))
                    poly([(x+u,y+v) for u,v in points],"#F39B69")
                frame(x,y,78,78,ORANGE,3)
        elif i in keep:
            box(x,y,78,78,TEAL)
            center(x+39,y+39,str(i),32,True,WHITE,78)
        else:
            box(x,y,78,78,"#FFE1CE")
            center(x+39,y+39,"M",32,True,ORANGE,78)

    for loss in [False,True]:
        group("loss-support" if loss else "decoder-input",
              lambda: [token(i,loss) for i in range(1,17)])
    # Place the lightweight decoder directly on the path between full grids.
    box(1476,226,61,263,"#F5AB79")
    box(1469,233,61,263,ORANGE)
    label(1499,365,"Decoder",36,True,WHITE,235,-90)
    arrow(1437,1467,362,INK,6)
    arrow(1538,1565,362,INK,6)
    center(1270,615,"4 visible + 12 masks",33,True,INK,407)
    center(1733,615,"Score 12 patches",33,True,ORANGE,403)
    box(38,658,1862,2,"#C6D4D9")
    center(266,711,"75% masking ratio",32,True,INK,430)
    box(531,693,35,35,TEAL)
    center(686,711,"Visible ID",31,False,INK,220)
    box(859,691,40,40,"#FFE1CE")
    center(879,711,"M",30,True,ORANGE,40)
    center(1081,711,"Shared mask token",31,False,INK,322)
    box(1304,693,35,35,"#FFE1CE")
    for z in (-24,-12,0,12,24):
        poly([(1304+x,693+y) for x,y in clip([(0,z),(35,35+z),(35,38+z),(0,z+3)],(0,0,35,35))],"#E17145")
    frame(1304,693,35,35,ORANGE,2)
    center(1617,711,"Pixel MSE on masked patches",31,False,INK,552)
    push("bind","kept",keep,len(keep),[555,154])
    push("bind","loss",masked,len(masked),[1567,196])


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_output_directory",type=Path)
    render(parser.parse_args().new_output_directory,W,H,182,4,layout,Path(__file__).parent)
