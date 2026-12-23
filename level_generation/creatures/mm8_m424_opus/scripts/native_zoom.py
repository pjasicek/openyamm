"""Standing sprite, all views at 6x, real tunic colours of tier A."""
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]; R=P.parents[2]; act=np.frombuffer((R/'assets_dev/worlds/mm8/textures/Pal425.act').read_bytes()[:768],'u1').reshape(256,3)
o=[]
for t in (425,426,427):
    act=np.frombuffer((R/f'assets_dev/worlds/mm8/textures/Pal{t}.act').read_bytes()[:768],'u1').reshape(256,3); r=[]
    for v in '01234':
        a=np.array(Image.open(P/f'work/native/m424Aa{v}.bmp')); rgb=np.where((a!=0)[...,None],act[a],(70,74,80)).astype('u1'); m=np.argwhere(a!=0); c=(m[:,1].min()+m[:,1].max())//2; b=m[:,0].max(); im=Image.fromarray(rgb).crop((c-65,b-202,c+65,b+3)); r.append(np.array(im.resize((130*5,205*5),Image.LANCZOS)))
    o.append(np.concatenate(r,1))
Image.fromarray(o[0]).save(P/'review/inputs/native_zoom_a.png'); Image.fromarray(np.concatenate([x[:,:1300] for x in o],1)).save(P/'review/inputs/native_zoom_tiers.png')
