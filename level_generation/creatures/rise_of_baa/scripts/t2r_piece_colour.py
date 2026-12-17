#!/usr/bin/env python3
"""T -> R phase, lane B1: per LOD0 piece in a height band, its side (x sign), triangle count, bounds and mean paint
colour in a UV-space image of the new layout (work/uv_rob1.npz), to find pieces Meshy painted wrong (e.g. a greave
painted as skin). Prints the npz keys first if --keys.
Usage: t2r_piece_colour.py <family> <image> <ymin> <ymax> [--keys]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import sparse
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
family, image, ymin, ymax = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
P = CREATURES / f'rob_{family}_claude'
d = np.load(P / 'work' / 'lod0_before.npz', allow_pickle=True)
u = np.load(P / 'work' / 'uv_rob1.npz', allow_pickle=True)
if '--keys' in sys.argv:
    print('lod0', {k: d[k].shape for k in d.files})
    print('uv', {k: u[k].shape for k in u.files})
tri, pos = d['tri'], d['pos']
weld = d['weld'] if 'weld' in d.files else np.arange(len(pos))
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
uv = u['uv'] if 'uv' in u.files else u[u.files[0]]
if uv.ndim == 2:  # per vertex
    tuv = uv[u['tri']] if 'tri' in u.files else uv[tri]
else:
    tuv = uv
im = np.asarray(Image.open(image).convert('RGB'), np.float32)
H, W = im.shape[:2]
cen = pos[tri].mean(1)
for piece in np.unique(tl):
    m = tl == piece
    c = cen[m]
    if not (ymin <= c[:, 1].mean() <= ymax):
        continue
    t = tuv[m]
    # sample at triangle centroids and at points a third of the way to each corner
    pts = np.concatenate([t.mean(1), (2 * t.mean(1)[:, None] + t).reshape(-1, 2) / 1])
    pts = np.concatenate([t.mean(1)] + [(2 * t.mean(1) + t[:, k]) / 3 for k in range(3)])
    px = np.clip((pts[:, 0] * W).astype(int), 0, W - 1)
    py = np.clip((pts[:, 1] * H).astype(int), 0, H - 1)
    col = im[py, px].mean(0).round().astype(int)
    lo, hi = pos[tri[m]].reshape(-1, 3).min(0), pos[tri[m]].reshape(-1, 3).max(0)
    print(f'piece {piece:3d} tris {m.sum():5d} x {c[:, 0].mean():+.3f} y {lo[1]:.2f}-{hi[1]:.2f} '
          f'z {lo[2]:+.2f}..{hi[2]:+.2f} rgb {tuple(col)}')
