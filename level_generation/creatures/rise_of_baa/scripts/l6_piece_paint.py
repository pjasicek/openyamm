#!/usr/bin/env python3
"""Lane L6: mean paint colour per LOD0 connected piece (from a UV-space image and the layout raster): a piece hidden
from Meshy's views comes out dark or muddy. Optionally by height band.
Usage: l6_piece_paint.py <family> <image> <piece> [<piece> ...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import sparse
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
family, image = sys.argv[1], sys.argv[2]
wanted = [int(x) for x in sys.argv[3:]]
HERE = CREATURES / f'rob_{family}_claude'
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
tri, pos, weld = d['tri'], d['pos'], d['weld']
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
im = np.asarray(Image.open(image).convert('RGB'), np.float32)
S = im.shape[0]
r = np.load(HERE / 'work' / f'raster{S}.npz')
tid = r['tri_id']
cov = tid >= 0
cen = pos[tri].mean(1)
for p in wanted:
    for lo, hi in ((1.45, 1.55), (1.55, 1.62), (1.62, 1.75)):
        tsel = (tl == p) & (cen[:, 1] >= lo) & (cen[:, 1] < hi)
        m = np.zeros(tid.shape, bool)
        m[cov] = tsel[tid[cov]]
        if m.sum() == 0:
            continue
        c = im[m].mean(0)
        print(f'piece {p} y {lo:.2f}-{hi:.2f}: tris {int(tsel.sum())} texels {int(m.sum())} mean RGB {c.round(0)}')
