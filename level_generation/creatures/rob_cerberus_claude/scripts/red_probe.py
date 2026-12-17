"""Red texels on the head (hue <= 20 or >= 330, saturation > S, value > V), grouped by 2 cm cells of position, to find
the eyes apart from the mouth and inner ears. Usage: red_probe.py <2K png> [S V]"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
hsv = np.asarray(Image.open(sys.argv[1]).convert('HSV'), np.float64)
S0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45
V0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
r = np.load(HERE / 'work' / 'raster2048.npz')
lay = np.load(HERE / 'work' / 'layout.npz')
tri, bary = r['tri_id'], r['bary']
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
sel = (tri >= 0) & ((H <= 20) | (H >= 330)) & (Sa > S0) & (V > V0)
ys, xs = np.nonzero(sel)
P = (lay['xyz'][tri[ys, xs]] * bary[ys, xs][:, :, None]).sum(1)
cells = Counter(tuple((np.round(p / 0.02) * 0.02).round(2)) for p in P)
print('texels', len(P))
for c, k in cells.most_common(40):
    print(c, k)
