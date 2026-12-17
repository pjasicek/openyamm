#!/usr/bin/env python3
"""Lane L6: plot two LOD0 pieces of the head (front and side, triangles filled, depth-sorted), the outer piece in
orange, the inner in blue, so one sees where each is the visible surface.
Usage: l6_piece_plot.py <family> <outer> <inner> <out.png> [ymin 1.45]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import sparse
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
family, outer, inner, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
ymin = float(sys.argv[5]) if len(sys.argv) > 5 else 1.45
HERE = CREATURES / f'rob_{family}_claude'
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
tri, pos, weld = d['tri'], d['pos'], d['weld']
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
cen = pos[tri].mean(1)
sel = ((tl == outer) | (tl == inner)) & (cen[:, 1] > ymin)
views = ((0, 2, 1), (2, 0, 1), (2, 0, -1))
SZ = 700
sheet = Image.new('RGB', (SZ * 3, SZ), (40, 40, 40))
T0 = np.nonzero(sel)[0]
lo, hi = pos[tri[T0]].reshape(-1, 3).min(0), pos[tri[T0]].reshape(-1, 3).max(0)
span = float((hi - lo).max()) * 1.1
for k, (h, dep, sign) in enumerate(views):
    dr = ImageDraw.Draw(sheet)
    T = T0[np.argsort(sign * cen[T0, dep])]
    for t in T:
        q = pos[tri[t]]
        xs = (q[:, h] - (lo[h] + hi[h]) / 2) * (sign if h == 2 else 1)
        ys = q[:, 1] - (lo[1] + hi[1]) / 2
        pts = [(k * SZ + SZ / 2 + x / span * SZ, SZ / 2 - y / span * SZ) for x, y in zip(xs, ys)]
        dr.polygon(pts, fill=(240, 160, 48) if tl[t] == outer else (48, 112, 208), outline=(0, 0, 0))
    dr.text((k * SZ + 10, 10), ('front', 'left (+x near)', 'right (-x near)')[k] + f'  orange {outer}  blue {inner}',
            fill=(255, 255, 255))
sheet.save(out)
print('WROTE', out)
