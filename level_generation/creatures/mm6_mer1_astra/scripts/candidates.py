"""candidates.py <out.jpg> <frames, comma> <az,az..> <label=M.npy|old> ...: rows = clip x view, columns = frames, cells 320 px."""
import sys; AR=sys.argv[1:]; sys.argv=sys.argv[:1]
from boards import *
fr=[int(x) for x in AR[1].split(',')]; az=[x for x in AR[2].split(',')]; CS=int(__import__('os').environ.get('CELL','320')); rows=[]
for q in AR[3:]:
    l,p=q.split('='); M=matrices('Attack') if p=='old' else np.load(p) if p.endswith('.npy') else matrices(p); f0=fr if p!='old' else [min(len(M)-1,round(np.interp(f,[0,17,44],[0,23,61]))) for f in fr]
    for z in az:
        r=[]
        for f in f0:
            w=scene(M[f]); im=pic(draw(w,0,res=CS,at=(0,-.1,1.05),size=1.0,persp=2.6) if z=='v' else draw(w,float(z),res=CS,at=(0,-.17,1.0),size=2.35)) if z!='v' else pic(draw(w,0,res=CS,at=(0,0,1.25),size=2.2,persp=2.4)); ImageDraw.Draw(im).text((5,4),f'{l} {f} {z}',font=font(15),fill='wheat'); r.append(im)
        rows.append(r)
o=Image.new('RGB',(CS*len(fr),CS*len(rows)))
for y,r in enumerate(rows):
    for x,i in enumerate(r): o.paste(i,(x*CS,y*CS))
o.save(AR[0],quality=92); print(AR[0],o.size)
