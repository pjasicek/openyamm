"""Masters scaled to metres (sole to fin tip = 1.70) with a 10 cm grid, for reading measures -> review/inputs/grid_<view>.png"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
P=Path(__file__).resolve().parents[1]
for v in ('01_front','03_left','02_back'):
    im=Image.open(P/f'references_hd/{v}_clean.png').convert('RGBA'); a=np.array(im)[...,3]>100; ys,xs=np.nonzero(a); y0,y1=ys.min(),ys.max(); s=1.70/(y1-y0)
    leg=a[int(y1-.9/s):int(y1-.75/s)]; cx=(xs.min()+xs.max())/2 if v!='03_left' else None
    if cx is None:
        r=a[int(y1-.95/s)]; q=np.nonzero(r)[0]; cx=(q.min()+q.max())/2
    k=900*s*1.0; W=1.3 if v!='03_left' else 1.0; o=Image.new('RGB',(int(W*900),1560),(60,64,70)); j=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS); o.paste(j,(int(W*450-cx*k),int(1540-y1*k)),j); d=ImageDraw.Draw(o)
    for i in range(-7,8): x=W*450+i*90; d.line((x,0,x,1560),fill=(255,255,0) if i==0 else (120,120,60)); d.text((x+2,2),f'{i/10:.1f}',fill=(255,255,255))
    for i in range(0,18): y=1540-i*90; d.line((0,y,o.width,y),fill=(120,120,60)); d.text((2,y-12),f'{i/10:.1f}',fill=(255,255,255))
    o.save(P/f'review/inputs/grid_{v}.png'); print(v,s,(xs.max()-xs.min())*s)
