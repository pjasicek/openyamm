#!/usr/bin/env python3
"""Lane L6: UV boxes of a family's eye shells (l6_head_touch.eye_texels shells) straight from work/uv_head1.npz, and
how many raster texels (work/head1_raster1024.npz tri_id) fall inside each box with an eye triangle id.
Usage: l6_eye_uv_check.py <family>"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
fam = sys.argv[1]
P = CREATURES / f'rob_{fam}_claude'
d = np.load(P / 'work' / 'uv_head1.npz', allow_pickle=True)
xyz = d['xyz']
key = np.round(xyz.reshape(-1, 3) / 1e-5).astype(np.int64)
_, vid = np.unique(key, axis=0, return_inverse=True)
vid = vid.reshape(-1, 3)
n = len(vid)
order = np.argsort(vid.ravel())
tri_of = np.repeat(np.arange(n), 3)[order]
vs = vid.ravel()[order]
same = np.nonzero(vs[1:] == vs[:-1])[0]
k, lab = connected_components(coo_matrix((np.ones(len(same)), (tri_of[same], tri_of[same + 1])), shape=(n, n)),
                              directed=False)
tid = np.load(P / 'work' / 'head1_raster1024.npz')['tri_id']
print('raster tri ids', int(tid.max()) + 1, 'layout tris', n)
for c in range(k):
    sel = np.nonzero(lab == c)[0]
    if len(sel) > 400:
        continue
    uv = d['uv'][sel].reshape(-1, 2)
    px = uv * 1024
    print(f'shell {c}: tris {len(sel)} uv x {px[:, 0].min():.0f}-{px[:, 0].max():.0f} y {px[:, 1].min():.0f}-'
          f'{px[:, 1].max():.0f} (flipped y {1024 - px[:, 1].max():.0f}-{1024 - px[:, 1].min():.0f}); raster texels '
          f'{int(np.isin(tid, sel).sum())}')
    ys, xs = np.nonzero(np.isin(tid, sel))
    if len(xs):
        print(f'   raster box x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}')
