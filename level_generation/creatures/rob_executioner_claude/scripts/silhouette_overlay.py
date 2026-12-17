#!/usr/bin/env python3
"""Front silhouette of a body npz (vertices splatted and closed) over a master's alpha, scaled sole-to-top and centred:
master only = blue, mesh only = red, both = grey. Prints per-band outline gaps (master minus mesh half-width, cm) at the
upper arms, forearms, thighs and calves. Args: <npz> <master png> <out png> [x mirror: 1 for a back view]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
d = np.load(sys.argv[1]); P = d['P']
A = np.asarray(Image.open(sys.argv[2]).convert('RGBA'))[..., 3] > 128
ys, xs = np.nonzero(A); top, bot = ys.min(), ys.max()
z0, z1 = P[:, 2].min(), P[:, 2].max(); k = (bot - top) / (z1 - z0)
cx = 0.5 * (xs.min() + xs.max())
M = np.zeros_like(A)
c = np.round(cx + P[:, 0] * k).astype(int); r = np.round(bot - (P[:, 2] - z0) * k).astype(int)
ok = (c >= 0) & (c < A.shape[1]) & (r >= 0) & (r < A.shape[0]); M[r[ok], c[ok]] = True
M = ndimage.binary_closing(ndimage.binary_dilation(M, iterations=3), iterations=6)
M = ndimage.binary_fill_holes(M)
img = np.full(A.shape + (3,), 255, np.uint8)
img[A & ~M] = (60, 110, 230); img[M & ~A] = (230, 60, 60); img[A & M] = (150, 150, 150)
Image.fromarray(img).crop((xs.min() - 20, top - 20, xs.max() + 20, bot + 20)).save(sys.argv[3])
print(f'px/unit {k:.0f}; master-only px {int((A & ~M).sum())}, mesh-only px {int((M & ~A).sum())}, IoU {(A & M).sum() / (A | M).sum():.3f}')
# per band: outer edge gaps on the figure's own right side (image left), outside the torso
for name, zlo, zhi in (('upper arm', 0.05, 0.3), ('forearm', -0.2, 0.0), ('thigh', -0.7, -0.4), ('calf', -1.15, -0.8)):
    gaps = []
    for z in np.arange(zlo, zhi, 0.02):
        row = int(round(bot - (z - z0) * k))
        a = np.nonzero(A[row])[0]; m = np.nonzero(M[row])[0]
        if len(a) and len(m):
            gaps.append(((m.min() - a.min()) + (a.max() - m.max())) / 2 / k * 100)
    print(f'{name:9s} outer-edge gap (master beyond mesh, cm, mean of both sides): {np.median(gaps):+.1f}')
