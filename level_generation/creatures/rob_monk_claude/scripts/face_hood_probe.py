"""T2R face graft: describe the monk's head pieces in work/face_base_lod0.npz (the pre-graft LOD0 dump) (pieces as in t2r_piece_plot.py):
triangle counts, bounding boxes, bone weights, and the hood opening (front rim) in the bind pose."""
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parents[1]
d = np.load(HERE / 'work' / 'face_base_lod0.npz', allow_pickle=True)
tri, pos, weld = d['tri'], d['pos'], d['weld']
jn = list(d['joint_names'])
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
print('pieces', len(np.unique(tl)), 'tris', len(tri), 'verts', len(pos))
for p in [int(x) for x in sys.argv[1:]] or [5, 7, 8]:
    ts = np.nonzero(tl == p)[0]
    vs = np.unique(tri[ts])
    P = pos[vs]
    print(f'piece {p}: tris {len(ts)} verts {len(vs)} min {P.min(0).round(4)} max {P.max(0).round(4)}')
    J, W = d['joints'][vs], d['weights'][vs]
    tot = {}
    for j, w in zip(J.ravel(), W.ravel()):
        if w > 0:
            tot[jn[j]] = tot.get(jn[j], 0) + w
    print('   weight sums', {k: round(v, 1) for k, v in sorted(tot.items(), key=lambda x: -x[1])[:8]})
    hw = np.where(np.array([[jn[j] == 'B_Head' for j in r] for r in J]), W, 0).sum(1)
    print('   B_Head weight min/mean', hw.min().round(3), hw.mean().round(3), 'verts <0.999:', int((hw < 0.999).sum()))
np.save(HERE / 'work' / 'face_piece_labels.npy', tl)
