"""Lay a Qwen repaint of a box of a layer back into it: colours only, the alpha stays.

usage: python region_repaint.py <layer.png> <qwen.png> <out.png> --box x0,y0,x1,y1 [--feather 5]

<qwen.png> is a repaint of hand_input.py's picture of the same --box (the layer over a flat backdrop, scaled up).
Inside the box the layer's colours become the repaint's, eased in over --feather px at the box's inner border, so
the rest of the layer joins without a seam. The outline (alpha) is unchanged.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('qwen')
parser.add_argument('out')
parser.add_argument('--box', required=True)
parser.add_argument('--feather', type=int, default=5)
parser.add_argument('--backdrop', help='r,g,b of hand_input --bg: where the repaint shows it inside the layer, '
                                       'take the nearest painted colour (Qwen painted the figure a little smaller)')
args = parser.parse_args()

x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
layer = np.asarray(Image.open(args.layer).convert('RGBA')).astype(np.float64)
h, w = layer.shape[:2]
size = (x1 - x0, y1 - y0)
repaint = np.asarray(Image.open(args.qwen).convert('RGB').resize(size, Image.Resampling.LANCZOS), np.float64)
if args.backdrop:
    from scipy import ndimage
    bg = np.array([float(v) for v in args.backdrop.split(',')])
    big = np.asarray(Image.open(args.qwen).convert('RGB'), np.float64)
    figure = np.abs(big - bg).max(axis=2) > 18
    figure = ndimage.binary_opening(figure, iterations=2)
    _, (iy, ix) = ndimage.distance_transform_edt(~figure, return_indices=True)
    big = big[iy, ix]
    repaint = np.asarray(Image.fromarray(big.round().clip(0, 255).astype(np.uint8)).resize(size, Image.Resampling.LANCZOS),
                         np.float64)
ys, xs = np.mgrid[0:size[1], 0:size[0]]
edge = np.minimum.reduce([xs + x0, (x1 - 1 - xs - x0) + x0, ys + y0, (y1 - 1 - ys - y0) + y0]).astype(float)
# distance to the box border, but a box side on the layer's own border needs no easing
left = xs if x0 > 0 else np.full(xs.shape, 1e9)
right = (size[0] - 1 - xs) if x1 < w else np.full(xs.shape, 1e9)
top = ys if y0 > 0 else np.full(ys.shape, 1e9)
bottom = (size[1] - 1 - ys) if y1 < h else np.full(ys.shape, 1e9)
weight = np.clip(np.minimum.reduce([left, right, top, bottom]) / max(args.feather, 1), 0, 1)[..., None]
region = layer[y0:y1, x0:x1]
region[..., :3] = region[..., :3] * (1 - weight) + repaint * weight
layer[layer[..., 3] == 0] = 0
Image.fromarray(layer.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
