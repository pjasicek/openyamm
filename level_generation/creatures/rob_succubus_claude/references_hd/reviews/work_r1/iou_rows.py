"""IoU between base and new alpha for rows >= y0, plus per-band max outward/inward distance.
Usage: iou_rows.py <base.png> <new.png> <y0>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

base = np.asarray(Image.open(sys.argv[1]).convert('RGBA'))[..., 3] > 128
new = np.asarray(Image.open(sys.argv[2]).convert('RGBA'))[..., 3] > 128
y0 = int(sys.argv[3])
a = base.copy()
b = new.copy()
a[:y0] = False
b[:y0] = False
iou = (a & b).sum() / max(1, (a | b).sum())
dout = ndimage.distance_transform_edt(~base)
din = ndimage.distance_transform_edt(~new)
print(sys.argv[2].split('/')[-1], f'rows>={y0} iou={iou:.4f}')
ys = np.nonzero(a | b)[0]
top, bot = ys.min(), ys.max()
nb = 8
for i in range(nb):
    r0 = top + (bot - top) * i // nb
    r1 = top + (bot - top) * (i + 1) // nb
    o = dout[r0:r1][b[r0:r1] & ~a[r0:r1]]
    n = din[r0:r1][a[r0:r1] & ~b[r0:r1]]
    print(f'  rows {r0}-{r1}: new outside base max {o.max() if o.size else 0:.1f} p95 '
          f'{np.percentile(o, 95) if o.size else 0:.1f} n={o.size} | base uncovered max {n.max() if n.size else 0:.1f} '
          f'n={n.size}')
