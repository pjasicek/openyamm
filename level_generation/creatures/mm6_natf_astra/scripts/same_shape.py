"""Is the painted candidate the model that passed the shape gates? same_shape.py: ready/ against export/: triangles by place, weights, skeleton, every clip."""
import numpy as np
from pathlib import Path
from glblib import Glb
from stage import Stage,C
P=Path(__file__).resolve().parents[1]
def tris(g):
    o=[]
    for p in g.d['meshes'][0]['primitives']: v=g.acc(p['attributes']['POSITION']).astype(float); o.append(v[g.acc(p['indices']).reshape(-1,3).astype(int)])
    t=np.concatenate(o); c=t.mean(1); return t,c
from scipy.spatial import cKDTree
for n in ('mm6_natf','mm6_natf_blade_astra','mm6_natf_shield_astra'):
    a,b=(Glb(P/d/f'{n}.glb') for d in ('export','ready')); (ta,ca),(tb,cb)=tris(a),tris(b); d=cKDTree(ca).query(cb)[0]; e=cKDTree(cb).query(ca)[0]; print(n,'triangles',len(ta),len(tb),'largest distance of a triangle, micrometres',round(max(d.max(),e.max())*1e6,3))
A,B=(Stage(P/d/'mm6_natf.glb',{}) for d in ('export','ready')); print('clips',sorted(A.clips)==sorted(B.clips),sorted(B.clips)); w=0
va=None
for c in A.clips:
    A.load(c); B.load(c); assert len(A.t)==len(B.t) and np.allclose(A.t,B.t)
    if va is None: i=cKDTree(np.asarray(A.pose(0),float)[A.f].mean(1)).query(np.asarray(B.pose(0),float)[B.f].mean(1))[1]
    m=0
    for k in range(len(A.t)): m=max(m,np.linalg.norm(np.asarray(A.pose(k),float)[A.f].mean(1)[i]-np.asarray(B.pose(k),float)[B.f].mean(1),axis=1).max())
    print(f'{c:9s} frames {len(A.t):3d} length {A.t[-1]:.3f} s  largest difference {m*1e6:.2f} micrometres'); va=1
