"""Fill a box of a layer from its surroundings (normalized blur of the opaque pixels outside the box).

usage: python heal.py <layer.png> <out.png> --box x0,y0,x1,y1 [--sigma 4] [--grain 0.5] [--feather 0] [--bright N]

Colours only; the alpha stays. --grain keeps that share of the box's own fine detail (the pixel minus its blur), so
cloth does not turn flat; the coarse shape (a ghost hand, a smudge) goes. --feather eases the fill in over that many
px inside the box border. --bright N: only pixels more than N lighter than their blurred surroundings are replaced
(light streaks between glove fingers), each by that blur.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--box', action='append', required=True)
parser.add_argument('--sigma', type=float, default=4)
parser.add_argument('--grain', type=float, default=0.5)
parser.add_argument('--feather', type=int, default=0)
parser.add_argument('--bright', type=float)
parser.add_argument('--darker', type=float, help='only pixels more than N darker than the box mean of the other '
                                               'opaque pixels around them; each takes the nearest such pixel')
args = parser.parse_args()

layer = np.asarray(Image.open(args.layer).convert('RGBA')).astype(np.float64)
for box in args.box:
    x0, y0, x1, y1 = (int(v) for v in box.split(','))
    hole = np.zeros(layer.shape[:2], bool)
    hole[y0:y1, x0:x1] = True
    hole &= layer[..., 3] > 0
    known = (layer[..., 3] > 200) & ~hole
    fill = layer[..., :3].copy()
    sigma = args.sigma
    while True:
        weight = ndimage.gaussian_filter(known.astype(np.float64), sigma)
        if weight[hole].min() > 1e-3:
            break
        sigma *= 1.5
    for c in range(3):
        fill[..., c] = ndimage.gaussian_filter(layer[..., c] * known, sigma) / np.maximum(weight, 1e-9)
    detail = layer[..., :3] - np.dstack([ndimage.gaussian_filter(layer[..., c], 1.5) for c in range(3)])
    if args.darker is not None:
        lum = layer[..., :3].mean(2)
        opaque = layer[..., 3] > 0
        blur_w = ndimage.gaussian_filter(opaque.astype(np.float64), 3)
        blur = ndimage.gaussian_filter(lum * opaque, 3) / np.maximum(blur_w, 1e-9)
        dark = hole & (lum < blur - args.darker)
        _, (iy, ix) = ndimage.distance_transform_edt(dark | ~opaque, return_indices=True)
        layer[..., :3][dark] = layer[..., :3][iy[dark], ix[dark]]
        print('darker px', int(dark.sum()))
        continue
    if args.bright is not None:
        opaque = layer[..., 3] > 128
        weight = ndimage.gaussian_filter(opaque.astype(np.float64), 2)
        blur = np.dstack([ndimage.gaussian_filter(layer[..., c] * opaque, 2) for c in range(3)]) / np.maximum(
            weight, 1e-9)[..., None]
        light = hole & (layer[..., :3].mean(2) > blur.mean(2) + args.bright)
        light = ndimage.binary_dilation(light) & hole
        dark = blur * 0.85
        layer[..., :3][light] = dark[light]
        continue
    new = fill + args.grain * detail
    if args.feather:
        box_mask = np.zeros(hole.shape, bool)
        box_mask[y0:y1, x0:x1] = True
        ease = np.clip(ndimage.distance_transform_edt(box_mask) / args.feather, 0, 1)[..., None]
        new = layer[..., :3] * (1 - ease) + new * ease
    layer[..., :3][hole] = new[hole]
Image.fromarray(layer.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
