"""Redraw a thin, pixel-stepped finger as a smooth tapering shape with a round tip, anti-aliased.

usage: python girla_mm6/finger_smooth.py <layer.png> <out.png> --box x0,y0,x1,y1 [--fit-from Y] [--blend 3]
In the box (x1, y1 exclusive) every row gives the finger's centre and width (its alpha summed). From --fit-from down
both are fitted with a quadratic, and the finger is drawn as discs along that centre line at eight times the size, then
averaged down: straight soft edges, a round tip where the width falls to --tip pixels. Above --fit-from + --blend the
old alpha stays; in between it fades over. Colours: the old pixel where it was solid, else the nearest solid pixel.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--box', required=True)
parser.add_argument('--fit-from', type=int)
parser.add_argument('--blend', type=int, default=3)
parser.add_argument('--tip', type=float, default=1.6)
args = parser.parse_args()
x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
fit_from = args.fit_from if args.fit_from is not None else y0
im = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
a = im[..., 3] / 255
xs = np.arange(x0, x1) + 0.5
rows, cen, wid = [], [], []
for y in range(fit_from, y1):
    w = a[y, x0:x1].sum()
    if w < 0.3:
        continue
    rows.append(y + 0.5)
    cen.append((a[y, x0:x1] * xs).sum() / w)
    wid.append(w)
rows = np.array(rows)
pc = np.polyfit(rows, cen, 2)
pw = np.polyfit(rows, wid, 2)
k = 8
ty = np.arange(fit_from, y1 + 2, 1 / k)
tw = np.polyval(pw, ty)
alive = tw >= args.tip
end = ty[alive][-1] if alive.any() else ty[0]
ty = ty[ty <= end]
tc = np.polyval(pc, ty)
tr = np.maximum(np.polyval(pw, ty), args.tip) / 2
H, W = (y1 - y0) * k, (x1 - x0) * k
gy, gx = np.mgrid[0:H, 0:W]
py = y0 + (gy + 0.5) / k
px = x0 + (gx + 0.5) / k
inside = np.zeros((H, W), bool)
for cy, cx, r in zip(ty, tc, tr):
    inside |= (py - cy) ** 2 + (px - cx) ** 2 <= r * r
cover = inside.reshape(y1 - y0, k, x1 - x0, k).mean(axis=(1, 3))
new = a.copy()
w_rows = np.clip((np.arange(y0, y1) - fit_from) / max(args.blend, 1), 0, 1)[:, None]
old = a[y0:y1, x0:x1]
new[y0:y1, x0:x1] = old * (1 - w_rows) + cover * w_rows
solid = a >= 0.9
idx = ndimage.distance_transform_edt(~solid, return_indices=True)[1]
out = im.copy()
edge = np.zeros_like(solid)
edge[y0:y1, x0:x1] = True
edge &= (new > 0) & ~solid
out[edge, :3] = im[idx[0][edge], idx[1][edge], :3]
out[..., 3] = np.round(new * 255)
out[out[..., 3] == 0, :3] = 0
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(args.out)
print('tip at row %.1f' % end)
