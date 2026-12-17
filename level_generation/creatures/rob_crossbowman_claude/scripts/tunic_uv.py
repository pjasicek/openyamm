"""Sample clean adjacent cloth on the ten long LOD1 triangles across the rear tunic seam."""
import sys
import numpy as np
from glb import Glb
model=Glb(sys.argv[1])
a,b=[m['primitives'][0] for m in model.doc['meshes'][:2]]
def tris(p):
    t=model.accessor(p['indices']).reshape(-1,3)
    return t,model.accessor(p['attributes']['POSITION'])[t],model.accessor(p['attributes']['TEXCOORD_0'])[t]
_,ref,atlas=tris(a)
t,P,U=tris(b)
x,y,z=P.mean(1).T
back=(abs(x)<.14)&(y>.978)&(y<1.261)&(z<-.054)&(np.ptp(U,axis=1).max(1)>.15)
assert back.sum() == 10
rx,ry,rz=ref.mean(1).T
candidates=np.flatnonzero((abs(rx)<.103)&(ry>1.031)&(ry<1.21)&(rz<-.057)&(np.ptp(atlas,axis=1).max(1)<.083))
def sign(q): return np.sign(np.linalg.det(q[:,1:]-q[:,:1]))
donor=candidates[np.linalg.norm(P[back].mean(1)[:,None]-ref[candidates].mean(1)[None],axis=2).argmin(1)]
uv=atlas[donor].copy()
swap=sign(uv)!=sign(U[back])
uv[swap]=uv[swap,::-1]
uv=.8*uv+.2*uv.mean(1,keepdims=True)
assert np.all(sign(uv) == sign(U[back]))
for k,i in b['attributes'].items():
    attr=model.accessor(i)
    extra=uv.reshape(-1,2) if k=='TEXCOORD_0' else attr[t[back].ravel()]
    model.set_accessor(i,np.vstack((attr,extra)))
t[back]=np.arange(len(attr),len(attr)+3*back.sum()).reshape(-1,3)
model.set_accessor(b['indices'],t.ravel())
model.save(sys.argv[2])
