"""Turn the dark pixels below a line into skin taken from a lower row (alpha unchanged).

usage: python cup_tip.py <body.png> <out.png> --origin OX,OY --start x,y --slope s --cols x0,x1 --rows y0,y1
       --ref y --ref-cols x0,x1 [--dark 45] [--shade 0.7]

Coordinates are x2 canvas pixels; --origin is where the layer's top left sits on that canvas. A pixel is recoloured when
it lies within --cols/--rows, below y = start_y + (x - start_x) * slope and is darker than --dark. Used on girlb, where
the left cup of the top ran down to a pointed tip beside the arm.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--origin', required=True)
parser.add_argument('--start', required=True)
parser.add_argument('--slope', type=float, required=True)
parser.add_argument('--cols', required=True)
parser.add_argument('--rows', required=True)
parser.add_argument('--dark', type=float, default=45)
parser.add_argument('--shade', type=float, default=0.7)
parser.add_argument('--ref', type=int, required=True, help='canvas row of the skin the colours come from')
parser.add_argument('--ref-cols', type=lambda v: [int(c) for c in v.split(',')], required=True)
args = parser.parse_args()
ox, oy = (int(v) for v in args.origin.split(','))
sx, sy = (float(v) for v in args.start.split(','))
x0, x1 = (int(v) for v in args.cols.split(','))
y0, y1 = (int(v) for v in args.rows.split(','))
image = np.asarray(Image.open(args.body).convert('RGBA')).copy()
colour = image[..., :3].astype(float)
luminance = colour.mean(-1)
mask = np.zeros(image.shape[:2], bool)
for y in range(y0, y1):
    for x in range(x0, x1):
        ly, lx = y - oy, x - ox
        if image[ly, lx, 3] and y > sy + (x - sx) * args.slope and luminance[ly, lx] < args.dark:
            mask[ly, lx] = True
# Skin from the waist below (row --ref), darker toward the cup so the shadow under it stays.
ref_y = args.ref - oy
for ly, lx in zip(*np.nonzero(mask)):
    rx = min(max(lx, args.ref_cols[0] - ox), args.ref_cols[1] - ox)
    t = (ly + oy - y0) / max(y1 - y0, 1)
    colour[ly, lx] = colour[ref_y, rx] * (args.shade + (1 - args.shade) * t)
image[..., :3][mask] = np.clip(colour[mask], 0, 255).astype(np.uint8)
print('recoloured px', int(mask.sum()))
Image.fromarray(image, 'RGBA').save(args.out)
