#!/usr/bin/env python3
"""T -> R phase, lane B1: give the surface on one side of the body the paint of a well-painted piece on the other
side, mirrored in x (bind pose). Example: the corrupted angel R paint (2026-12-12): Meshy painted the -x greave as
skin while the +x greave (its own piece) came out blue and gold; the -x greave is welded into the leg, so it is
reached as the texels whose 3D point lies on the mirrored source piece.
Source samples: dense barycentric points on the source piece with their colour (from the graded image at their UV),
mirrored to -x. Target texels: covered texels of triangles outside the source piece with centroid on the other side
(x sign opposite) and inside the source's height band; each takes the inverse-distance mean of the 4 nearest source
samples, with weight 1 within --reach of the mirrored surface along its normal and over its footprint (tangential
offset under 4 mm, fading to 0 at 8 mm), so the greave's rim blends into the leg.
Reads and overwrites textures/rob_<t>_raw_graded.png (the input kept once as rob_<t>_raw_graded_premirror.png);
writes review/paint_t2r/<t>_mirror_mask.png. Run after l6_compose.py, before l6_chart_level.py.
Usage: t2r_mirror_transfer.py <family> <tier> <source piece> [--reach 0.006] [--probe]"""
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
ap.add_argument('source', type=int)
ap.add_argument('--reach', type=float, default=0.006)
ap.add_argument('--probe', action='store_true', help='print distances only, write nothing')
a = ap.parse_args()
HERE = CREATURES / f'rob_{a.family}_claude'
T = HERE / 'textures'
src = T / f'rob_{a.tier}_raw_graded.png'
keep = T / f'rob_{a.tier}_raw_graded_premirror.png'
if not keep.exists() and not a.probe:
    shutil.copyfile(src, keep)
col = np.asarray(Image.open(keep if keep.exists() else src).convert('RGB'), np.float32)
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

st = np.nonzero(tl == a.source)[0]
P = xyz[st].copy()
side = np.sign(P[:, :, 0].mean())
P[:, :, 0] *= -1  # mirrored to the other side
fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
grid = [(i / 8, j / 8) for i in range(9) for j in range(9 - i)]
sp, sn, sc = [], [], []
for u, v in grid:
    b = np.array([1 - u - v, u, v])
    sp.append((P * b[None, :, None]).sum(1))
    q = (uv[st] * b[None, :, None]).sum(1)
    x = np.clip((q[:, 0] * S).astype(int), 0, S - 1)
    y = np.clip((q[:, 1] * S).astype(int), 0, S - 1)
    sc.append(col[y, x])
    sn.append(fn)
sp, sn, sc = np.concatenate(sp), np.concatenate(sn), np.concatenate(sc)
tree = cKDTree(sp)
ylo, yhi = P[:, :, 1].min() - 0.01, P[:, :, 1].max() + 0.01

cen = xyz.mean(1)
cand = (tl != a.source) & (np.sign(cen[:, 0]) == -side) & (cen[:, 1] > ylo) & (cen[:, 1] < yhi)
if a.probe:
    tp = cen[cand]
    dist, _ = tree.query(tp)
    print('source', a.source, 'tris', len(st), 'side', side, 'band y', round(ylo, 3), round(yhi, 3))
    print('candidate tris', int(cand.sum()), 'centroid distance to mirrored source: under 3 mm',
          int((dist < 0.003).sum()), 'under 6 mm', int((dist < 0.006).sum()), 'under 12 mm', int((dist < 0.012).sum()))
    raise SystemExit
cov = tri_id >= 0
tex = np.zeros(tri_id.shape, bool)
tex[cov] = cand[tri_id[cov]]
ys, xs = np.nonzero(tex)
t = tri_id[ys, xs]
pos = (xyz[t] * bary[ys, xs][:, :, None]).sum(1)
dist, idx = tree.query(pos, k=4)
vec = pos - sp[idx[:, 0]]
s = (vec * sn[idx[:, 0]]).sum(1)
tang = np.linalg.norm(vec - s[:, None] * sn[idx[:, 0]], axis=1)
w = np.clip((0.008 - tang) / 0.004, 0, 1) * (np.abs(s) < a.reach)
c = (sc[idx] / np.maximum(dist, 1e-4)[..., None]).sum(1) / (1 / np.maximum(dist, 1e-4)).sum(1)[:, None]
out = col.copy()
out[ys, xs] = col[ys, xs] * (1 - w[:, None]) + c * w[:, None]
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(src)
mask = np.zeros(tri_id.shape, np.uint8)
mask[ys, xs] = (w * 255).astype(np.uint8)
(HERE / 'review' / 'paint_t2r').mkdir(parents=True, exist_ok=True)
Image.fromarray(mask).resize((1024, 1024)).save(HERE / 'review' / 'paint_t2r' / f'{a.tier}_mirror_mask.png')
print('MIRROR', a.family, a.tier, f'source {a.source}: texels full {int((w > 0.99).sum())}, '
      f'blended {int(((w > 0) & (w <= 0.99)).sum())}, of candidates {len(w)}')
