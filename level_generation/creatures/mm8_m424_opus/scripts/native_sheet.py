"""Native m424 sprites: views, front and side of every action."""
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]; N=P/'work/native'
names=sorted(p.stem for p in N.glob('m424*.bmp')); print(len(names),sorted({n[4:6] for n in names}))
def spr(f):
    im=Image.open(f); a=np.array(im); return np.array(im.convert('RGB')),a!=0
W,H=260,460
def sheet(tag,cells,cols):
    o=Image.new('RGB',(cols*W,((len(cells)+cols-1)//cols)*H),(70,74,80))
    for i,n in enumerate(cells):
        rgb,m=spr(N/f'{n}.bmp'); im=Image.fromarray(np.where(m[...,None],rgb,(70,74,80)).astype('u1')); k=min(W/im.width,H/im.height,2.2); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
        o.paste(im,((i%cols)*W+(W-im.width)//2,(i//cols)*H+H-im.height))
    o.save(P/f'review/inputs/native_{tag}.png')
sheet('views',[f'm424{a}{v}' for a in ('Sa','Wa') for v in '01234'],5)
for a in 'AFDNW': sheet(a,[f'{n}' for v in '02' for n in names if n[4]==a and n[6]==v],max(1,len([n for n in names if n[4]==a and n[6]=='0'])))
