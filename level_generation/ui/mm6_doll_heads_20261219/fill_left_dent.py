"""Even out a layer's left outline over a band of rows: dents are filled to the smoothed course of the edge (never past
the original piece) and the edge is redrawn antialiased, without the ragged partial pixels.

usage: python fill_left_dent.py <layer.png> <out.png> --asset NAME --rows y0,y1 [--sigma 2.5]

Rows are layer pixels. New pixels copy the nearest opaque pixel. Used on girlb's raised forearm (lho), whose inner
elbow edge had a small notch and a few pinholes.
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
parser.add_argument('--sigma', type=float, default=2.5)
args = parser.parse_args()
y0, y1 = (int(v) for v in args.rows.split(','))
image = np.asarray(Image.open(args.layer).convert('RGBA')).copy()
original = np.asarray(conform.original(args.asset))[..., 3]
rows = np.arange(y0, y1)
# Sub-pixel left edge per row: the first fully opaque pixel minus the coverage of the partial pixels left of it.
left = []
for y in rows:
    full = np.nonzero(image[y, :, 3] >= 250)[0].min()
    left.append(full - image[y, :full, 3].sum() / 255)
left = np.array(left)
limit = np.array([np.nonzero(original[y] > 0)[0].min() for y in rows], float)
target = np.maximum(np.minimum(left, ndimage.gaussian_filter1d(left, args.sigma, mode='nearest')), limit)
target = ndimage.gaussian_filter1d(target, 1.0, mode='nearest')
target = np.maximum(target, limit)
alpha = image[..., 3].copy()
_, (iy, ix) = ndimage.distance_transform_edt(alpha < 200, return_indices=True)
added = 0
for y, t in zip(rows, target):
    full = np.nonzero(alpha[y] >= 250)[0].min()
    for x in range(max(int(np.floor(t)) - 1, 0), full):
        coverage = int(np.clip(x + 1 - t, 0, 1) * 255)
        if image[y, x, 3] == 0 and coverage:
            image[y, x, :3] = image[iy[y, x], ix[y, x], :3]
            added += 1
        image[y, x, 3] = coverage
    # The old ragged edge now lies inside: make it opaque.
    for x in range(int(np.ceil(t)), full + 4):
        if 0 < image[y, x, 3] < 255:
            image[y, x, 3] = 255
# Pinholes inside the layer (background showing through) are closed the same way.
holes = ndimage.binary_fill_holes(image[..., 3] > 0) & (image[..., 3] == 0)
image[..., :3][holes] = image[iy[holes], ix[holes], :3]
image[..., 3][holes] = 255
print('added px', added, 'pinholes', int(holes.sum()))
Image.fromarray(image, 'RGBA').save(args.out)
