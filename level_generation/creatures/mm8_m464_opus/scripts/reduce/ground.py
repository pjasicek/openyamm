"""ground.py <film --shadow> <out.png>: per level the share of ground pixels (outside both figures' boxes is not cut, all pixels) that differ, and a sheet: level by level, stand and run from the side, old | new, enlarged"""
import json,sys,numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
D=Path(sys.argv[1]); J=json.loads((D/'info.json').read_text()); I=J['info']; P=lambda i: Image.open(next((D/'shots').glob(f"{i+1:02d}-{J['shots'][i]}.png"))).convert('RGB'); T=[]
for l in (1,2,3):
    w=[]
    for x in I:
        if x['variant']!='old' or x['lod']!=l: continue
        y=next(z for z in I if z['variant']=='new' and all(z[k]==x[k] for k in ('lod','pose','view','skin'))); a,b=P(x['shot']),P(y['shot']); d=np.abs(np.asarray(a).astype(int)-np.asarray(b)).max(2); w.append(((d>40).mean()*100,(d>15).mean()*100))
        if x['view']=='side' and x['pose'] in ('stand','run'): r={1:300,2:130,3:55}[l]; c=(800-r,450-int(r*.6),800+r,450+int(r*.9)); T.append((l,x['pose'],a.crop(c),b.crop(c)))
    print('LOD',l,'pictures',len(w),'worst over 40: %.3f %%, over 15: %.3f %%'%tuple(np.max(w,0)))
W,H=600,450; o=Image.new('RGB',(2*(2*W+12),3*(H+6)))
for n,(l,p,a,b) in enumerate(T):
    for j,q in enumerate((a,b)): o.paste(q.resize((W,H),Image.BICUBIC),(n%2*(2*W+12)+j*(W+4),n//2*(H+6)))
    ImageDraw.Draw(o).text((n%2*(2*W+12)+4,n//2*(H+6)+4),f'LOD{l} {p} old | new',fill=(255,255,0))
o.save(sys.argv[2])
