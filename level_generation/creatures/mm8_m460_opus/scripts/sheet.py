"""sheet.py out.png WxH file[:x0,y0,x1,y1] ...  | rows separated by '/': pictures of one row scaled to the same height"""
import sys
from PIL import Image
out,H=sys.argv[1],int(sys.argv[2]); rows=[[]]
for a in sys.argv[3:]:
    if a=='/': rows.append([]); continue
    f,_,b=a.partition(':'); im=Image.open(f).convert('RGB'); im=im.crop(tuple(map(int,b.split(',')))) if b else im
    rows[-1].append(im.resize((round(im.width*H/im.height),H),Image.LANCZOS))
W=max(sum(i.width for i in r) for r in rows); o=Image.new('RGB',(W,H*len(rows)),(60,66,74))
for k,r in enumerate(rows):
    x=0
    for i in r: o.paste(i,(x,k*H)); x+=i.width
o.save(out); print(out,o.size)
