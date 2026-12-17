"""Quick look at a 2K body map on the hound layout: texels splatted orthographically by their layout position
(side: z right, y up; front: x, y; top: x, z), nearest-to-camera wins. Usage: splat_views.py <2K png> <out png>
[highlight mask png]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
img = np.asarray(Image.open(sys.argv[1]).convert('RGB').resize((2048, 2048)), np.uint8)
r = np.load(HERE / 'work' / 'raster2048.npz')
lay = np.load(HERE / 'work' / 'layout.npz')
tri, bary = r['tri_id'], r['bary']
ys, xs = np.nonzero(tri >= 0)
P = (lay['xyz'][tri[ys, xs]] * bary[ys, xs][:, :, None]).sum(1)
C = img[ys, xs]
if len(sys.argv) > 3:
    m = np.asarray(Image.open(sys.argv[3]).convert('L').resize((2048, 2048))) > 127
    C = C.copy()
    C[m[ys, xs]] = [0, 255, 0]
PX = 700   # pixels per metre
views = []
for h, v, d, sign in ((2, 1, 0, 1), (2, 1, 0, -1), (0, 1, 2, 1), (0, 1, 2, -1)):
    W, H = int(2.6 * PX), int(1.2 * PX)
    out = np.full((H, W, 3), 90, np.uint8)
    depth = np.full((H, W), -np.inf)
    u = ((P[:, h] * (sign if h == 2 else -sign)) * PX + W / 2).astype(int)
    vv = (H - 10 - P[:, v] * PX).astype(int)
    dd = P[:, d] * sign
    ok = (u >= 0) & (u < W) & (vv >= 0) & (vv < H)
    order = np.argsort(dd[ok])
    out[vv[ok][order], u[ok][order]] = C[ok][order]
    views.append(out)
sheet = np.concatenate([np.concatenate(views[:2], 1), np.concatenate(views[2:], 1)], 0)
Image.fromarray(sheet).save(sys.argv[2])
print('WROTE', sys.argv[2])
