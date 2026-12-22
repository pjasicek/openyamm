"""Round off a doll head's outline above a row: fill its convex hull with the nearest hair colour, soft edged.

usage: python round_crown.py <body.png> <out.png> [--rows 52]

After extend_top.py the completed crown can be narrower than the hair below it, which leaves a ledge in the outline.
"""
import argparse

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import ConvexHull

parser = argparse.ArgumentParser()
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--rows', type=int, default=52)
args = parser.parse_args()

rgba = np.asarray(Image.open(args.body).convert('RGBA')).astype(np.float64)
top = rgba[:args.rows]
ys, xs = np.nonzero(top[..., 3] > 128)
points = np.column_stack([xs + 0.5, ys + 0.5])
hull = points[ConvexHull(points).vertices]
scale = 4
mask = Image.new('L', (top.shape[1] * scale, args.rows * scale))
ImageDraw.Draw(mask).polygon([tuple(p * scale) for p in hull], fill=255)
hull_alpha = np.asarray(mask.resize((top.shape[1], args.rows), Image.BOX)).astype(np.float64)
# Down to the last rows the hull must not cut into what is there; it only adds.
new_alpha = np.maximum(top[..., 3], hull_alpha)
added = new_alpha > top[..., 3] + 1
solid = top[..., 3] > 200
_, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
colour = top[..., :3].copy()
colour[added] = top[..., :3][iy[added], ix[added]]
rgba[:args.rows, ..., :3] = colour
rgba[:args.rows, ..., 3] = new_alpha
print('added px', int(added.sum()))
Image.fromarray(rgba.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
