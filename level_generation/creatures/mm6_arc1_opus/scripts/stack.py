"""Pictures under each other / side by side: stack.py <out.png> <v|h> <a.png[:x0,y0,x1,y1]> ... [scale=1.0]"""
import sys
from PIL import Image
o,m,*f=sys.argv[1:]; s=1.0; I=[]
for x in f:
    if x.startswith('scale='): s=float(x[6:]); continue
    p,_,c=x.partition(':'); i=Image.open(p).convert('RGBA'); b=Image.new('RGBA',i.size,(70,75,85,255)); i=Image.alpha_composite(b,i).convert('RGB'); I.append(i.crop(tuple(map(int,c.split(',')))) if c else i)
if m=='h': h=max(i.height for i in I); I=[i.resize((round(i.width*h/i.height),h)) for i in I]; W,H=sum(i.width for i in I),h
else: w=max(i.width for i in I); I=[i.resize((w,round(i.height*w/i.width))) for i in I]; W,H=w,sum(i.height for i in I)
O=Image.new('RGB',(W,H)); x=y=0
for i in I:
    O.paste(i,(x,y)); x,y=(x+i.width,y) if m=='h' else (x,y+i.height)
O.resize((round(W*s),round(H*s)),Image.LANCZOS).save(o)
