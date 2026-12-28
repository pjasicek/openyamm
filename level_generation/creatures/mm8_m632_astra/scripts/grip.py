"""Maximum signed hand depth in the exported tiller. Test the active span of each tapered section."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from read import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
f=F[F[:,0]>=len(V)]-len(V)
stock=f[names[len(V)+f[:,0]]=='Stock']
tree=BVHTree.FromPolygons((bow[:,:3]*1000).tolist(),stock.tolist(),all_triangles=True)
def depth(v):
    d=np.full(v.shape[:2],-1000.)
    for i,j in zip(*np.where((abs(v[:,:,0])<=24)&(abs(v[:,:,1])<=42))):
        x=Vector(v[i,j])
        p,n,face,dist=tree.find_nearest(x)
        d[i,j]=dist if (p-x).dot(n)>0 else -dist
    return d
assert 19<depth(np.zeros((1,1,3)))[0,0]<20
for clip in clips:
    ts,w=g.world(clip)
    for side in 'RL':
        mask=np.flatnonzero(names=='Palm'+side)
        local=np.einsum('vk,ivkab,vb->iva',W[mask],
            (np.stack([w[k] for k in bones],axis=1)@ib)[:,J[mask],:3],V[mask])
        handle=w['Crossbow']
        local=(local-handle[:,None,:3,3])@handle[:,:3,:3]*1000
        d=depth(local)
        i,j=np.unravel_index(d.argmax(),d.shape)
        if d[i,j]<0:continue
        print(clip,side,'max vertex depth %.2f mm at %.4f, vertex %d'%(d[i,j],ts[i],j))
        assert d[i,j]<2, (clip,side,ts[i],local[i,j])
        if clip=='Attack':
            for k,t in enumerate(ts):
                if d[k].max()>0 and (.7<=t<.77 or 1.04<t<1.13):print(' ',round(float(t),4),round(d[k].max(),2))
