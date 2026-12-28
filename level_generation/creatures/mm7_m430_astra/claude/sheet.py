"""sheet.py <out.jpg> <cell height> <cols> <png>...: pictures side by side, names on top."""
import sys
from pathlib import Path
from PIL import Image,ImageDraw
out,h,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);im=[]
for f in sys.argv[4:]:
    a=Image.open(f).convert('RGB');a=a.resize((round(a.width*h/a.height),h),Image.LANCZOS);ImageDraw.Draw(a).text((6,4),Path(f).stem,fill=(255,220,120));im.append(a)
rows=[im[i:i+n] for i in range(0,len(im),n)]
b=Image.new('RGB',(max(sum(a.width for a in r) for r in rows),h*len(rows)),(20,20,20))
for j,r in enumerate(rows):
    x=0
    for a in r:b.paste(a,(x,j*h));x+=a.width
b.save(out,quality=92);print(out,b.size)
