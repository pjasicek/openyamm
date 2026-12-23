"""Give a forearm layer's top rows the colours of the same arm in another pose (canvas-aligned), fading out below.

usage: python girld_mm6/arm_top_from.py <row> <layer dir> <key> <source key> [--full 8] [--fade 16]

girld's hanging arm starts right under the sleeve in every pose, and the body's skin beside and above its top shows
in A and in B/C. The body was painted with pose A's arm (lho); lhu and lhd were lighter there, so B and C showed a
pale rectangle under the sleeve. Rows 0..--full of <key> take <source key>'s colours where both are opaque on the
canvas (points from poses.geometry), fading to the layer's own by row --fade and over the 3 px inside the source's
right outline (lho is narrower there; its rim shading would run down the arm as a dark line). In place.
"""
import argparse
import sys

sys.path.insert(0, '.')
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import conform  # noqa: E402
import poses  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument('row', type=int)
parser.add_argument('layers')
parser.add_argument('key')
parser.add_argument('source')
parser.add_argument('--full', type=int, default=8)
parser.add_argument('--fade', type=int, default=16)
args = parser.parse_args()
poses.BODY_POINT = conform.original_points(args.row)
names = poses.assets(args.row)
points = poses.geometry(args.row)
path = f'{args.layers}/{names[args.key]}.png'
layer = np.asarray(Image.open(path).convert('RGBA')).astype(float)
source = np.asarray(Image.open(f'{args.layers}/{names[args.source]}.png').convert('RGBA')).astype(float)
dx = (points[args.key][0] - points[args.source][0]) * 2
dy = (points[args.key][1] - points[args.source][1]) * 2
for y in range(args.fade):
    w_row = 1.0 if y <= args.full else (args.fade - y) / (args.fade - args.full)
    sy = y + dy
    if not 0 <= sy < source.shape[0]:
        continue
    opaque = np.nonzero(source[sy, :, 3] > 128)[0]
    if not len(opaque):
        continue
    for x in range(layer.shape[1]):
        sx = x + dx
        if 0 <= sx < source.shape[1] and layer[y, x, 3] > 0 and source[sy, sx, 3] > 128:
            # the source's own rim shading stays out where its outline lies inside the layer's
            w = w_row * np.clip((opaque[-1] - sx) / 3, 0, 1)
            layer[y, x, :3] = layer[y, x, :3] * (1 - w) + source[sy, sx, :3] * w
Image.fromarray(layer.round().astype(np.uint8), 'RGBA').save(path)
print(args.key, 'top rows from', args.source, 'offset', dx, dy)
