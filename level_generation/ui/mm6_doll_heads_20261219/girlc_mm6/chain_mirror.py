"""Copy one half of a necklace onto the other half, mirrored about the neck's middle.

usage: python girlc_mm6/chain_mirror.py <body.png> <out.png> --axis 66.5 --band "x:top-bottom ..." [--soft 0.5]

Each --band entry names a source column x and the rows the necklace covers there. The column's pixels from top to
bottom are copied to the mirrored column round(2 * axis - x); the row just above and below the band is blended in
by --soft, so the copy has no hard upper and lower edge. Alpha stays the body's.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--axis', type=float, required=True)
parser.add_argument('--band', required=True)
parser.add_argument('--soft', type=float, default=0.5)
args = parser.parse_args()

pixels = np.asarray(Image.open(args.body).convert('RGBA')).astype(np.float64)
result = pixels.copy()
for entry in args.band.split():
    column, rows = entry.split(':')
    x = int(column)
    top, bottom = (int(v) for v in rows.split('-'))
    target = int(round(2 * args.axis - x))
    for y in range(top - 1, bottom + 2):
        weight = 1.0 if top <= y <= bottom else args.soft
        result[y, target, :3] = pixels[y, target, :3] * (1 - weight) + pixels[y, x, :3] * weight
Image.fromarray(np.clip(np.rint(result), 0, 255).astype(np.uint8), 'RGBA').save(args.out)
