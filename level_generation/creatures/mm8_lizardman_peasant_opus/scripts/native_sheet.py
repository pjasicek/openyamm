"""Native m400 sprites on grey: standing/walk/other views and tier palettes -> review/inputs/native_*.png"""
from pathlib import Path
from PIL import Image
import numpy as np, re
P=Path(__file__).resolve().parents[1]; N=P.parents[2]/'assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites'
names=sorted(p.stem for p in N.glob('m400*.bmp')); print(len(names))
def spr(n):
    im=Image.open(N/f'{n}.bmp'); a=np.array(im); m=(a!=0) if im.mode=='P' else (np.array(im.convert('RGB')).sum(-1)>0)
    return np.array(im.convert('RGB')),m
def sheet(cells,cols,out,k):
    ims=[]
    for n in cells:
        rgb,m=spr(n); im=Image.fromarray(np.where(m[...,None],rgb,(90,94,100)).astype('u1')); ys,xs=np.nonzero(m); im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); ims.append(im.resize((im.width*k,im.height*k),Image.LANCZOS)); print(n,im.size)
    W=max(i.width for i in ims)+8; H=max(i.height for i in ims)+8; rows=(len(ims)+cols-1)//cols; o=Image.new('RGB',(W*cols,H*rows),(90,94,100))
    for i,im in enumerate(ims): o.paste(im,((i%cols)*W+(W-im.width)//2,(i//cols)*H+H-im.height-4))
    o.save(P/f'review/inputs/native_{out}.png'); print(out,o.size)
sheet([n for n in names if n[4]=='S'],5,'stand',3)
for a in 'WFND': sheet([n for n in names if n[4]==a and n[-1] in '012'],6,a,2)
