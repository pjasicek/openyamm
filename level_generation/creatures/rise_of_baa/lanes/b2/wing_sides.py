"""Lane B2: is a dumped layout mesh made of double-sided sheets (front and back triangles over the same positions)?
Counts triangles whose welded vertex set also appears as another triangle with the opposite winding, and the share
of welded vertices whose split copies carry normals pointing apart. Usage: wing_sides.py <lod0 dump npz>"""
import sys

import numpy as np

d = np.load(sys.argv[1])
tri, weld, nrm = d['tri'], d['weld'], d['nrm']
wt = weld[tri]
keys = {}
for i, t in enumerate(wt):
    keys.setdefault(tuple(sorted(t)), []).append(i)
pairs = sum(1 for v in keys.values() if len(v) >= 2)
print('triangles', len(tri), 'welded verts', weld.max() + 1, 'triangle sets shared by two or more:', pairs)
apart = 0
for w in range(weld.max() + 1):
    vs = np.nonzero(weld == w)[0]
    if len(vs) < 2:
        continue
    n = nrm[vs] / np.maximum(np.linalg.norm(nrm[vs], axis=1, keepdims=True), 1e-12)
    if (n @ n.T).min() < 0:
        apart += 1
print('welded verts with opposite normals among their copies:', apart)
