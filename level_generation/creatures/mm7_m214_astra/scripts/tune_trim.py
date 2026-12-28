"""Choose a rigid blend for the teeth and cord from the actual moving leg triangles."""
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
g=dict(np.load(P/'work/rig.npz'))
clips=dict(np.load(P/'work/clips.npz'))
V,T=g['v'],g['f']
tags=g['parts'][g['part']]
trim=(tags=='Tooth')
tf=T[trim[T].all(1)&(V[T,2].max(1)<.98)]
p,t=[list(g['names']).index(a) for a in ('B_Pelvis','B_L_Thigh')]
leg=T[(tags[T]=='Leg.L').sum(1)>=2]
def tree(v,t):
    idx,i=np.unique(t,return_inverse=True)
    return BVHTree.FromPolygons(v[idx].tolist(),i.reshape(-1,3).tolist(),all_triangles=True)
weights=np.arange(0,61,2)/100
count=np.zeros(len(weights),int)
for clip in ('Death','Jog','Walk2','Hit','Attack','Fidget','Standing'):
    R=clips[clip+'|R']@g['R'].transpose(0,2,1)
    q=clips[clip+'|p']-np.einsum('tijk,ik->tij',R,g['pos'])
    for j in range(len(R)):
        mat=np.concatenate([R[j],q[j,:,:,None]],2)
        pts=np.c_[V,np.ones(len(V))]
        v=np.einsum('vij,vj->vi',(g['w']@mat.reshape(-1,12)).reshape(-1,3,4),pts)
        l=tree(v,leg)
        for k,w in enumerate(weights):
            vv=v.copy()
            vv[trim]=pts[trim]@((1-w)*mat[p]+w*mat[t]).T
            count[k]+=len(tree(vv,tf).overlap(l))
    print(clip,weights[count==0],flush=True)
