"""Unroll the narrow central blade facets continuously, one chart per side, then pack again."""
from pathlib import Path
import numpy as np,sys,json,tempfile
P=Path(__file__).resolve().parents[1]
W=P/'work'
sys.dont_write_bytecode=True
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
tempfile.tempdir=str(W)
assert not (W/'uv.blend').exists()
file=W/'sword_uv.npz'
a=dict(np.load(file))
v,t=[np.load(W/'bound_sword.npz')[k] for k in ('v','tri')]
p=v[t]
uv=a['uv']
d,e=(p[:,1:]-p[:,:1]).transpose(1,0,2)
ratio=np.sqrt(abs(np.linalg.det(uv[:,1:]-uv[:,:1])).sum()/np.linalg.norm(np.cross(d,e),axis=1).sum())
band=(t.min(1)>=24)&(t.max(1)<48)
assert band.sum()==24
for sign in (-1,1):
    chosen=band&(p[:,:,2].mean(1)*sign>0)
    ring=np.arange(7)
    if sign<0:ring=(ring+6)%12
    for start in [24,36]:
        order=ring+start
        x=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v[order],axis=0),axis=1))]
        for i,k in enumerate(order):
            uv[chosen[:,None]&(t==k)]=[(x[-1]/2-x[i])*ratio+sign*2,ratio*v[k,1]]
assert (np.linalg.det(uv[band,1:]-uv[band,:1])>0).all()
islands=uv_atlas._islands(uv,t)
packed,k=uv_atlas._sparrow(uv,islands,1024,1,4,10,4,.68)
assert np.isfinite(packed).all() and packed.min()>=0 and packed.max()<=1
a['uv']=packed.astype('f').astype(float)
np.savez(file,**a)
log=dict(charts=len(np.unique(islands)),scale=k,area=abs(np.linalg.det(packed[:,1:]-packed[:,:1])).sum()/2)
print(log)
(P/'review/s3/sword_repack.json').write_text(json.dumps(log,indent=2))
