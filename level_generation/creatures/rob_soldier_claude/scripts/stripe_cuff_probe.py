"""Colours of the 4K paint near the boot tops on the outer side of the legs (bind-pose x > 0.05 or < -0.05, y in 1 cm
bins 0.18-0.34): per bin the share of red cloth, orange stripe, pale (sat < 0.45, value > 0.6) and boot brown texels.
Usage: stripe_cuff_probe.py <4K base colour png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
lay = np.load(HERE / 'work' / 'uv_rob1.npz')
img = Image.open(sys.argv[1]).convert('RGB')
S = img.width
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
P = np.zeros(cov.shape + (3,), np.float32)
P[cov] = (lay['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
hsv = np.asarray(img.convert('HSV'), np.float32)
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
red = ((H < 12) | (H > 340)) & (Sa > 0.6)
orange = (H >= 18) & (H <= 50) & (Sa > 0.5) & (V > 0.45)
pale = (Sa < 0.45) & (V > 0.6)
brown = (H >= 8) & (H <= 45) & (V <= 0.6)
outer = cov & (np.abs(P[..., 0]) > 0.05)
for y0 in np.arange(0.18, 0.345, 0.01):
    sl = outer & (P[..., 1] >= y0) & (P[..., 1] < y0 + 0.01)
    n = max(1, sl.sum())
    print(f'y {y0:.2f}: n {sl.sum():6d} red {(red & sl).sum() / n:.2f} orange {(orange & sl).sum() / n:.2f} '
          f'pale {(pale & sl).sum() / n:.2f} brown {(brown & sl).sum() / n:.2f}')
