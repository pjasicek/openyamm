"""Light the standing leg (right in the picture) across its whole silhouette, as a leg seen from the front, so a
repaint sees its true width (its outer half was nearly as dark as the backdrop and read as background).

usage: python girla_mm6/leg_lift.py <body.png> <out.png> [--rows y0,y1]
Layer rows (default 330-560), the rightmost opaque run of each row; where the other leg touches it (one run), the
part right of the last known inner edge. Each pixel darker than a round
profile (bright in the middle, 70 % at the edges, the last two pixels 55 %) of the run's own brightest colour is
lifted to it. Alpha stays.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--rows', default='330,560')
args = parser.parse_args()
y0, y1 = (int(v) for v in args.rows.split(','))
im = np.asarray(Image.open(args.body).convert('RGBA')).astype(float)
out = im.copy()
tops = []
inner = None
for y in range(y0, y1):
    lab, n = ndimage.label(im[y, :, 3] > 128)
    if n == 0:
        continue
    run = np.flatnonzero(lab == n)
    if (n < 2 or run[0] < 60) and inner is not None:
        run = run[run >= inner]
    elif n < 2 or run[0] < 60:
        continue
    else:
        inner = run[0]
    if len(run) < 4:
        continue
    px = im[y, run, :3]
    lum = px.mean(1)
    top = px[lum >= np.percentile(lum, 80)].mean(0)
    tops.append(top)
    top = np.mean(tops[-15:], 0)
    t = (run - run[0]) / max(run[-1] - run[0], 1)
    prof = 0.7 + 0.3 * np.cos(np.pi * (t - 0.45) / 1.1)
    edge = np.minimum(run - run[0], run[-1] - run)
    prof = np.where(edge < 2, 0.55, prof)
    target = top[None, :] * prof[:, None]
    w = np.clip((target.mean(1) - lum) / np.maximum(target.mean(1), 1), 0, 1)
    w = np.clip(w * 3, 0, 1)
    out[y, run, :3] = px * (1 - w[:, None]) + target * w[:, None]
Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
