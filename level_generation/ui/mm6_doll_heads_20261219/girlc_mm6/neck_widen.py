"""Widen a doll's neck under the portrait chin to the portrait's own neck width (it covers the hair beside it).

usage: python girlc_mm6/neck_widen.py <body.png> <out.png> --rows y0,y1 --width W [--centre X] [--ease 6]
In each body row from y0 to y1 the neck (the run of skin around --centre) is stretched horizontally about its middle
to W px, or kept where it is wider; the stretch eases in and out over --ease rows at both ends. A pixel only changes
where the body is opaque already, so the outline never grows. Colours are sampled linearly from the old neck.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--rows', required=True)
parser.add_argument('--width', type=float, required=True)
parser.add_argument('--centre', type=int, default=67)
parser.add_argument('--ease', type=int, default=6)
args = parser.parse_args()
a = np.asarray(Image.open(args.body).convert('RGBA')).astype(float)
out = a.copy()
r, g, b = a[..., 0], a[..., 1], a[..., 2]
skin = (r - b > 25) & (r > 110) & (g > 0.5 * r) & (a[..., 3] > 200)
y0, y1 = (int(v) for v in args.rows.split(','))
for y in range(y0, y1 + 1):
    row = skin[y]
    if not row[args.centre]:
        continue
    lo = hi = args.centre
    while lo > 0 and row[lo - 1]:
        lo -= 1
    while hi < row.size - 1 and row[hi + 1]:
        hi += 1
    w = hi - lo + 1
    t = min(1.0, (y - y0 + 1) / args.ease, (y1 - y + 1) / args.ease)
    t = t * t * (3 - 2 * t)
    target = w + max(0.0, args.width - w) * t
    if target <= w + 0.5:
        continue
    mid = (lo + hi) / 2
    s = target / w
    for x in range(int(np.floor(mid - target / 2)), int(np.ceil(mid + target / 2)) + 1):
        if x < 0 or x >= row.size or a[y, x, 3] < 200:
            continue
        sx = np.clip(mid + (x - mid) / s, lo, hi)
        x0 = int(np.floor(sx))
        f = sx - x0
        x1 = min(x0 + 1, hi)
        cover = np.clip(target / 2 + 0.5 - abs(x - mid), 0, 1)  # soft edge
        col = a[y, x0, :3] * (1 - f) + a[y, x1, :3] * f
        out[y, x, :3] = a[y, x, :3] * (1 - cover) + col * cover
    print(y, 'neck', w, '->', round(target, 1))
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(args.out)
