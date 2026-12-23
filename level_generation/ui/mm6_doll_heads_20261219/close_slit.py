"""Close narrow slits between two parts of a layer row by row (girlc's hip hand, 2026-12-20: the jeans showed through
a slit between thumb and fingers, the user saw the hand as broken).

usage: python close_slit.py <layer.png> <out.png> --box x0,y0,x1,y1 [--most 5]

Layer coordinates. In each row of the box, a gap of at most --most px between two opaque runs (alpha >= 200)
becomes opaque, its colour running linearly from the pixel left of the gap to the one right of it. Run before a
redraw: the repaint gives the closed hand its shading.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--box', required=True)
parser.add_argument('--most', type=int, default=5)
args = parser.parse_args()

layer = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
closed = 0
for y in range(y0, y1):
    solid = np.nonzero(layer[y, x0:x1, 3] >= 200)[0] + x0
    for left, right in zip(solid[:-1], solid[1:]):
        if 1 < right - left <= args.most + 1:
            for x in range(left + 1, right):
                t = (x - left) / (right - left)
                layer[y, x, :3] = layer[y, left, :3] * (1 - t) + layer[y, right, :3] * t
                layer[y, x, 3] = 255
                closed += 1
print('closed px', closed)
Image.fromarray(np.clip(np.round(layer), 0, 255).astype(np.uint8), 'RGBA').save(args.out)
