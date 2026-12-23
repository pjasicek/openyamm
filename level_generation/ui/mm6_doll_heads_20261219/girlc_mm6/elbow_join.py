"""Fade a forearm layer's top rows into the upper arm of the body layer below it, so the seam row disappears.

usage: python girlc_mm6/elbow_join.py <forearm.png> <body.png> <out.png> --offset dx,dy [--rows 6]

--offset: the forearm layer's position in body-layer pixels (its canvas point minus the body's). In the forearm's
top --rows rows its colour runs smoothly from the body's colour below it to its own, only where the body below is
opaque. The alpha stays full, so the forearm still hides the body's end in every pose (the game scales each layer on
its own; a forearm that let the body show through would leave the underlap check's gap).
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('forearm')
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--offset', required=True)
parser.add_argument('--rows', type=int, default=6)
args = parser.parse_args()

fore = np.asarray(Image.open(args.forearm).convert('RGBA')).astype(np.float64)
body = np.asarray(Image.open(args.body).convert('RGBA')).astype(np.float64)
dx, dy = (int(v) for v in args.offset.split(','))
out = fore.copy()
for y in range(args.rows):
    t = (y + 1) / (args.rows + 1)
    ramp = t * t * (3 - 2 * t)
    for x in range(fore.shape[1]):
        by, bx = y + dy, x + dx
        if 0 <= by < body.shape[0] and 0 <= bx < body.shape[1] and body[by, bx, 3] > 250:
            out[y, x, :3] = body[by, bx, :3] * (1 - ramp) + fore[y, x, :3] * ramp
Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8), 'RGBA').save(args.out)
