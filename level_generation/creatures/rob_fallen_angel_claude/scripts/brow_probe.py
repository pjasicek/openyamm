"""Head check: luma by rest height on the face front at |X| 0.025-0.05 m (the brows) and at the centre |X| < 0.014 m
(where paint_fix.py's forehead rule works), before and after the paint fixes, to find the brow band.
Usage: brow_probe.py <posmap npz> <before png> <after png>"""
import sys

import numpy as np
from PIL import Image

pos = np.load(sys.argv[1])['pos']
ok = np.isfinite(pos[..., 0])
X, Y, Z = (np.where(ok, pos[..., i], 0) for i in range(3))
W = np.array([0.299, 0.587, 0.114])
for name, p in (('before', sys.argv[2]), ('after', sys.argv[3])):
    lum = np.asarray(Image.open(p).convert('RGB'), float) @ W / 255
    print(name)
    for y in np.arange(1.58, 1.80, 0.01):
        band = ok & (Y >= y) & (Y < y + 0.01) & (Z > 0.12)
        side = band & (np.abs(X) > 0.025) & (np.abs(X) < 0.05)
        mid = band & (np.abs(X) < 0.014)
        print(f'  y {y:.2f} side luma {np.median(lum[side]) if side.any() else -1:.2f} '
              f'centre luma {np.median(lum[mid]) if mid.any() else -1:.2f} (n {mid.sum()})')
