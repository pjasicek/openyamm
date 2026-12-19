from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
w=Path(__file__).resolve().parents[1]/'work'
d=np.load(w/'surface.npz')
v,t,g=d['v']*1000,d['tri'],d['tag']
tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
bad=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(t[i]).intersection(t[j])]
print('rest intersections',len(bad),Counter((str(g[i]),str(g[j])) for i,j in bad))
for i,j in bad[:6]: print(t[i],t[j],v[t[i]].mean(0).round(),v[t[j]].mean(0).round())
assert not bad,bad[:10]
