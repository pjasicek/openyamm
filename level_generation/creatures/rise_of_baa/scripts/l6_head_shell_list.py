#!/usr/bin/env python3
"""Lane L6: connected shells of a family's head-layout triangles (work/uv_head1.npz, welded by position): triangle
count, extent and centroid, smallest first. Usage: l6_head_shell_list.py <family> [max shells]"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
fam = sys.argv[1]
d = np.load(CREATURES / f'rob_{fam}_claude' / 'work' / 'uv_head1.npz', allow_pickle=True)
xyz = d['xyz']
key = np.round(xyz.reshape(-1, 3) / 1e-5).astype(np.int64)
_, vid = np.unique(key, axis=0, return_inverse=True)
vid = vid.reshape(-1, 3)
n = len(vid)
order = np.argsort(vid.ravel())
tri_of = np.repeat(np.arange(n), 3)[order]
vs = vid.ravel()[order]
same = np.nonzero(vs[1:] == vs[:-1])[0]
g = coo_matrix((np.ones(len(same)), (tri_of[same], tri_of[same + 1])), shape=(n, n))
k, lab = connected_components(g, directed=False)
rows = []
for c in range(k):
    p = xyz[lab == c].reshape(-1, 3)
    rows.append(((lab == c).sum(), (p.max(0) - p.min(0)).round(3), p.mean(0).round(3), c))
rows.sort(key=lambda r: r[0])
for r in rows[:int(sys.argv[2]) if len(sys.argv) > 2 else 40]:
    print(f'shell {r[3]}: tris {r[0]} extent {r[1].tolist()} centroid {r[2].tolist()}')
print('shells', k)
