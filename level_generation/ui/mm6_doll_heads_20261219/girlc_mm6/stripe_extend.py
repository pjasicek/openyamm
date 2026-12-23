"""Run a thin stripe (a belt's silver line) on to the edge where it stops short, copying its last good column.

usage: python girlc_mm6/stripe_extend.py <layer.png> <out.png> --from X,Y --to X2 [--slope S] [--half 2]
       [--shade 1.0,0.95,...]

The column X around row Y (the stripe's middle there, sub-pixel) is the profile, rows Y-half..Y+half. It is copied
to every column from X towards X2 (inclusive), shifted by --slope rows per column and resampled, so the stripe keeps
its angle; --shade multiplies the copied colour per column (the belt darkens toward its edge). Only where the layer
is opaque; the alpha stays.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--from', dest='start', required=True)
parser.add_argument('--to', type=int, required=True)
parser.add_argument('--slope', type=float, default=0.0)
parser.add_argument('--half', type=int, default=2)
parser.add_argument('--shade', default='')
args = parser.parse_args()

pixels = np.asarray(Image.open(args.layer).convert('RGBA')).astype(np.float64)
x0, y0 = (float(v) for v in args.start.split(','))
x0 = int(x0)
step = 1 if args.to > x0 else -1
shades = [float(v) for v in args.shade.split(',')] if args.shade else []
rows = np.arange(pixels.shape[0], dtype=np.float64)
profile = pixels[:, x0, :3]
out = pixels.copy()
for i, x in enumerate(range(x0 + step, args.to + step, step)):
    shift = args.slope * (x - x0)
    shade = shades[i] if i < len(shades) else (shades[-1] if shades else 1.0)
    for y in range(int(np.floor(y0 + shift)) - args.half, int(np.ceil(y0 + shift)) + args.half + 1):
        if pixels[y, x, 3] < 128:
            continue
        source = y - shift
        colour = np.array([np.interp(source, rows, profile[:, c]) for c in range(3)])
        out[y, x, :3] = colour * shade
Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8), 'RGBA').save(args.out)
