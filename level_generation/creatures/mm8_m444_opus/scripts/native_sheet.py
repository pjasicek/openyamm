"""Native m444 sprites enlarged: all views of the stand, every action from the front and from the side, one large picture per wanted frame."""
import sys
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]; N=Path('/home/pjasicek/github/OpenYAMM/assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites')
BG=(70,74,80)
def spr(n):
    im=Image.open(N/f'{n}.bmp'); a=np.array(im); rgb=np.array(im.convert('RGB')); m=(a!=0) if a.ndim==2 else (rgb.sum(2)>0)
    return Image.fromarray(np.where(m[...,None],rgb,BG).astype('u1')),m
def sheet(names,S,cols,out):
    ims=[]
    for n in names:
        im,m=spr(n); ys,xs=np.nonzero(m); im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); ims.append((n,im.resize((im.width*S,im.height*S),Image.LANCZOS)))
    w=max(i.width for _,i in ims)+10; h=max(i.height for _,i in ims)+10; rows=(len(ims)+cols-1)//cols; o=Image.new('RGB',(w*cols,h*rows),BG)
    for k,(n,i) in enumerate(ims): o.paste(i,((k%cols)*w+(w-i.width)//2,(k//cols)*h+h-i.height))
    o.save(P/f'review/inputs/{out}.png'); print(out,o.size)
names=sorted(p.stem for p in N.glob('m444*.bmp'))
sheet([f'm444Sa{v}' for v in '01234'],4,5,'stand')
for a in 'AFNDW': 
    for v in '02': sheet([n for n in names if n[4]==a and n[-1]==v],3,4,f'act_{a}_{v}')
