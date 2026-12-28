"""Sheets and numbers of a film: far_sheet.py <film tag> [out folder]. Per switch one sheet: near side, far side at the shown size, both enlarged x3 (x1 at 500 px), and the difference. Outline overlap, difference in height and in brightness."""
import json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]; D=P/'work/reduce/film'/sys.argv[1]; O=Path(sys.argv[2]) if len(sys.argv)>2 else D; O.mkdir(parents=True,exist_ok=True); J=json.loads((D/'info.json').read_text()); f={p.stem.split('-',1)[1]:p for p in (D/'shots').glob('*.png')}
im=lambda n: np.asarray(Image.open(f[n]).convert('RGB'),'f4'); rows={}; res=[]
for i in J['info']: rows.setdefault((i['switch'],i['pose'],i['skin'],i['view']),{})[i['lod']]=i
sheets={}; empty={}
from scipy.ndimage import binary_closing,binary_fill_holes,label
def mask(x,e):
    m=np.abs(x-e).max(2)>9; m=binary_fill_holes(binary_closing(m,iterations=2 if m.sum()>3000 else 1)); l,n=label(m,np.ones((3,3)))
    if n<2: return m
    c=np.bincount(l.ravel()); c[0]=0; return np.isin(l,np.flatnonzero(c>max(4,c.max()*.02)))
for (sw,pose,skin,view),two in rows.items():
    e=empty.setdefault((sw,pose),im(f'S{sw}_{pose}_empty')); a,b=(im(two[l]['name']) for l in (sw-1,sw)); r_=int(two[sw]['px']*.56)+6; win=np.zeros(a.shape[:2],bool); cy,cx=a.shape[0]//2,a.shape[1]//2; win[max(cy-r_,0):cy+r_,max(cx-r_,0):cx+r_]=True; ma,mb=mask(a*win[...,None],e*win[...,None]),mask(b*win[...,None],e*win[...,None]); u=ma|mb; ys,xs=np.nonzero(u)
    if not len(ys): print('NOTHING SEEN',sw,pose,skin,view); continue
    iou=(ma&mb).sum()/u.sum(); d=np.abs(a-b).mean(2)[u]; lum=lambda x,m: (x[m]@[.2126,.7152,.0722]).mean(); ha,hb=[np.ptp(np.nonzero(m)[0])+1 for m in (ma,mb)]; res.append((sw,pose,skin[-1],view,round(float(iou),3),round(float(d.mean()),1),round(float(np.percentile(d,99)),1),round(float(lum(b,mb)/lum(a,ma)-1)*100,1),round((hb/ha-1)*100,1),round(two[sw]['px'])))
    p=max(4,int(.04*max(np.ptp(ys),np.ptp(xs)))); y0,y1,x0,x1=max(ys.min()-p,0),ys.max()+p,max(xs.min()-p,0),xs.max()+p; k={1:1,2:2.4,3:6}[sw]; big=lambda q: Image.fromarray(q[y0:y1,x0:x1].clip(0,255).astype('u1')); up=lambda q: q.resize((int(q.width*k),int(q.height*k)),Image.BICUBIC)
    A_,B_=big(a),big(b); cells=([A_,B_] if sw>1 else [])+[up(A_),up(B_)]; h=max(c.height for c in cells); w=sum(c.width+4 for c in cells); s=Image.new('RGB',(w,h+14),(18,18,22)); x=0
    for c in cells: s.paste(c,(x,14)); x+=c.width+4
    ImageDraw.Draw(s).text((2,1),f'{pose} {skin[-1]} {view} LOD{sw-1}|LOD{sw} overlap {iou:.3f}',fill=(255,240,90)); sheets.setdefault(sw,[]).append(s)
print('switch pose skin view overlap  mean p99 brightness% height% px'); [print(*r) for r in res]
for sw in sorted({r[0] for r in res}): q=A=np.array([r[4:9] for r in res if r[0]==sw],float); print(f'SWITCH LOD{sw-1}|LOD{sw}: overlap mean {q[:,0].mean():.3f} worst {q[:,0].min():.3f}, difference mean {q[:,1].mean():.1f} worst {q[:,1].max():.1f}, brightness {q[:,3].min():+.1f}..{q[:,3].max():+.1f} %, height {q[:,4].min():+.1f}..{q[:,4].max():+.1f} %')
for sw,ss in sheets.items():
    page=[];x=y=rowh=0; W_=1960
    for s in ss:
        if x+s.width>W_: x=0; y+=rowh+6; rowh=0
        page.append((s,x,y)); x+=s.width+10; rowh=max(rowh,s.height)
    H=y+rowh; n=0; lim=1900; start=0; cur=[]; tops=sorted({p[2] for p in page}); groups=[]; g=[]
    for t in tops:
        bottom=max(p[2]+p[0].height for p in page if p[2]==t)
        if g and bottom-g[0]>lim: groups.append(g); g=[]
        g.append(t)
    groups.append(g)
    for n,g in enumerate(groups):
        q=[p for p in page if p[2] in g]; o=Image.new('RGB',(W_,max(p[2]+p[0].height for p in q)-g[0]),(10,10,12)); [o.paste(s,(x,y-g[0])) for s,x,y in q]; fn=O/f'switch{sw}_{n+1}.png'; o.save(fn); print('SHEET',fn,o.size)
