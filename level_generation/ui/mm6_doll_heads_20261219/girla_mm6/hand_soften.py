"""Smooth a hand's pixel-stepped outline where it lies over the body (soft_edge.py leaves joints opaque).

usage: python girla_mm6/hand_soften.py <layer.png> <out.png> --from-row Y [--sigma 1.1]
Below --from-row the alpha becomes at most a smooth step over its blurred shape: it only shrinks, the stairs fade.
Colours of the outer pixels come from two pixels further in, so no dark fringe shows.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--from-row', type=int, required=True)
parser.add_argument('--sigma', type=float, default=1.1)
args = parser.parse_args()
im = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
a = im[..., 3]
solid = a >= 128
blur = ndimage.gaussian_filter(solid.astype(float), args.sigma)
step = np.clip((blur - 0.25) / 0.5, 0, 1) * 255
rows = np.arange(a.shape[0])[:, None]
w = np.clip((rows - args.from_row) / 3, 0, 1)
new = np.minimum(a, a * (1 - w) + np.minimum(a, step) * w)
inner = ndimage.binary_erosion(solid, iterations=2)
idx = ndimage.distance_transform_edt(~inner, return_indices=True)[1]
edge = (new > 0) & ~inner
out = im.copy()
out[..., :3] = np.where(edge[..., None], im[idx[0], idx[1], :3], im[..., :3])
out[..., 3] = new
Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
