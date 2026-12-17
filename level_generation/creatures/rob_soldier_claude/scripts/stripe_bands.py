"""Trouser stripe bands of the 4K paint, in 3D: per leg (bind-pose x sign) and height slice, the angle of each stripe
texel round the leg's centre (0 = straight out to the side, + toward the front), clustered into bands. Prints per leg
the bands' mean angle, width, texel count and colour (mean, spread), to tell the clean stripe from its ghost.
Usage: stripe_bands.py <4K base colour png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
lay = np.load(HERE / 'work' / 'uv_rob1.npz')
img = np.asarray(Image.open(sys.argv[1]).convert('RGB'))
S = img.shape[0]
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
P = np.zeros(cov.shape + (3,), np.float32)
P[cov] = (lay['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
hsv = np.asarray(Image.fromarray(img).convert('HSV'), np.float32)
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
leg = cov & (P[..., 1] > 0.12) & (P[..., 1] < 0.80)
stripe = leg & (H >= 18) & (H <= 50) & (Sa > 0.5) & (V > 0.45)
for side, name in ((1, 'left (+x)'), (-1, 'right (-x)')):
    L = leg & (P[..., 0] * side > 0.02)
    st = stripe & L
    ang_all = []
    for y0 in np.arange(0.12, 0.80, 0.04):
        sl = L & (P[..., 1] >= y0) & (P[..., 1] < y0 + 0.04)
        if sl.sum() < 100:
            continue
        c = P[sl].mean(0)
        ss = st & sl
        if not ss.any():
            continue
        d = P[ss] - c
        ang = np.degrees(np.arctan2(d[:, 2], d[:, 0] * side))
        ang_all.append(np.c_[np.full(len(ang), y0), ang, img[ss]])
    if not ang_all:
        print(name, 'no stripe')
        continue
    A = np.concatenate(ang_all)
    hist, edges = np.histogram(A[:, 1], bins=72, range=(-180, 180))
    print(name, 'stripe texels', len(A))
    print('  angle histogram (5 deg bins, count > 0):',
          ' '.join(f'{edges[i]:+.0f}:{hist[i]}' for i in range(72) if hist[i] > len(A) * 0.01))
