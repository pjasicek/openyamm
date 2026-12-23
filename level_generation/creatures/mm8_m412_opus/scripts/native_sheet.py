"""Native m412 sprites, facing the camera and side views, per action."""
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm8_m412_claude/native'
names=sorted(p.stem for p in N.glob('m412*.bmp')); acts=sorted({n[4:6] for n in names})
print(len(names),acts)
def spr(f):
    im=Image.open(f); a=np.array(im); rgb=np.array(im.convert('RGB')); m=a!=0
    return rgb,m
W,H,S=150,215,1
for tag,views in(('views','01234'),('front','0'),('side','2')):
    rows=[]
    if tag=='views':
        cells=[(f'm412Aa{v}') for v in views]+[n for n in names if n.endswith('a0') and n!='m412Aa0'][:6]
    else: cells=[n for n in names if n.endswith(tag=='front' and '0' or '2')]
    cols=8; o=Image.new('RGB',(cols*W*2//1,((len(cells)+cols-1)//cols)*H*2//1),(70,74,80))
    for i,n in enumerate(cells):
        rgb,m=spr(N/f'{n}.bmp'); im=Image.fromarray(np.where(m[...,None],rgb,(70,74,80)).astype('u1'))
        k=min(W*2/im.width,H*2/im.height,2); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
        o.paste(im,((i%cols)*W*2+(W*2-im.width)//2,(i//cols)*H*2+H*2-im.height))
    o.save(P/f'review/inputs/native_{tag}.png'); print(tag,len(cells),o.size)
