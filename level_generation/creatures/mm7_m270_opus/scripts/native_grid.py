"""Enlarged native bitmap with a pixel grid: native_grid.py <frame> <scale> <y0> <y1> <out>. Heights are counted from the lowest opaque row (0 = floor)."""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm7_m270/native'
fr,s,y0,y1,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
im=Image.open(N/f'{fr}.png').convert('RGBA'); a=np.array(im); m=a[...,3]>0; r=np.nonzero(m.any(1))[0]; c=np.nonzero(m.any(0))[0]; bot=r[-1]+1; print(fr,im.size,'rows',r[0],r[-1],'height',bot-r[0],'cols',c[0],c[-1])
b=a.astype(float); b[...,:3]=255*(b[...,:3]/255)**(1/1.4); bg=np.full(a.shape[:2]+(3,),(120,120,120.)); q=np.where(m[...,None],b[...,:3],bg).astype('u1'); t,l=bot-y1,bot-y0; t=max(t,0); q=q[t:l]; g=Image.fromarray(q).resize((q.shape[1]*s,q.shape[0]*s),0); d=ImageDraw.Draw(g)
for x in range(0,q.shape[1],5): d.line([(x*s,0),(x*s,g.height)],fill=(0,255,0) if x%10==0 else (60,110,60)); 
for x in range(0,q.shape[1],10): d.text((x*s+2,2),str(x),fill=(255,255,0))
for y in range(0,y1+1,5):
    k=(bot-y-t)*s
    if 0<=k<=g.height: d.line([(0,k),(g.width,k)],fill=(0,200,255) if y%10==0 else (50,90,110)); y%10==0 and d.text((2,k+1),str(y),fill=(255,255,0))
g.save(out)
