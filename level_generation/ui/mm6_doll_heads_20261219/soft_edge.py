"""Take the pixel stairs off a doll's outer outline: the edge fades over two pixels, inside the original outline only.

usage: python soft_edge.py <character row> <layer dir> [--sigma 1.4]

A layer's alpha becomes at most a smooth step over its blurred shape, only where the outline of the composed pose lies
against the backdrop in every pose that shows the layer; joints between layers stay opaque. Alpha never grows. In
place. Colours of the outer pixels come from two pixels further in, so no dark or light fringe shows.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import check_doll
import conform
import poses

parser = argparse.ArgumentParser()
parser.add_argument('row', type=int)
parser.add_argument('layer_dir')
parser.add_argument('--sigma', type=float, default=1.4)
args = parser.parse_args()
names = poses.assets(args.row)
poses.BODY_POINT = conform.original_points(args.row)
points = poses.geometry(args.row)
layers = {key: np.asarray(poses.layer(names, key, args.layer_dir)).astype(float) for key in names}
placed = {key: check_doll.place(Image.fromarray(layer.astype(np.uint8), 'RGBA'), points[key])[..., 3] / 255.0
          for key, layer in layers.items()}
free, limit = {}, {}
for pose, arms in poses.POSES.items():
    keys = ('bod',) + arms
    whole = np.max([placed[key] for key in keys], 0)
    outside = ndimage.binary_opening(whole < 0.5, iterations=1) | (whole < 0.02)
    soft = np.clip((ndimage.gaussian_filter((whole > 0.5).astype(float), args.sigma) - 0.28) / 0.5, 0, 1)
    soft = soft * soft * (3 - 2 * soft)
    rim = ndimage.distance_transform_edt(~outside) <= 3
    for key in keys:
        others = np.max([placed[k] for k in keys if k != key] or [whole * 0], 0) > 0.02
        near = rim & ~ndimage.binary_dilation(others, iterations=3)
        free[key] = free.get(key, near) & near
        limit[key] = np.maximum(limit.get(key, 0), soft)
for key, layer in layers.items():
    ax, ay = points[key][0] * 2, points[key][1] * 2
    h, w = layer.shape[:2]
    view = (slice(ay, ay + h), slice(ax, ax + w))
    f, l = free[key][view], limit[key][view]
    h, w = f.shape
    alpha = layer[:h, :w, 3]
    inner = ndimage.distance_transform_edt(alpha > 128) > 1.5
    near = ndimage.distance_transform_edt(~inner, return_distances=False, return_indices=True)
    outer = f & ~inner & (alpha > 0) & (ndimage.distance_transform_edt(~inner) < 4)
    filled = layer[near[0], near[1], :3]
    smooth = np.stack([ndimage.gaussian_filter(filled[..., i], 0.9) for i in range(3)], -1)
    layer[:h, :w, :3][outer] = smooth[outer]
    alpha[f] = np.minimum(alpha[f], l[f] * 255)
    Image.fromarray(layer.round().clip(0, 255).astype(np.uint8), 'RGBA').save(f'{args.layer_dir}/{names[key]}.png')
