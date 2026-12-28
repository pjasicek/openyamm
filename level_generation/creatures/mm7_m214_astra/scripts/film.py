"""Evaluate the exported skin, also verifying split vertices against the source indices."""
from render import *
from fk import G
import sys
glb=G('')
ib=glb.acc(glb.j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
names=g['names']
W=np.zeros_like(g['w'])
C0=np.array([[1,0,0],[0,0,-1],[0,1,0]])
for i,prim in enumerate(glb.j['meshes'][0]['primitives']):
    v=glb.acc(prim['attributes']['POSITION'])@C0.T
    ix=glb.acc(prim['indices']).ravel()
    if 'TEXCOORD_0' in prim['attributes']:
        ref=np.load(P/('work/geo_'+['Body','Head'][i]+'.npz'))
        faces=T[ref['tri']]
        ids=np.full(len(v),-1)
        ids[ix]=faces.ravel()
    else:
        faces=T[g['mat']==i]
        ids=np.unique(faces)
    assert ids.min()>=0 and np.array_equal(ids[ix],faces.ravel())
    assert np.allclose(v,V[ids])
    V[ids]=v
    w,j=[glb.acc(prim['attributes'][k]) for k in ['WEIGHTS_0','JOINTS_0']]
    rows,cols=np.nonzero(w)
    W[ids[rows],j[rows,cols]]=w[rows,cols]
assert np.allclose(W,g['w'])
def frames(clip):
    t,J=glb.world(clip)
    M=np.stack([J[n] for n in names],1)
    A=C0@(M@ib)[:,:,:3,:]
    pts=(W@A.transpose(1,0,2,3).reshape(len(names),-1)).reshape(len(V),len(t),3,4)
    v=np.einsum('vnij,vj->nvi',pts,np.c_[V@C0,np.ones(len(V))])
    return v,{n:C0@J[n][:,:3,:] for n in names}
def pic(v,a,w,h,c,s,el=0,z=2,m=None):
    return render(v,a,w,h,c,s,el,z,m)
