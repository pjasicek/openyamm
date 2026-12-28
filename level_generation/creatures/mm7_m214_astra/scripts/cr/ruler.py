"""Native bitmaps enlarged with a ruler in native pixels: ruler.py out.png scale name[:x0,y0,x1,y1] ..."""
import sys, numpy as np
from PIL import Image, ImageDraw
N='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214/native/'; out,s=sys.argv[1],int(sys.argv[2]); ims=[]
for a in sys.argv[3:]:
    n,_,b=a.partition(':'); im=Image.open(N+n+'.png').convert('RGBA'); bb=im.getbbox(); im=im.crop(bb); W,H=im.size; b=[int(q) for q in b.split(',')] if b else [0,0,W,H]; c=im.crop(b); bg=Image.new('RGBA',c.size,(96,100,150,255)); bg.alpha_composite(c); x=np.asarray(bg.convert('RGB')).astype(float)/255; x=(x**(1/1.4)*255).astype('u1'); c=Image.fromarray(x).resize((c.width*s,c.height*s),0); d=ImageDraw.Draw(c); print(n,'size',W,H)
    for y in range(b[1]-b[1]%10+10,b[3],10): d.line([(0,(y-b[1])*s),(c.width,(y-b[1])*s)],fill=(255,255,0) if y%50==0 else (120,120,60)); d.text((1,(y-b[1])*s),str(y),fill=(255,255,255))
    for q in range(b[0]-b[0]%10+10,b[2],10): d.line([((q-b[0])*s,0),((q-b[0])*s,c.height)],fill=(0,255,255) if q%50==0 else (60,110,120)); d.text(((q-b[0])*s+1,0),str(q),fill=(255,255,255))
    ims.append(c)
w=Image.new('RGB',(sum(i.width+6 for i in ims),max(i.height for i in ims)))
x=0
for i in ims: w.paste(i,(x,0)); x+=i.width+6
w.save(out); print(out,w.size)
