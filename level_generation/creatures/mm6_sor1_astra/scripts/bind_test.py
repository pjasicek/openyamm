"""Check the animation bind after fitting the digits and redistributing underarm vertices."""
import json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
d=np.load(P/'work/s2/rig.npz')
tri=d['tri']
v=d['v']
a,b,c=v[tri].transpose(1,0,2)
assert (np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-6).all()
tree=BVHTree.FromPolygons((v*.001).tolist(),tri.tolist(),all_triangles=True)
bad=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]
print('Bind contacts',len(bad),bad[:3])
assert not bad
