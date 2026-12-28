"""board.py <out> <height> <columns> <pictures...>: pictures side by side, each scaled to one height; name:x0,y0,x1,y1 crops (fractions)"""
import sys,glob
from PIL import Image
h,c=int(sys.argv[2]),int(sys.argv[3]);I=[]
for a in sys.argv[4:]:
    f,_,b=a.partition(':');i=Image.open(sorted(glob.glob(f))[0]).convert('RGB')
    if b:q=[float(x) for x in b.split(',')];i=i.crop((int(q[0]*i.width),int(q[1]*i.height),int(q[2]*i.width),int(q[3]*i.height)))
    I.append(i.resize((round(i.width*h/i.height),h),Image.LANCZOS))
R=[I[k:k+c] for k in range(0,len(I),c)];W=Image.new('RGB',(max(sum(i.width+6 for i in r) for r in R),len(R)*(h+6)),(20,20,20))
for y,r in enumerate(R):
    x=0
    for i in r:W.paste(i,(x,y*(h+6)));x+=i.width+6
W.save(sys.argv[1],quality=92)
