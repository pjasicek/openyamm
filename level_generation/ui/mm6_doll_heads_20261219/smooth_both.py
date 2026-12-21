"""Smooth one layer's outline both ways inside a region: dents are filled, bumps cut, never past the original outline.

usage: python smooth_both.py <row> <layer.png> <out.png> --asset NAME --region x0,y0,x1,y1 [--sigma 3] [--level 128]

The region is in layer pixels. The new alpha is the blurred alpha cut at --level (antialiased), limited to the original
piece's alpha (conform.original), so the bench mask is never left. New pixels copy the nearest opaque pixel and are
blurred with their neighbours. Used on girlb's left cup (left on the picture), where inward-only rounding left a notch.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import conform

parser = argparse.ArgumentParser()
parser.add_argument('row', type=int)
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--asset', required=True)
parser.add_argument('--region', required=True)
parser.add_argument('--sigma', type=float, default=3)
parser.add_argument('--level', type=int, default=128)
args = parser.parse_args()
x0, y0, x1, y1 = (int(v) for v in args.region.split(','))
image = np.asarray(Image.open(args.layer).convert('RGBA')).copy()
original = np.asarray(conform.original(args.asset))[..., 3].astype(float)
alpha = image[..., 3].astype(float)
blurred = ndimage.gaussian_filter(alpha, args.sigma)
target = np.clip((blurred - args.level) * 4 + 128, 0, 255)
target = np.minimum(target, original)
region = np.zeros(alpha.shape, bool)
region[y0:y1, x0:x1] = True
new_alpha = np.where(region, target, alpha)
fresh = region & (alpha == 0) & (new_alpha > 0)
_, (iy, ix) = ndimage.distance_transform_edt(alpha < 200, return_indices=True)
colour = image[..., :3].astype(float)
colour[fresh] = colour[iy[fresh], ix[fresh]]
zone = ndimage.binary_dilation(fresh, iterations=2) & ((alpha > 0) | fresh)
weight = ndimage.gaussian_filter(zone.astype(float), 1.2)
for c in range(3):
    blurred_c = ndimage.gaussian_filter(np.where(zone, colour[..., c], 0), 1.2)
    colour[..., c][fresh] = blurred_c[fresh] / np.maximum(weight[fresh], 1e-6)
image[..., :3] = np.clip(colour, 0, 255).astype(np.uint8)
image[..., 3] = new_alpha.astype(np.uint8)
image[image[..., 3] == 0] = 0
print('added px', int(fresh.sum()), 'removed px', int((region & (alpha > 0) & (new_alpha == 0)).sum()))
Image.fromarray(image, 'RGBA').save(args.out)
