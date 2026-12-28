"""grid.py <out.png> <zoom> <sprite[:x0:y0:x1:y1]> ...: native bitmaps enlarged with a pixel ruler (x in bitmap px, y = px above the sole line 284)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
N=Path(__file__).resolve().parents[2]/'mm6_min1/native'; out,z=sys.argv[1],int(sys.argv[2]); T=[]
for s in sys.argv[3:]:
    n,*b=s.split(':'); i=Image.open(N/f'{n}.png').convert('RGBA'); a=i.getchannel('A'); b=list(map(int,b)) or a.getbbox(); x0,y0,x1,y1=b
    c=Image.new('RGBA',i.size,(105,105,105,255)); c.alpha_composite(i); c=c.crop(b).convert('RGB').point(lambda v:min(255,int((v/255)**(1/1.4)*255))).resize(((x1-x0)*z,(y1-y0)*z),0); d=ImageDraw.Draw(c)
    for x in range(x0,x1):
        if x%10==0: d.line([((x-x0)*z,0),((x-x0)*z,c.height)],fill=(0,255,0) if x%50==0 else (70,140,70)); d.text(((x-x0)*z+2,0),str(x),fill=(255,255,0))
    for y in range(y0,y1):
        h=284-y
        if h%10==0: d.line([(0,(y-y0)*z),(c.width,(y-y0)*z)],fill=(0,255,0) if h%50==0 else (70,140,70)); d.text((2,(y-y0)*z+1),str(h),fill=(255,255,0))
    d.text((40,14),n,fill=(255,60,60)); T.append(c)
W=sum(c.width+8 for c in T); o=Image.new('RGB',(W,max(c.height for c in T))); x=0
for c in T: o.paste(c,(x,o.height-c.height)); x+=c.width+8
o.save(out); print(out,o.size)
