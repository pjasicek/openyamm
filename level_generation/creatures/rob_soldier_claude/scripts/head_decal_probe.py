"""Probe of head_decal.py's coverage on a 3D box of the head (texels of the 1K head layout inside the box, facing dir).
Usage: head_decal_probe.py <tier> x0 x1 y0 y1 z0 z1 nz_sign"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
t = sys.argv[1]
x0, x1, y0, y1, z0, z1, ns = map(float, sys.argv[2:9])
r = np.load(HERE / 'work' / 'head1_raster1024.npz')
d = np.load(HERE / 'work' / f'head_decal_{t}.npz')
b = np.load(HERE / 'work' / 'head_before.npz')
pos, tri, nrm = b['pos'], b['tri'], b['nrm']
tid, bary = r['tri_id'], r['bary']
cov = tid >= 0
P = np.zeros(cov.shape + (3,))
N = np.zeros(cov.shape + (3,))
P[cov] = (pos[tri[tid[cov]]] * bary[cov][:, :, None]).sum(1)
N[cov] = (nrm[tri[tid[cov]]] * bary[cov][:, :, None]).sum(1)
sel = cov & (P[..., 0] > x0) & (P[..., 0] < x1) & (P[..., 1] > y0) & (P[..., 1] < y1) & (P[..., 2] > z0) & (P[..., 2] < z1) \
    & (N[..., 2] * ns > 0.3)
print('texels', int(sel.sum()))
for k in ('coif', 'cvg', 'alpha'):
    v = d[k][sel]
    print(k, 'p10/p50/p90', np.percentile(v, [10, 50, 90]).round(2))
ys, xs = np.nonzero(sel)
print('texel box', xs.min(), xs.max(), ys.min(), ys.max())
# bright texels of the Meshy paint in the box (ghosts): their coverage
from PIL import Image  # noqa: E402
paint = np.asarray(Image.open(HERE / 'textures' / f'rob_head_{t}_raw_meshy.png').convert('L'), np.float64)
hi = sel & (paint > np.percentile(paint[sel], 97))
print('bright texels', int(hi.sum()))
for k in ('coif', 'cvg', 'alpha'):
    print(' bright', k, 'p10/p50/p90', np.percentile(d[k][hi], [10, 50, 90]).round(2))
print(' bright y p50', np.median(P[hi][:, 1]).round(3), 'z p50', np.median(P[hi][:, 2]).round(3))
