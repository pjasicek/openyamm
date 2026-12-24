"""STOP A sheets: native stand, posed clay and masters in rows; silhouettes at 200 and 96 px; standing height for the scale."""
import numpy as np
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parents[1]; R=P/'review'; bg=(19,22,26)
def row(im,w): return im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
def stack(ims,out):
    H=sum(i.height for i in ims)+8*(len(ims)-1); W=max(i.width for i in ims); s=Image.new('RGB',(W,H),bg); y=0
    for i in ims: s.paste(i,((W-i.width)//2,y)); y+=i.height+8
    s.save(R/out); print(out,s.size)
o=lambda n:Image.open(R/n).convert('RGB'); n=o('inputs/stand.png'); a=o('sa_native.png'); stack([row(n,2200),row(o('sa_high.png'),2200),row(a,2200)],'stopA_native_vs_model.png'); w=o('sa_walk.png'); q=[w.crop((0,round(i*w.height/5),w.width,round((i+1)*w.height/5))) for i in range(5)]; [stack([row(im,2200) for i in ii for im in (o(f'inputs/walk{i}.png'),q[i])],f'stopA_walk_{x}.png') for x,ii in (('front',(0,1)),('side_back',(2,3)))]; stack([row(o('inputs/masters_body.png'),2400),row(o('sa_turn.png'),2400)],'stopA_masters_vs_model.png'); stack([row(o('inputs/masters_head.png'),2400),row(o('sa_head.png'),2400)],'stopA_heads.png')
def sil(im,k):
    x=np.asarray(im).astype(int); b=x[2,2]; m=np.abs(x-b).sum(2)>26
    if k: rows=m.mean(1)>.9; m[rows]=False
    return m
def cells(m):
    c=m.any(0); e=np.flatnonzero(np.diff(np.r_[0,c.astype(int),0])); return [(i,j) for i,j in zip(e[::2],e[1::2]) if j-i>40]
out=[]
for im,k in ((n,0),(a,1)):
    m=sil(im,k); print('figures',cells(m))
    for i,j in cells(m)[:5]:
        q=m[:,i:j]; r=np.flatnonzero(q.any(1)); q=q[r[0]:r[-1]+1]; out.append((k,q))
sheet=Image.new('RGB',(5*210,4*210),(60,60,64))
for h,y0 in ((200,0),(96,420)):
    for k in (0,1):
        for c,q in enumerate([q for kk,q in out if kk==k][:5]):
            i=Image.fromarray((~q*200).astype('u1')).resize((max(1,round(q.shape[1]*h/q.shape[0])),h),Image.LANCZOS); sheet.paste(i.convert('RGB'),(c*210+5,y0+k*210+5))
sheet.save(R/'stopA_silhouette.png')
g=np.load(P/'work/rig.npz'); c=np.load(P/'work/clips.npz'); f=0; A=c['Standing|R'][f]@g['R'].transpose(0,2,1); t=c['Standing|p'][f]-np.einsum('jab,jb->ja',A,g['pos']); X=np.einsum('vj,jab,vb->va',g['w'],A,g['v'],optimize=True)+g['w']@t; PT=np.array([str(x) for x in g['parts']])[g['part']]; h=X[PT=='Hood'][:,2].max(); print('standing hood height',round(float(h),4),'cloak hem z',round(float(X[PT=='Cloak'][:,2].min()),3)); s=X[np.char.startswith(PT,'Boot')]; print('stance width',round(float(s[:,0].max()-s[:,0].min()),3))
L=[str(x) for x in g['parts']]; F=g['f']; tri={n:int((g['part'][F[:,0]]==i).sum()) for i,n in enumerate(L)}; print(tri)
