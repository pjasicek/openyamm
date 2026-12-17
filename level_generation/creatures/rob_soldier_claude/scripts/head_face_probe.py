"""Probe of the face opening on one tier's head paint: texels outside the carried helmet and coif masks, binned by
height, with how many are skin-coloured, grey (coif-like) or dark in the Meshy paint, and where the helmet texels
dropped by head_tier_regions.py's triangle rule sit. Usage: head_face_probe.py <tier>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
t = sys.argv[1]
r = np.load(HERE / 'work' / 'head1_raster1024.npz')
b = np.load(HERE / 'work' / 'head_before.npz')
pos, tri, nrm = b['pos'], b['tri'], b['nrm']
tid, bary = r['tri_id'], r['bary']
cov = tid >= 0
P = np.zeros(cov.shape + (3,))
N = np.zeros(cov.shape + (3,))
P[cov] = (pos[tri[tid[cov]]] * bary[cov][:, :, None]).sum(1)
N[cov] = (nrm[tri[tid[cov]]] * bary[cov][:, :, None]).sum(1)
mask = np.asarray(Image.open(HERE / 'work' / 'head_mask_on_uv_head1.png').convert('RGB'), np.float64) / 255
paint = Image.open(HERE / 'textures' / f'rob_head_{t}_raw_meshy.png').convert('RGB')
hsv = np.asarray(paint.convert('HSV'), np.float64) / 255
face = cov & (mask[..., 0] < 0.5) & (mask[..., 1] < 0.5) & (N[..., 2] > 0.3)
skin = (hsv[..., 0] * 360 < 40) & (hsv[..., 1] > 0.28) & (hsv[..., 2] > 0.25)
dark = hsv[..., 2] < 0.2
grey = ~skin & ~dark
print('front-facing face texels', int(face.sum()))
for y0 in np.arange(1.66, 1.80, 0.01):
    s = face & (P[..., 1] >= y0) & (P[..., 1] < y0 + 0.01)
    if s.sum():
        print(f'y {y0:.2f}: {int(s.sum()):6d}  skin {np.mean(skin[s]):.2f} grey {np.mean(grey[s]):.2f} dark {np.mean(dark[s]):.2f}'
              f'  |x| p50 {np.median(np.abs(P[s][:, 0])):.3f}')
nt = int(tid.max()) + 1
helm = mask[..., 0]
tri_mean = np.bincount(tid[cov], weights=helm[cov], minlength=nt) / np.maximum(np.bincount(tid[cov], minlength=nt), 1)
dropped = cov & (helm > 0.5) & (tri_mean[np.maximum(tid, 0)] < 0.5)
print('dropped helmet texels', int(dropped.sum()), 'y', np.round(np.sort(P[dropped][:, 1])[::max(1, dropped.sum() // 12)], 3),
      'x', np.round(np.sort(P[dropped][:, 0])[::max(1, dropped.sum() // 12)], 3), 'z p50', np.median(P[dropped][:, 2]).round(3))
# helmet texels on the forehead (front-facing, beside the nose guard): the rivets under the brim
fore = cov & (helm > 0.5) & (N[..., 2] > 0.5) & (np.abs(P[..., 0]) > 0.015) & (np.abs(P[..., 0]) < 0.07)
for y0 in np.arange(1.70, 1.80, 0.005):
    s = fore & (P[..., 1] >= y0) & (P[..., 1] < y0 + 0.005)
    if s.sum():
        print(f'helmet forehead y {y0:.3f}: {int(s.sum()):5d} texels, z p50 {np.median(P[s][:, 2]):.3f}, '
              f'paint rgb p50 {np.median(np.asarray(paint)[s], 0)}')
# eye whites in the Meshy paint (bright, unsaturated) on front-facing face texels: their height
white = face & (hsv[..., 2] > 0.7) & (hsv[..., 1] < 0.2)
print('eye-white texels', int(white.sum()), 'y p5/p50/p95', np.percentile(P[white][:, 1], [5, 50, 95]).round(3) if white.sum() else None)
sk = face & skin
print('skin y p5/p50/p95', np.percentile(P[sk][:, 1], [5, 50, 95]).round(3))
