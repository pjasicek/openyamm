"""After hidden.py: triangles its rays missed but a fine picture shows. Whole mesh (export/ of rig_full), every frame, 20 directions, 1.3 mm per pixel; what appears is kept. Rewrites work/hidden.npz."""
from stage import *
from rast import _l
from multiprocessing import get_context
s=Stage(P/'export/mm6_natf.glb',{}); h=dict(np.load(P/'work/hidden.npz')); assert len(h['hid'])==len(s.f)
need=np.where(np.isin(np.char.partition(s.labels[s.f[:,0]].astype(str),'.')[:,0],['Cap','Cuff','HipFur']),4,1)      # under a feather or lock lies another one: three pixels at 1.3 mm are no hole there (see_through.py checks)
VW=[(a,e) for e in (-25,15) for a in range(0,360,60)]+[(0,-60),(0,60)]; R=1500
def run(c):
    s.load(c); seen=np.zeros(len(s.f),bool)
    for i in range(0,len(s.t),4 if c in ('Standing','Fidget') else 1):
        v=np.asarray(s.pose(i),float); nn=np.cross(v[s.f[:,1]]-v[s.f[:,0]],v[s.f[:,2]]-v[s.f[:,0]]); m=(v.max(0)+v.min(0))/2; S=R/(np.ptp(v,0).max()*1.02)
        for a,e in VW+[(17*i%360,-10),(23*i%360,35),(31*i%360,2),(180,-40),(90,-40),(-90,-40)]:
            a,e=np.radians([a,e]); r=np.array([np.cos(a),np.sin(a),0]); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); u=np.cross(d,r); q=v-m; p=np.ascontiguousarray(np.c_[R/2+q@r*S,R/2-q@u*S,-(q@d)],'f4'); k=np.flatnonzero(nn@d>0); f=np.ascontiguousarray(s.f[k],'i4'); z=np.empty(R*R,'f4'); ix=np.empty(R*R,'i4'); bc=np.zeros((R*R,3),'f4'); _l.rast(ptr(p),ptr(f),len(f),R,R,ptr(z),ptr(ix),ptr(bc)); seen[k[np.bincount(ix[ix>=0],minlength=len(k))>=need[k]]]=True
    return seen
with get_context("fork").Pool(5) as p: seen=np.any(p.map(run,['Standing','Fidget','Walk2','Jog','Sprint','Attack','Hit','Cast','Death','Dead'],1),0)
b=h['hid']&seen; print('hidden before',int(h['hid'].sum()),'shown by a picture',int(b.sum()),{str(n):int((b&(h['lab']==n)).sum()) for n in np.unique(h['lab'][b])}); h['hid']&=~seen; np.savez(P/'work/hidden.npz',**h)
