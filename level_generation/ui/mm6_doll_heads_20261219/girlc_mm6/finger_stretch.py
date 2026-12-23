"""Make a hand's fingers longer: stretch the part of an arm layer below the knuckle row, downward only.

usage: python girlc_mm6/finger_stretch.py <layer.png> <out.png> --knuckles Y --scale F [--from-x X] [--ease 4]
       [--limit <mask layer>]

In the columns from --from-x on (the fingers, not the thumb beside them), rows below Y are stretched downward by F
about row Y; the stretch rises from 1 to F over --ease rows. Only along the columns, so the fingers keep their
width and sharpness. Premultiplied linear sampling; --limit caps the alpha (a masked layer stays in its outline).
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--knuckles', type=float, required=True)
parser.add_argument('--scale', type=float, required=True)
parser.add_argument('--from-x', type=int, default=0)
parser.add_argument('--ease', type=float, default=4)
parser.add_argument('--limit')
args = parser.parse_args()

pixels = np.asarray(Image.open(args.layer).convert('RGBA')).astype(np.float64)
h, w = pixels.shape[:2]
alpha = pixels[..., 3] / 255
premultiplied = np.dstack([pixels[..., :3] * alpha[..., None], alpha])
y0 = args.knuckles
ys = np.arange(h, dtype=np.float64)
# the source row of each output row: the stretch factor eases from 1 to F, integrated so the rows stay in order


def factor(u):
    t = np.clip((u - y0) / args.ease, 0, 1)
    return 1 + (args.scale - 1) * t * t * (3 - 2 * t)


src = ys.copy()
for i, y in enumerate(ys):
    if y > y0:
        u = np.linspace(y0, y, 129)
        src[i] = y0 + np.trapezoid(1 / factor(u), u)
result = pixels.copy()
for x in range(args.from_x, w):
    column = np.stack([np.interp(src, ys, premultiplied[:, x, c], right=0) for c in range(4)], axis=1)
    a = column[:, 3]
    colour = column[:, :3] / np.maximum(a[:, None], 1e-6)
    below = ys > y0
    result[below, x, :3] = np.where(a[below, None] > 1e-3, colour[below], 0)
    result[below, x, 3] = a[below] * 255
if args.limit:
    limit = np.asarray(Image.open(args.limit).convert('RGBA')).astype(np.float64)[..., 3]
    cut = result[..., 3] > limit + 5
    print('limit cut', int(cut.sum()), 'pixels')
    result[..., 3] = np.minimum(result[..., 3], limit)
result[result[..., 3] <= 0] = 0
Image.fromarray(np.clip(np.rint(result), 0, 255).astype(np.uint8), 'RGBA').save(args.out)
