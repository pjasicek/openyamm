"""Fit a free doll body into the original outline by moving its sides inward instead of cutting them.

usage: python warp_fit.py <character row> <free body.png> <out.png> --rows y0,y1 [--pad 24] [--center 60]
       [--fade 12] [--sides left,right]

Per row of the unpadded body between --rows, where the free body's left or right edge (alpha >= 128) reaches past
the original body's, the pixels between that edge and --center are stretched back so the edge lands on the original
one (a horizontal remap; the shape is kept, a little narrower). The shift is smoothed over rows and eased to 0 over
--fade rows at both ends, so nothing steps. conform.py fit afterwards cuts what is still outside.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import conform
import poses

parser = argparse.ArgumentParser()
parser.add_argument('row', type=int)
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--rows', required=True)
parser.add_argument('--pad', type=int, default=24)
parser.add_argument('--center', type=float, default=60)
parser.add_argument('--fade', type=int, default=12)
parser.add_argument('--sides', default='left,right')
args = parser.parse_args()

names = poses.assets(args.row)
old = np.asarray(conform.original(names['bod']))[..., 3] > 0
free = np.asarray(Image.open(args.body).convert('RGBA')).astype(np.float64)
body = free[args.pad:]
h, w = old.shape
y0, y1 = (int(v) for v in args.rows.split(','))
solid = body[..., 3] >= 128


def edges(mask):
    left = np.full(h, np.nan)
    right = np.full(h, np.nan)
    for y in range(h):
        xs = np.nonzero(mask[y])[0]
        if len(xs):
            left[y], right[y] = xs[0], xs[-1] + 1
    return left, right


fl, fr = edges(solid)
ol, orr = edges(old)
rows = np.arange(h)
ease = np.clip(np.minimum(rows - y0, y1 - rows) / max(args.fade, 1), 0, 1)
shift_l = np.where(np.isnan(fl) | np.isnan(ol), 0, np.maximum(ol - fl, 0)) * ease
shift_r = np.where(np.isnan(fr) | np.isnan(orr), 0, np.maximum(fr - orr, 0)) * ease
shift_l = ndimage.gaussian_filter1d(shift_l, 2) * ease
shift_r = ndimage.gaussian_filter1d(shift_r, 2) * ease
sides = args.sides.split(',')
if 'left' not in sides:
    shift_l[:] = 0
if 'right' not in sides:
    shift_r[:] = 0
c = args.center
x = np.arange(w, dtype=np.float64)
src_x = np.tile(x, (h, 1))
for y in range(h):
    if shift_l[y] > 0 and not np.isnan(fl[y]):
        new_edge = fl[y] + shift_l[y]
        part = x < c
        # x in [new_edge, c] reads from [fl, c]; left of new_edge reads from outside (transparent)
        src_x[y, part] = c - (c - x[part]) * (c - fl[y]) / max(c - new_edge, 1e-3)
    if shift_r[y] > 0 and not np.isnan(fr[y]):
        new_edge = fr[y] - shift_r[y]
        part = x >= c
        src_x[y, part] = c + (x[part] - c) * (fr[y] - c) / max(new_edge - c, 1e-3)
alpha = body[..., 3:] / 255
pre = np.dstack([body[..., :3] * alpha, body[..., 3:]])
coords = [np.broadcast_to(rows[:, None].astype(float), (h, w)), src_x]
warped = np.dstack([ndimage.map_coordinates(pre[..., k], coords, order=1, cval=0) for k in range(4)])
a = warped[..., 3:] / 255
rgb = np.where(a > 0, warped[..., :3] / np.maximum(a, 1e-6), 0)
result = free.copy()
result[args.pad:] = np.dstack([rgb, warped[..., 3:]])
print('max shift left', round(float(shift_l.max()), 1), 'right', round(float(shift_r.max()), 1))
Image.fromarray(result.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
