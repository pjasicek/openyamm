"""Checks the bald head for stacked surface layers (a hair shell projected onto the skull together with the scalp
under it z-fights): for each head triangle, other head triangles whose centroids lie within 4 mm and share no welded
vertex with it, split by normal agreement. Writes the triangle ids of the outer candidates to a JSON.
Usage: scalp_layers.py <glb> <out json>"""
import json, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb

G = Glb(sys.argv[1])
node = next(n for n in G.doc['nodes'] if 'mesh' in n and 'skin' in n)
prim = G.doc['meshes'][node['mesh']]['primitives'][0]
P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
F = G.accessor(prim['indices']).astype(np.int64).reshape(-1, 3)
_, wid = np.unique(np.round(P, 5), axis=0, return_inverse=True); wid = wid.ravel()
B = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
C = np.array([0.006, -0.080, 1.452]); R = np.array([0.076, 0.092, 0.112])
cen = B[F].mean(1)
rr = np.sqrt((((cen - C) / R) ** 2).sum(1))
head = np.nonzero((rr > 0.8) & (rr < 1.2) & (cen[:, 2] > 1.40))[0]
n = np.cross(B[F[:, 1]] - B[F[:, 0]], B[F[:, 2]] - B[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
tree = cKDTree(cen[head])
same, opp = set(), set()
for a, i in enumerate(head):
    for b in tree.query_ball_point(cen[i], 0.004):
        j = head[b]
        if j == i or set(wid[F[i]]) & set(wid[F[j]]):
            continue
        (same if n[i] @ n[j] > 0.5 else opp if n[i] @ n[j] < -0.5 else set()).add(int(i))
print('head triangles', len(head), 'with a non-adjacent neighbour within 4 mm: same facing', len(same),
      'opposite facing', len(opp))
json.dump({'head': head.tolist(), 'same': sorted(same), 'opposite': sorted(opp)}, open(sys.argv[2], 'w'))
