"""Peel grey background left on a layer's outline: grey pixels touching the outside become transparent, in rounds.

usage: python peel_grey.py <layer.png> <out.png> --rows y0,y1 [--rounds 5] [--spread 16]

Grey: the channels within --spread of each other and of middle lightness (Qwen's flat grey backdrop). Only pixels
reachable from the outside through grey go, so grey inside the figure (pearls, silver studs) stays. Inward only.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--rows', required=True)
parser.add_argument('--rounds', type=int, default=5)
parser.add_argument('--spread', type=float, default=16)
parser.add_argument("--dark", type=float, default=55)
parser.add_argument('--dull', type=float, help='also peel dark dull pixels: (max-min)/max below this, max below 130 '
                                             '(fill colour smeared sideways next to saturated hair)')
args = parser.parse_args()

y0, y1 = (int(v) for v in args.rows.split(','))
a = np.asarray(Image.open(args.layer).convert('RGBA')).astype(np.float64)
rgb = a[..., :3]
grey = (rgb.max(2) - rgb.min(2) < args.spread) & (rgb.mean(2) > args.dark) & (rgb.mean(2) < 190)
if args.dull:
    top = rgb.max(2)
    grey |= ((top - rgb.min(2)) / np.maximum(top, 1) < args.dull) & (top < 130) & (top > 30)
band = np.zeros(grey.shape, bool)
band[y0:y1] = True
grey &= band
peeled = 0
for _ in range(args.rounds):
    outside = a[..., 3] < 40
    edge = grey & (a[..., 3] > 0) & ndimage.binary_dilation(outside, structure=np.ones((3, 3)))
    if not edge.any():
        break
    a[edge, 3] = 0
    peeled += int(edge.sum())
a[a[..., 3] == 0] = 0
print('peeled', peeled)
Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
