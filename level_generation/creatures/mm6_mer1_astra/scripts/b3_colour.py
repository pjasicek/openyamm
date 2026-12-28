"""Paired samples from the JPEGs the lead sees, with the same boxes in every round."""
from parts import A,P
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter
from functools import lru_cache

@lru_cache(None)
def board(stage,name):
    pixels=np.array(Image.open(P/f'review/stop{stage}/{name}.jpg'),dtype='f4')
    y=pixels@[.299,.587,.114]
    return pixels,y,y-gaussian_filter(y,3)

def sample(stage,name,box):
    x,y,r,b=box
    rgb,light,grain=board(stage,name)
    a=np.s_[y:b,x:r]
    red,green,blue=np.median(rgb[a],axis=(0,1))
    return np.median(light[a]),red/max(1,green),red/max(1,blue),np.std(grain[a]),(red,green,blue)

def measure():
    rows=[]
    def patch(label,name,box,target,mode='colour'):
        def fmt(stage):
            y,rg,rb,sd,rgb=sample(stage,name,box)
            if mode=='grain':return f'{sd:.2f}'
            if mode=='wool':return f'{y:.1f} (RGB '+', '.join(f'{v:.0f}' for v in rgb)+')'
            return f'{y:.1f} / {rg:.2f} / {rb:.2f}'
        rows.append(f'| {label} | {fmt("B2")} | {fmt("B3")} | {target} | {name} {box} |')
    for i,tag in enumerate('ABC'):
        x=554*i
        box=(211+x,249,242+x,284)
        patch('Cheek '+tag,'game_faces',box,'170–180 / 1.28–1.33 / ≈1.6')
        y,rg,rb,_,_=sample('B3','game_faces',box)
        assert 170<=y<=180 and 1.28<=rg<=1.33 and abs(rb-1.6)<.06
    patch('Outer ear','game_faces',(199,224,208,254),'similar hue')
    patch('Side of neck','game_faces',(225,340,247,361),'similar hue')
    patch('Daylight, middle cheek','matched_day',(1031,242,1043,249),'installed ≈175 / 1.29')
    patch('Lit hand','matched_day',(1193,331,1202,342),'unchanged')
    for label,box,target in [('Cheek',(163,252,205,284),2.75),('Side of neck',(1154,311,1222,395),2.23)]:
        old=sample('B','head',box)[3]
        patch(label+' grain','head',box,f'≥{target} (B here {old:.2f})','grain')
        assert sample('B3','head',box)[3]>=max(old,target)
    for name,pal in [('Green',252),('Violet',253),('Red',770)]:
        patch(name+' wool',f'family_{pal}',(686,166,789,258),'≈29, saturated' if pal==770 else 'unchanged','wool')
    assert abs(sample('B3','family_770',(686,166,789,258))[0]-29)<1
    text="""# Colour and grain at STOP B3

Colour cells give median luma / R over G / R over B. Ratios use the medians of the channels.
Luma uses 0.299 R + 0.587 G + 0.114 B on an 8-bit scale. Grain is the standard deviation of luma
minus a Gaussian blur of the full luma image with a 3 px standard deviation.

The review gave rounded readings. These are fresh readings of the saved boards with identical boxes
in the two rounds. Coordinates start at the upper left and exclude the right and bottom edges.
The first three boxes cover the lit cheek from below the eye towards the jaw. Different lighting on
the ear, neck and hand affects the ratios. The matched daylight sample is only 12 × 7 px.

| Sample | Old B2 | New B3 | Target | Board and box |
|---|---|---|---|---|
"""+'\n'.join(rows)+'\n'
    text+="""
## Grain at reduced levels

The same test on stored.jpg at 256 px per panel. The exposure and pixel scale differ from the
head board. The cheek box is (88,151,108,168), the side of the neck (603,182,643,222).
Add 284 to both vertical coordinates for each successive level. All boxes are clear of the mouth.

| Level | Cheek B2 | Cheek B3 | Neck B2 | Neck B3 |
|---|---|---|---|---|
"""
    for level in range(4):
        values=[]
        for x,y,r,b in [(88,151,108,168),(603,182,643,222)]:
            box=(x,y+284*level,r,b+284*level)
            old,new=[sample(stage,'stored',box)[3] for stage in ['B2','B3']]
            assert new>old
            values.extend([old,new])
        text+=f'| LOD{level} | '+' | '.join(f'{v:.2f}' for v in values)+' |\n'
    print(text)
    (A/'colour.md').write_text(text)

if __name__=='__main__':measure()
