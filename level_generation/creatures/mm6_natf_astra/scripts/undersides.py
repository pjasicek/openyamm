"""Which removed triangles of feathers and locks show after all, and in how many pixels: whole mesh (rig_full as export/), every frame, 20 directions, 1.3 mm per pixel. -> work/undersides.npz (index in rig_full['f'], pixels)"""
from stage import *
from rast import _l
from multiprocessing import get_context
s=Stage(P/'export/mm6_natf.glb',{}); full=np.load(P/'work/rig_full.npz',allow_pickle=True); now=np.load(P/'work/tmp/rig_ok.npz',allow_pickle=True); parts=full['parts'][full['part'][full['f'][:,0]]].astype(str)
kept={(n,)+tuple(t) for n,t in zip(now['parts'][now['part'][now['f'][:,0]]].astype(str),now['f'].tolist())}; gone=np.array([(n,)+tuple(t) not in kept for n,t in zip(parts,full['f'].tolist())])
lab=s.labels[s.f[:,0]].astype(str); idx=np.full(len(s.f),-1)
for n in ('Cap','Cuff.R','HipFur'): a,b=np.flatnonzero(parts==n),np.flatnonzero(lab==n); assert len(a)==len(b),n; idx[b]=a
VW=[(a,e) for e in (-25,15) for a in range(0,360,60)]+[(0,-60),(0,60)]; R=1500
def run(c):
    s.load(c); px=np.zeros(len(s.f),np.int64)
    for i in range(0,len(s.t),4 if c in ('Standing','Fidget') else 1):
        v=np.asarray(s.pose(i),float); nn=np.cross(v[s.f[:,1]]-v[s.f[:,0]],v[s.f[:,2]]-v[s.f[:,0]]); m=(v.max(0)+v.min(0))/2; S=R/(np.ptp(v,0).max()*1.02)
        for a,e in VW+[(17*i%360,-10),(23*i%360,35),(31*i%360,2),(180,-40),(90,-40),(-90,-40)]:
            a,e=np.radians([a,e]); r=np.array([np.cos(a),np.sin(a),0]); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); u=np.cross(d,r); q=v-m; p=np.ascontiguousarray(np.c_[R/2+q@r*S,R/2-q@u*S,-(q@d)],'f4'); k=np.flatnonzero(nn@d>0); f=np.ascontiguousarray(s.f[k],'i4'); z=np.empty(R*R,'f4'); ix=np.empty(R*R,'i4'); bc=np.zeros((R*R,3),'f4'); _l.rast(ptr(p),ptr(f),len(f),R,R,ptr(z),ptr(ix),ptr(bc)); w=ix[ix>=0]; px+=np.bincount(k[w],minlength=len(s.f))
    return px
with get_context("fork").Pool(5) as p: px=sum(p.map(run,['Standing','Fidget','Walk2','Jog','Sprint','Attack','Hit','Cast','Death','Dead'],1))
out=np.zeros(len(parts),np.int64); out[idx[idx>=0]]=px[idx>=0]; g=np.flatnonzero(gone&(out>0)); g=g[np.argsort(-out[g])]; np.savez(P/'work/undersides.npz',tri=g,px=out[g],all=out)
c=np.cumsum(out[g])/max(out[g].sum(),1); print('removed',int(gone.sum()),'of them seen',len(g),{n:int((parts[g]==n).sum()) for n in np.unique(parts[g])},'pixels',int(out[g].sum()),'share of the first 25, 49, 100, 150, 200:',[round(float(c[min(k,len(c))-1]),3) for k in (25,49,100,150,200)])
