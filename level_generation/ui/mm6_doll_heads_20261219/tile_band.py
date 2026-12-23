"""Rebuild a straight vertical band (the belly's gold band) from one clean stretch of itself.

usage: python tile_band.py <layer.png> <out.png> --cols x0,x1 --source y0,y1 --rows y0,y1 [--dx N] [--feather 2]
       [--top N] [--mirror]

The band's pattern repeats: its period is found in --source (rows of the layer where the band is straight and clean,
between columns --cols), and whole periods of it are laid down over --rows (--mirror: a pattern with no period, as Qwen draws it, is
laid down forth and back), moved --dx px sideways, so the band runs
straight with no step or kink; its old place becomes plain cloth. The first rows and the outer columns blend over
--feather px into what is there. Alpha stays. Layer pixels throughout.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--cols', required=True)
parser.add_argument('--source', required=True)
parser.add_argument('--rows', required=True)
parser.add_argument('--dx', type=int, default=0)
parser.add_argument('--feather', type=int, default=2)
parser.add_argument('--top', type=int, help='rows over which the band blends in at its top (default --feather)')
parser.add_argument('--mirror', action='store_true',
                    help='no period: the source is laid down forth and back (no row-to-row jump at the tile ends)')
args = parser.parse_args()

image = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
c0, c1 = (int(v) for v in args.cols.split(','))
s0, s1 = (int(v) for v in args.source.split(','))
r0, r1 = (int(v) for v in args.rows.split(','))
source = image[s0:s1, c0:c1, :3]

# the period: the row shift that best repeats the source's pattern
profile = source.mean(2)
best, period = None, None
for p in range(4, (s1 - s0) // 2 + 1):
    error = np.mean((profile[p:] - profile[:-p]) ** 2)
    if best is None or error < best:
        best, period = error, p
length = (s1 - s0) // period * period
if args.mirror:
    length = s1 - s0
print('period', period, 'tile rows', length, 'mirrored' if args.mirror else '')

out = image.copy()
# the band's old place and its new one become plain cloth first (each row's cloth just left and right of them)
# (fading in over the top rows like the band, or the top row turns to cloth: a dark line across the V's point)
top_rows = max(args.top or args.feather, 1)
for y in range(r0, r1):
    cloth = np.concatenate([image[y, c0 - 4:c0, :3], image[y, c1 + max(args.dx, 0):c1 + max(args.dx, 0) + 4, :3]])
    fade = min(1.0, (y - r0 + 1) / top_rows)
    span = slice(c0 + min(args.dx, 0), c1 + max(args.dx, 0))
    out[y, span, :3] = np.median(cloth, 0) * fade + image[y, span, :3] * (1 - fade)
width = c1 - c0
side = np.clip(np.minimum(np.arange(width), width - 1 - np.arange(width)) / max(args.feather, 1), 0, 1)
for y in range(r0, r1):
    k = (y - r0) % (2 * length if args.mirror else length)
    row = source[k if k < length else 2 * length - 1 - k]
    top = min(1.0, (y - r0 + 1) / top_rows)
    weight = (side * top)[:, None]
    target = out[y, c0 + args.dx:c1 + args.dx, :3]
    out[y, c0 + args.dx:c1 + args.dx, :3] = target * (1 - weight) + row * weight
Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8), 'RGBA').save(args.out)
