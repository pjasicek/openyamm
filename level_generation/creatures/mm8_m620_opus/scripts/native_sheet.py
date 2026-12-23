"""Native m620 sprites as contact sheets -> review/inputs/native_{views,front,side}.png."""
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]; R=P.parents[2]
N=R/'assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites'
names=sorted(p.stem for p in N.glob('m620*.bmp')); print(len(names),sorted({n[4:6] for n in names}))
W,H=300,440
def sheet(tag,cells,cols=8):
    o=Image.new('RGB',(cols*W,((len(cells)+cols-1)//cols)*H),(70,74,80))
    ims=[]
    for n in cells:
        im=Image.open(N/f'{n}.bmp'); a=np.array(im); rgb=np.array(im.convert('RGB')); m=a!=0
        ims.append(Image.fromarray(np.where(m[...,None],rgb,(70,74,80)).astype('u1')))
    k=min(min(W/i.width for i in ims),min(H/i.height for i in ims),2)
    for i,im in enumerate(ims):
        im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS); o.paste(im,((i%cols)*W+(W-im.width)//2,(i//cols)*H+H-im.height))
    o.save(P/f'review/inputs/native_{tag}.png'); print(tag,len(cells),o.size,k)
sheet('stand',[n for n in names if n[4]=='S']+[n for n in names if n[4]=='W' and n[5]=='a'],5)
sheet('front',[n for n in names if n[6]=='0'])
sheet('side',[n for n in names if n[6]=='2'])
