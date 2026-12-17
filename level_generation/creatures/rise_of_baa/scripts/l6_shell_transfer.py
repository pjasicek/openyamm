#!/usr/bin/env python3
"""Lane L6: give an inner LOD0 piece the paint of the outer shell that covered it during Meshy's paint, before the
shell is cut (l6_cut_pieces.py). Example: the devotee base's short-hair cap (piece 14) over the bald scalp
(piece 13): Meshy painted the cap as the masters' bald scalp, while the scalp under it was hidden and came out with
hard dark lines where it poked through. Each inner texel under the shell takes the shell's colour at the nearest
shell point (dense barycentric samples with their UVs); the weight fades from 1 to 0 as the point leaves the shell's
footprint (tangential offset 2.5 -> 5 mm), so the hairline blends.
Reads and overwrites textures/rob_<t>_raw_graded.png (the input kept once as rob_<t>_raw_graded_pretransfer.png).
Run after l6_compose.py, before l6_chart_level.py.
Usage: l6_shell_transfer.py <family> <tier> <outer piece> <inner piece> [--reach 0.02]"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

CREATURES = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('tier')
ap.add_argument('outer', type=int)
ap.add_argument('inner', type=int)
ap.add_argument('--reach', type=float, default=0.02)
a = ap.parse_args()
HERE = CREATURES / f'rob_{a.family}_claude'
T = HERE / 'textures'
src = T / f'rob_{a.tier}_raw_graded.png'
keep = T / f'rob_{a.tier}_raw_graded_pretransfer.png'
if not keep.exists():
    shutil.copyfile(src, keep)
col = np.asarray(Image.open(keep).convert('RGB'), np.float32)
S = col.shape[0]
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri_id, bary = r['tri_id'], r['bary']
lay = np.load(HERE / 'work' / 'uv_rob1.npz')
uv, xyz = lay['uv'], lay['xyz']
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
w_ = d['weld']
wt = w_[d['tri']]
n = int(w_.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
assert len(tl) == len(uv), 'dump and layout triangle counts differ'
# outer shell samples: position, outward normal, colour (from its own texels at the sample's UV)
ot = np.nonzero(tl == a.outer)[0]
P = xyz[ot]
fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
if ((P.mean(1) - P.reshape(-1, 3).mean(0)) * fn).sum(1).mean() < 0:
    fn = -fn
grid = [(i / 8, j / 8) for i in range(9) for j in range(9 - i)]
sp, sn, sc = [], [], []
for u, v in grid:
    b = np.array([1 - u - v, u, v])
    sp.append((P * b[None, :, None]).sum(1))
    q = (uv[ot] * b[None, :, None]).sum(1)
    x = np.clip((q[:, 0] * S).astype(int), 0, S - 1)
    y = np.clip((q[:, 1] * S).astype(int), 0, S - 1)
    sc.append(col[y, x])
    sn.append(fn)
sp, sn, sc = np.concatenate(sp), np.concatenate(sn), np.concatenate(sc)
tree = cKDTree(sp)
# inner texels: 3D position from the raster's barycentrics
cov = tri_id >= 0
inner_tex = np.zeros(tri_id.shape, bool)
inner_tex[cov] = tl[tri_id[cov]] == a.inner
ys, xs = np.nonzero(inner_tex)
t = tri_id[ys, xs]
pos = (xyz[t] * bary[ys, xs][:, :, None]).sum(1)
dist, idx = tree.query(pos, k=4)
near = dist[:, 0] < a.reach
vec = pos - sp[idx[:, 0]]
s = (vec * sn[idx[:, 0]]).sum(1)
tang = np.linalg.norm(vec - s[:, None] * sn[idx[:, 0]], axis=1)
w = np.clip((0.005 - tang) / 0.0025, 0, 1) * near * (s < 0.002)
c = (sc[idx] / np.maximum(dist, 1e-4)[..., None]).sum(1) / (1 / np.maximum(dist, 1e-4)).sum(1)[:, None]
out = col.copy()
out[ys, xs] = col[ys, xs] * (1 - w[:, None]) + c * w[:, None]
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(src)
print('TRANSFER', a.family, a.tier, f'outer {a.outer} -> inner {a.inner}: texels full {int((w > 0.99).sum())}, '
      f'blended {int(((w > 0) & (w <= 0.99)).sum())}, of inner {len(w)}')
