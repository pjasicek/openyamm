"""Correspondences on the welded skin, one BVH per part so a hand never samples its bracer."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pieces import *
from raster import tri_raster
from mathutils.bvhtree import BVHTree
def pixels(z,h,size):
    ii=np.flatnonzero(z['head']==h)
    uv=(z['uv'][ii]*[1,-1]+[0,1])*size
    face=np.full((size,size),-1,'i')
    b=np.empty((size,size,3),'f')
    for j,r,c,w in tri_raster(uv,size,size,0):
        face[r,c]=ii[j]
        b[r,c]=w
    mask=face>=0
    return mask,face[mask],b[mask]
def bar(v,f,x):
    a,b,c=v[f].transpose(1,0,2)
    M=np.stack((b-a,c-a),axis=1)
    r=np.linalg.solve(M@M.transpose(0,2,1),M@(x-a)[:,:,None])[:,:,0].clip(0,1)
    return np.c_[1-r.sum(1),r]
def transfer(level,h):
    D=P/'work/lod'
    z=dict(np.load(D/f'lod{level}.npz'))
    size=max(256,2048>>level>>h)
    mask,i,b=pixels(z,h,size)
    code=z['piece'][i]
    x=np.einsum('ij,ijk->ik',b,z['v'][z['f'][i]])
    p=np.zeros_like(x)
    src=np.full(len(x),-1,'i')
    vs=V.tolist()
    for part in np.unique(code):
        subset=np.flatnonzero(groups_==part)
        tree=BVHTree.FromPolygons(vs,T[subset].tolist(),all_triangles=True)
        for k in np.flatnonzero(code==part):
            pt,n,j,d=tree.find_nearest(x[k])
            src[k]=subset[j]
            p[k]=pt
    assert np.all(src>=0)
    print(level,h,len(i),'distance mm',np.percentile(np.linalg.norm(p-x,axis=1)*1000,[50,95,100]))
    np.savez(D/f'pixels{level}_{h}.npz',mask=mask,i=i,b=b,tri=src,coord=bar(V,T[src],p).astype('f'))
for level in (1,2,3):
    for h in (0,1):transfer(level,h)
