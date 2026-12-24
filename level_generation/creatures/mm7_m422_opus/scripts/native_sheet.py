"""Native m422 sprites on sheets: every action (front view and side view), the standing pose from five sides, the three tiers, the head enlarged."""
from pathlib import Path
from PIL import Image, ImageDraw
import json, numpy as np
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm7_m422/native'; R=P.parents[2]
def pal(i): return np.fromfile(R/f'assets_dev/worlds/mm7/textures/pal{i:03d}.act','u1')[:768].reshape(256,3)
def cell(n,k=2,box=None,tier=None):
    im=Image.open(N/f'{n}.png').convert('RGBA'); a=np.array(im)
    if tier:
        p=pal(104).astype(int); q=pal(tier); f=a[...,:3].reshape(-1,3).astype(int); i=((f[:,None]-p[None])**2).sum(-1).argmin(1); a[...,:3]=q[i].reshape(a.shape[0],a.shape[1],3)
    o=Image.new('RGBA',im.size,(110,114,120,255)); o.alpha_composite(Image.fromarray(a))
    if box: o=o.crop(box)
    return o.resize((round(o.width*k),round(o.height*k)),Image.LANCZOS)
def sheet(names,out,cols,k=2,box=None,tiers=None):
    c=[cell(n,k,box,t) for n,t in zip(names,tiers or [None]*len(names))]; w=max(x.width for x in c); h=max(x.height for x in c); r=(len(c)+cols-1)//cols; o=Image.new('RGB',(w*cols,h*r),(110,114,120))
    for i,x in enumerate(c): o.paste(x.convert('RGB'),((i%cols)*w+(w-x.width)//2,(i//cols+1)*h-x.height)); ImageDraw.Draw(o).text(((i%cols)*w+4,(i//cols)*h+4),names[i][4:],fill='white')
    o.save(P/f'review/inputs/{out}.png'); print(out,o.size)
if __name__=='__main__':
    for v in range(5): print(v,Image.open(N/f'm422sa{v}.png').size)
    sheet([f'm422sa{v}' for v in range(5)],'native_stand',5,2)
    sheet([f'm422a{f}{v}' for v in (0,1,2) for f in 'abcdefgh'],'native_attack',8,1.3)
    sheet([f'm422n{f}{v}' for v in (0,2) for f in 'abcde']+[f'm422f{f}{v}' for v in (0,2) for f in 'abcd'],'native_n_f',9,1.3)
    sheet([f'm422w{f}{v}' for v in (0,2) for f in 'abcdefgh'],'native_walk',8,1.3)
    sheet([f'm422d{f}{v}' for v in (0,2) for f in 'abc']+['m422xa0','m422xa2'],'native_death',4,1.6)
    sheet(['m422sa0']*3+['m422sa2']*3,'native_tiers',6,2,None,[99,104,105]*2)
