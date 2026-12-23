"""Redraw a layer's left outline over a band of rows as one smooth curve that stays inside the original piece.

usage: python round_side.py <layer.png> <out.png> --asset NAME --rows y0,y1 [--sigma 4] [--max-x 50]

Rows are layer pixels. Per row the original piece's leftmost opaque pixel is found; that edge is blurred over rows
(sigma) and never allowed left of the original, so the new edge is a smooth curve inside the bench mask. Left of it
the alpha goes to 0, right of it (up to --max-x) to 255, antialiased; new pixels copy the nearest opaque colour, blurred.
Used on girlb's left cup (left on the picture): the mask's stairs made its outer side straight with a corner on top.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import conform

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--asset', required=True)
parser.add_argument('--rows', required=True)
parser.add_argument('--sigma', type=float, default=4)
parser.add_argument('--max-x', type=int, default=50)
args = parser.parse_args()
y0, y1 = (int(v) for v in args.rows.split(','))
image = np.asarray(Image.open(args.layer).convert('RGBA')).copy()
original = np.asarray(conform.original(args.asset))[..., 3]
pad = int(3 * args.sigma) + 1
rows = np.arange(y0 - pad, y1 + pad)
left = np.array([np.nonzero(original[y] > 0)[0].min() for y in rows], float)
edge = ndimage.gaussian_filter1d(left, args.sigma, mode='nearest')
edge = np.maximum(edge, left)
edge = np.maximum(ndimage.gaussian_filter1d(edge, args.sigma / 2, mode='nearest'), left)
alpha = image[..., 3].astype(float)
new_alpha = alpha.copy()
for y, e in zip(rows, edge):
    if not y0 <= y < y1:
        continue
    t = 1.0 if y - y0 >= 3 and y1 - y > 3 else min(y - y0 + 1, y1 - y) / 4  # ease at the band ends
    for x in range(0, args.max_x):
        coverage = np.clip(x + 1 - e, 0, 1) * 255
        new_alpha[y, x] = alpha[y, x] + (coverage - alpha[y, x]) * t
fresh = (alpha == 0) & (new_alpha > 0)
_, (iy, ix) = ndimage.distance_transform_edt(alpha < 200, return_indices=True)
colour = image[..., :3].astype(float)
colour[fresh] = colour[iy[fresh], ix[fresh]]
zone = ndimage.binary_dilation(fresh, iterations=2) & ((alpha > 0) | fresh)
weight = ndimage.gaussian_filter(zone.astype(float), 1.2)
for c in range(3):
    blurred = ndimage.gaussian_filter(np.where(zone, colour[..., c], 0), 1.2)
    colour[..., c][fresh] = blurred[fresh] / np.maximum(weight[fresh], 1e-6)
image[..., :3] = np.clip(colour, 0, 255).astype(np.uint8)
image[..., 3] = np.clip(new_alpha, 0, 255).astype(np.uint8)
image[image[..., 3] == 0] = 0
print('added', int(fresh.sum()), 'removed', int(((alpha > 0) & (new_alpha == 0)).sum()))
Image.fromarray(image, 'RGBA').save(args.out)
