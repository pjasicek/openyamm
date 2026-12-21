"""Darken a layer along its right outline over a band of rows: a contact shadow where an arm lies against the body.

usage: python edge_shade.py <layer.png> <out.png> --rows y0,y1 [--width 5] [--depth 0.5] [--fade 6]

Per row the rightmost opaque pixel is found; the --width pixels left of it are multiplied by 1 - depth (at the edge)
easing to 1. --fade eases the effect in and out over that many rows at both ends of the band. Used on girlb's hanging
arm (rhd), which otherwise merged into the body and looked lit through.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--rows', required=True)
parser.add_argument('--width', type=int, default=5)
parser.add_argument('--depth', type=float, default=0.5)
parser.add_argument('--fade', type=int, default=6)
args = parser.parse_args()
y0, y1 = (int(v) for v in args.rows.split(','))
image = np.asarray(Image.open(args.layer).convert('RGBA')).copy()
colour = image[..., :3].astype(float)
for y in range(y0, y1):
    opaque = np.nonzero(image[y, :, 3] > 128)[0]
    if not len(opaque):
        continue
    edge = opaque.max()
    ramp = min(1.0, (y - y0 + 1) / args.fade, (y1 - y) / args.fade)
    for d in range(args.width):
        x = edge - d
        if x < 0 or image[y, x, 3] == 0:
            continue
        colour[y, x] *= 1 - args.depth * ramp * (1 - d / args.width) ** 1.5
image[..., :3] = np.clip(colour, 0, 255).astype(np.uint8)
Image.fromarray(image, 'RGBA').save(args.out)
