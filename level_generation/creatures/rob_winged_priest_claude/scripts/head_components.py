"""Connected pieces (welded positions) of a GLB's LOD0 that touch the bald skull (ellipsoid of make_bald.py): per
piece its triangle count, how many of its triangles lie on the skull (0.9 < rr < 1.1), its height range and whether
it is open; to find a hair shell left lying on the scalp. Usage: head_components.py <glb> [<out json>]"""
import json, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb

G = Glb(sys.argv[1])
node = next(n for n in G.doc['nodes'] if 'mesh' in n and 'skin' in n)
prim = G.doc['meshes'][node['mesh']]['primitives'][0]
P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
F = G.accessor(prim['indices']).astype(np.int64).reshape(-1, 3)
_, wid = np.unique(np.round(P, 5), axis=0, return_inverse=True); wid = wid.ravel()
W = wid[F]
rows = np.repeat(np.arange(len(F)), 3)
A = coo_matrix((np.ones(len(rows)), (rows, W.ravel())), shape=(len(F), wid.max() + 1)).tocsr()
ncomp, comp = connected_components(A @ A.T, directed=False)
B = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
C = np.array([0.006, -0.080, 1.452]); R = np.array([0.076, 0.092, 0.112])
cen = B[F].mean(1)
rr = np.sqrt((((cen - C) / R) ** 2).sum(1))
on = (rr > 0.9) & (rr < 1.1) & (cen[:, 2] > 1.38)
out = []
for c in np.unique(comp[on]):
    faces = np.nonzero(comp == c)[0]
    e = np.sort(np.concatenate([W[faces][:, [0, 1]], W[faces][:, [1, 2]], W[faces][:, [2, 0]]]), 1)
    _, cnt = np.unique(e, axis=0, return_counts=True)
    out.append({'piece': int(c), 'triangles': int(len(faces)), 'on_skull': int(on[faces].sum()),
                'z': [round(float(cen[faces, 2].min()), 3), round(float(cen[faces, 2].max()), 3)],
                'border_edges': int((cnt == 1).sum())})
    print(out[-1])
if len(sys.argv) > 2:
    json.dump({'pieces': out, 'comp': comp.tolist()}, open(sys.argv[2], 'w'))
