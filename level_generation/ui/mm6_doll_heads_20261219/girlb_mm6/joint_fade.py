"""Fade a forearm layer's top rows from the body's upper-arm colour into its own, column by column.

usage: python girlb_mm6/joint_fade.py <arm.png> <body.png> <out.png> --arm-at X,Y --body-at X,Y [--rows 14]
                                      [--above 4]
For each column the body colour is the mean skin of the --above body rows just above the arm's top (same canvas
column; where that column has no skin there, the nearest column that has). Row 0 of the arm takes it fully, row
--rows not at all (smoothstep). Only skin pixels change (r > 120, g > 0.5 r, r - b > 25); cuffs and alpha stay.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('arm')
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--arm-at', required=True)
parser.add_argument('--body-at', required=True)
parser.add_argument('--rows', type=int, default=14)
parser.add_argument('--above', type=int, default=4)
args = parser.parse_args()
ax, ay = (int(v) for v in args.arm_at.split(','))
bx, by = (int(v) for v in args.body_at.split(','))
arm = np.asarray(Image.open(args.arm).convert('RGBA')).astype(float)
body = np.asarray(Image.open(args.body).convert('RGBA')).astype(float)


def skin(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (a[..., 3] > 200) & (r > 120) & (g > 0.5 * r) & (r - b > 25)


band = body[ay - by - args.above:ay - by]
band_skin = skin(band)
cols_ok = np.nonzero(band_skin.any(0))[0]
ref = np.zeros((arm.shape[1], 3))
for x in range(arm.shape[1]):
    u = x + ax - bx
    if not cols_ok.size or not 0 <= u < body.shape[1]:
        continue
    v = cols_ok[np.argmin(np.abs(cols_ok - u))]
    ref[x] = band[band_skin[:, v], v, :3].mean(0)
arm_skin = skin(arm)
out = arm.copy()
for y in range(min(args.rows, arm.shape[0])):
    t = y / args.rows
    w = 1 - t * t * (3 - 2 * t)
    row = arm_skin[y]
    out[y, row, :3] = arm[y, row, :3] * (1 - w) + ref[row] * w
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(args.out)
