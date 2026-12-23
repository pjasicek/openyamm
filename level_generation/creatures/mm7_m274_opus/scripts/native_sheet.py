"""Native m274 sprites: standing (5 views), attack/cast/walk/death, and the three tiers of the standing front view."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm7_m274/native'; R=P.parents[2]
def pal(i): return np.fromfile(R/f'assets_dev/worlds/mm7/textures/pal{i}.act','u1')[:768].reshape(256,3)
def cell(n,k=3,box=None,tier=None):
    im=Image.open(N/f'{n}.png').convert('RGBA'); a=np.array(im)
    if tier:                                                        # nearest index in palette 275, shown in the tier's palette
        p=pal(275).astype(int); q=pal(tier); f=a[...,:3].reshape(-1,3).astype(int); i=((f[:,None]-p[None])**2).sum(-1).argmin(1); a[...,:3]=q[i].reshape(a.shape[0],a.shape[1],3)
    o=Image.new('RGBA',im.size,(70,74,80,255)); o.alpha_composite(Image.fromarray(a)); o=o.crop(box or (30,10,226,256)); return o.resize((o.width*k,o.height*k),Image.LANCZOS)
def sheet(names,out,cols,k=3,box=None,tiers=None):
    c=[cell(n,k,box,t) for n,t in zip(names,tiers or [None]*len(names))]; w,h=c[0].size; r=(len(c)+cols-1)//cols; o=Image.new('RGB',(w*cols,h*r))
    for i,x in enumerate(c): o.paste(x.convert('RGB'),((i%cols)*w,(i//cols)*h)); ImageDraw.Draw(o).text(((i%cols)*w+4,(i//cols)*h+4),names[i],fill='white')
    o.save(P/f'review/inputs/{out}.png'); print(out,o.size)
sheet([f'm274sa{v}' for v in range(5)],'native_stand',5,2)
sheet([f'm274a{f}{v}' for v in (0,2) for f in 'abcdefgh'],'native_attack',8,2)
sheet([f'm274n{f}{v}' for v in (0,2) for f in 'abcdef'],'native_n',6,2)
sheet([f'm274w{f}{v}' for v in (0,2) for f in 'abcd']+[f'm274{f}a0' if 0 else f'm274{x}{f}0' for x in 'df' for f in 'abcd'],'native_walk_death',8,2)
sheet(['m274sa0','m274sa0','m274sa0','m274sa2','m274sa2','m274sa2'],'native_tiers',6,2,None,[275,276,277]*2)
sheet(['m274sa0','m274sa1','m274sa2','m274sa4'],'native_head',4,8,(90,10,170,90))
