#!/usr/bin/env python3
"""T -> R phase, lane B1: the geometry under a face's mouth (a sculpted goatee welded into the head surface), to size
a beard fix: per 1 cm height band below the mouth pieces, the triangle count and the forward extent (z) of the
head piece's triangles near the centre line (|x| < --half), against the neck's z at the same height.
Usage: t2r_chin_probe.py <family> <head piece> <mouth piece> [<mouth piece> ...] [--half 0.04]"""
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
args = [x for x in sys.argv[1:] if not x.startswith('--')]
half = float(sys.argv[sys.argv.index('--half') + 1]) if '--half' in sys.argv else 0.04
if '--half' in sys.argv:
    args.remove(sys.argv[sys.argv.index('--half') + 1])
family, head, mouth = args[0], int(args[1]), [int(x) for x in args[2:]]
d = np.load(CREATURES / f'rob_{family}_claude' / 'work' / 'lod0_before.npz', allow_pickle=True)
tri, pos = d['tri'], d['pos']
wt = d['weld'][tri]
n = int(d['weld'].max()) + 1
rr = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cc = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rr)), (rr, cc)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
cen = pos[tri].mean(1)
mo = np.isin(tl, mouth)
my = cen[mo, 1].min()
print('mouth pieces y', round(float(cen[mo, 1].min()), 3), '-', round(float(cen[mo, 1].max()), 3),
      'z max', round(float(pos[tri[mo]][..., 2].max()), 3))
hp = (tl == head) & (np.abs(cen[:, 0]) < half)
for k in range(0, 14):
    y1, y0 = my - 0.01 * k, my - 0.01 * (k + 1)
    m = hp & (cen[:, 1] < y1) & (cen[:, 1] >= y0)
    if m.any():
        print(f'y {y0:.3f}-{y1:.3f} tris {int(m.sum()):4d} z max {pos[tri[m]][..., 2].max():+.3f} '
              f'z min {pos[tri[m]][..., 2].min():+.3f}')
