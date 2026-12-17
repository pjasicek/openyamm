#!/usr/bin/env python3
"""Lane L6: list the LOD0 connected pieces above a height (bind pose) with triangle count, extent and how close each
lies under another piece (shells hidden under the skin show as dark patches where they poke through).
Usage: l6_head_shells.py <family> [ymin 1.45]"""
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

CREATURES = Path(__file__).resolve().parents[2]
family = sys.argv[1]
ymin = float(sys.argv[2]) if len(sys.argv) > 2 else 1.45
HERE = CREATURES / f'rob_{family}_claude'
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
tri, pos = d['tri'], d['pos']
weld = d['weld'] if 'weld' in d.files else np.arange(len(pos))
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
g = sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n))
_, lab = connected_components(g, directed=False)
tl = lab[wt[:, 0]]
cen = pos[tri].mean(1)
pieces = [p for p in np.unique(tl) if (cen[tl == p][:, 1] > ymin).mean() > 0.5]
print('pieces above', ymin, len(pieces))
for p in pieces:
    m = tl == p
    v = np.unique(tri[m])
    others = np.unique(tri[(tl != p) & (cen[:, 1] > ymin - 0.1)])
    dist = cKDTree(pos[others]).query(pos[v])[0] if len(others) else np.full(len(v), np.inf)
    lo, hi = pos[v].min(0), pos[v].max(0)
    print(f'piece {p}: tris {int(m.sum())} y {lo[1]:.3f}-{hi[1]:.3f} z {lo[2]:.3f}-{hi[2]:.3f} '
          f'x {lo[0]:.3f}-{hi[0]:.3f} nearest other piece p50 {1000 * np.median(dist):.1f} mm '
          f'share under 3 mm {100 * (dist < 0.003).mean():.0f} %')
# inside or outside: for each vertex of a piece, the signed offset along the nearest vertex normal of the largest piece
big = max(pieces, key=lambda p: int((tl == p).sum()))
bv = np.unique(tri[tl == big])
tree = cKDTree(pos[bv])
for p in pieces:
    if p == big:
        continue
    v = np.unique(tri[tl == p])
    dd, ii = tree.query(pos[v])
    s = ((pos[v] - pos[bv][ii]) * d['nrm'][bv][ii]).sum(1)
    print(f'piece {p} vs {big}: signed offset along its normals p10/p50/p90 '
          f'{1000 * np.percentile(s, 10):.1f}/{1000 * np.median(s):.1f}/{1000 * np.percentile(s, 90):.1f} mm, '
          f'outside share {100 * (s > 0).mean():.0f} %')
