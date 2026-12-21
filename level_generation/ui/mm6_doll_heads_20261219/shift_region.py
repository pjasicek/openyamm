"""Slide part of a layer sideways by a smooth warp (a band that sits off-centre under the neckline's point).

usage: python shift_region.py <layer.png> <out.png> --box x0,y0,x1,y1 --dx N [--ramp R] [--margin M] [--bulge] [--vertical]

Inside --box (layer pixels) each row is resampled so its content moves --dx px; the shift grows from 0 at the box's
top over --ramp rows (the band bends in instead of breaking) and fades out over --margin px towards the box's left and
right edges (the cloth beside it stretches a little, nothing is torn). --bulge: the shift is 0 at the box's top and
bottom and --dx in the middle (a sine), to curve a straight band (the neckline's edge round the breast). --vertical:
columns move down by --dx instead (the ramp runs from the box's left edge; a necklace with a step). Alpha stays.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--box', required=True)
parser.add_argument('--dx', type=float, required=True)
parser.add_argument('--ramp', type=int, default=12)
parser.add_argument('--margin', type=int, default=8)
parser.add_argument('--bulge', action='store_true')
parser.add_argument('--vertical', action='store_true')
args = parser.parse_args()

image = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
if args.vertical:
    image = image.transpose(1, 0, 2).copy()
    x0, y0, x1, y1 = y0, x0, y1, x1
out = image.copy()
xs = np.arange(x0, x1)
fade = np.clip(np.minimum(xs - x0, x1 - 1 - xs) / max(args.margin, 1), 0, 1)
for y in range(y0, y1):
    if args.bulge:
        grow = np.sin(np.pi * (y - y0 + 0.5) / (y1 - y0))
    else:
        grow = min(1.0, (y - y0 + 1) / max(args.ramp, 1))
    src = xs - args.dx * grow * fade
    lo = np.floor(src).astype(int)
    t = (src - lo)[:, None]
    row = image[y, :, :3]
    out[y, x0:x1, :3] = row[lo] * (1 - t) + row[np.minimum(lo + 1, image.shape[1] - 1)] * t
if args.vertical:
    out = out.transpose(1, 0, 2)
Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8), 'RGBA').save(args.out)
