"""The sprite of all three looks, five standing views, enlarged by nearest pixel: work/repaint/native.png (middle look, input of the paint sets) and native3.png."""
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]; S=P.parent/'mm6_natf/native_variants'; O=P/'work/repaint'; O.mkdir(exist_ok=True,parents=True)
def cut(k,a):
    im=np.asarray(Image.open(S/f'natfsta{a}_{k}.png').convert('RGBA')).copy(); m=im[...,3]>0
    if m.all(): m=np.any(im[...,:3]!=im[0,0,:3],2)
    y,x=np.nonzero(m); im[~m]=[70,74,80,255]; im[...,3]=255; return im[y.min():y.max()+1,x.min():x.max()+1,:3]
rows=[]
for k in (795,796,797):
    p=[cut(k,a) for a in range(5)]; h=max(x.shape[0] for x in p); r=np.concatenate([np.pad(x,((h-x.shape[0],0),(3,3),(0,0)),constant_values=74) for x in p],1); rows.append(r)
def big(r,n): i=Image.fromarray(r); return i.resize((i.width*n,i.height*n),Image.NEAREST)
big(rows[1][:, :],6).save(O/'native.png'); w=max(r.shape[1] for r in rows); a=np.concatenate([np.pad(r,((2,2),(0,w-r.shape[1]),(0,0)),constant_values=74) for r in rows]); big(a,3).save(O/'native3.png'); print(rows[1].shape,a.shape)
