"""Vertex visibility for the clay studio only. The Blender source contains no baked lighting."""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path
work=Path(__file__).resolve().parents[1]/'work'
src=np.load(work/'surface.npz')
v,t,n=src['v'],src['tri'],src['normals']
N=np.zeros_like(v)
np.add.at(N,t.ravel(),n.reshape(-1,3))
N/=np.linalg.norm(N,axis=1,keepdims=True)
tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
k=np.arange(128)
z=(k+.5)/64-1
r=np.sqrt(1-z*z)
directions=np.array([r*np.cos(2.399963*k),r*np.sin(2.399963*k),z]).T
occlusion=[]
for p,normal in zip(v,N):
    cos=directions@normal
    hit=0
    start=Vector(p+normal*.36)
    for i in np.flatnonzero(cos>0):
        d=tree.ray_cast(start,Vector(directions[i]),120)[3]
        if d is not None:hit+=cos[i]*(1-d/120)**2
    occlusion.append(1-.84*hit/32)
np.save(work/'visibility.npy',occlusion)
