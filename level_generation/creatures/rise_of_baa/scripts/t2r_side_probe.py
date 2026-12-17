#!/usr/bin/env python3
"""T -> R phase, lane B1: which side of a body carries which paint, in a height band: covered texels of the new layout
grouped by the side (x sign) and the facing of their triangle (front n.z > 0.5, back n.z < -0.5, else side), with
the share of blue / skin-tan / gold / dark / light texels in each group, and the facing of the head (nose = the head
vertex with the largest |z| near the centre line) so "front" is known.
Usage: t2r_side_probe.py <family> <image (2K, new layout)> <ylo> <yhi> [--piece N]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import sparse
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
family, image, ylo, yhi = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
piece = int(sys.argv[sys.argv.index('--piece') + 1]) if '--piece' in sys.argv else None
P = CREATURES / f'rob_{family}_claude'
d = np.load(P / 'work' / 'lod0_before.npz', allow_pickle=True)
lay = np.load(P / 'work' / 'uv_rob1.npz')
xyz = lay['xyz']
col = np.asarray(Image.open(image).convert('RGB'))
S = col.shape[0]
r = np.load(P / 'work' / f'raster{S}.npz')
tri_id = r['tri_id']
head = d['head_w'] > 0.5
hp = d['pos'][head]
c = hp[np.abs(hp[:, 0]) < 0.03]
print('head z range near centre line', round(float(c[:, 2].min()), 3), round(float(c[:, 2].max()), 3),
      '(the face is on the side with the larger |z|)')
fn = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
cen = xyz.mean(1)
keep = (cen[:, 1] >= ylo) & (cen[:, 1] <= yhi)
if piece is not None:
    wt = d['weld'][d['tri']]
    n = int(d['weld'].max()) + 1
    rr = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
    cc = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
    _, lab = connected_components(sparse.coo_matrix((np.ones(len(rr)), (rr, cc)), shape=(n, n)), directed=False)
    keep &= lab[wt[:, 0]] == piece
cov = tri_id >= 0
ys, xs = np.nonzero(cov)
t = tri_id[ys, xs]
m = keep[t]
ys, xs, t = ys[m], xs[m], t[m]
hsv = np.asarray(Image.fromarray(col[ys, xs][None]).convert('HSV'), np.float32)[0]
h, s, v = hsv[:, 0] * 360 / 255, hsv[:, 1] / 255, hsv[:, 2] / 255
cls = np.full(len(t), 'other', object)
cls[(h >= 200) & (h <= 265) & (s > 0.3)] = 'blue'
cls[(h >= 8) & (h < 40) & (s >= 0.2) & (s <= 0.78) & (v > 0.33)] = 'tan'
cls[(h >= 38) & (h <= 66) & (s > 0.55) & (v > 0.42)] = 'gold'
cls[v < 0.2] = 'dark'
cls[(s < 0.15) & (v > 0.6)] = 'light'
side = np.where(cen[t, 0] < 0, '-x', '+x')
face = np.where(fn[t, 2] > 0.5, 'front(+z)', np.where(fn[t, 2] < -0.5, 'back(-z)', 'side'))
for sd in ('-x', '+x'):
    for fc in ('front(+z)', 'side', 'back(-z)'):
        g = (side == sd) & (face == fc)
        if g.sum() == 0:
            continue
        shares = {k: round(100 * float((cls[g] == k).mean()), 1) for k in ('blue', 'tan', 'gold', 'dark', 'light')}
        print(sd, fc, 'texels', int(g.sum()), shares)
