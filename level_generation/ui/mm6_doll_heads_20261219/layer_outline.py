"""Give one layer, inside a canvas box, the original's own outline as a smooth curve, its rim and the old outline's
rim coloured from inside (the upper arm, 2026-12-20: the smoothing steps had cut it 3-4 px inside the original, in
stairs, with a light or dark rim the user saw as ragged).

usage: python layer_outline.py <character row> <layer dir> --key bod --box x0,y0,x1,y1 [--sigma 3] [--level 150]
       [--feather 4] [--rim 2] [--open bottom] [--current]

The new alpha is the original layer's alpha (--current: the layer's own) blurred by --sigma px and cut at
--level (conform.smooth_alpha), never outside the original. Pixels it newly covers, and the --rim px along the new outline, take the colour of the nearest
pixels at least --rim + 1 px inside (a soft average, so no streaks). Toward the box's border the old alpha eases
back in over --feather px, so the outline joins what lies outside the box; not at the --open sides (where another
layer takes over, which lies on the original outline too). In place.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import conform
import poses


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--key', default='bod')
    parser.add_argument('--box', required=True)
    parser.add_argument('--sigma', type=float, default=3)
    parser.add_argument('--level', type=int, default=150)
    parser.add_argument('--feather', type=int, default=4)
    parser.add_argument('--rim', type=int, default=2)
    parser.add_argument('--current', action='store_true',
                        help="smooth the layer's own outline (its width stays) instead of the original's")
    parser.add_argument('--open', nargs='*', default=[], choices=['left', 'right', 'top', 'bottom'])
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    points = poses.geometry(args.row)
    path = f'{args.layer_dir}/{names[args.key]}.png'
    layer = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    original = np.asarray(conform.original(names[args.key]))[..., 3]
    h, w = original.shape
    ox, oy = points[args.key][0] * 2, points[args.key][1] * 2
    x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
    x0, x1 = max(x0 - ox, 0), min(x1 - ox, w)
    y0, y1 = max(y0 - oy, 0), min(y1 - oy, h)

    shape = (layer[:h, :w, 3] if args.current else original).astype(np.uint8).copy()
    if 'bottom' in args.open:  # the layer ends there and another takes over: the blur must not round that end off
        shape[y1:] = shape[y1 - 1]
    smooth = conform.smooth_alpha(shape, args.sigma, level=args.level).astype(float)
    smooth[original == 0] = 0
    ys, xs = np.mgrid[0:h, 0:w]
    far = 10 ** 6
    sides = {'left': xs - x0, 'right': x1 - 1 - xs, 'top': ys - y0, 'bottom': y1 - 1 - ys}
    edge = np.minimum.reduce([np.where(d < 0, d, far) if k in args.open else d for k, d in sides.items()])
    weight = np.clip((edge + 1) / (args.feather + 1), 0, 1).astype(float)
    weight[edge < 0] = 0
    alpha = layer[:h, :w, 3].copy()
    new_alpha = alpha * (1 - weight) + smooth * weight

    # colour source: pixels solid both before and after, at least rim + 1 px inside the new outline
    solid = (new_alpha >= 250) & (alpha >= 250)
    deep = ndimage.distance_transform_edt(solid) > args.rim + 1
    support = ndimage.gaussian_filter(deep.astype(float), 2)
    nearest = ndimage.distance_transform_edt(~deep, return_distances=False, return_indices=True)
    inside = ndimage.distance_transform_edt(new_alpha >= 128)
    old_inside = ndimage.distance_transform_edt(alpha >= 128)
    # the old rim too: its pixels were mixed with the backdrop, under the new outline they read as a dotted line
    recolour = (weight > 0) & (new_alpha > 0) & ((alpha < 200) | (inside <= args.rim + 1)
                                                 | (old_inside <= args.rim + 1))
    for c in range(3):
        channel = layer[:h, :w, c]
        blurred = ndimage.gaussian_filter(channel * deep, 2) / np.maximum(support, 1e-6)
        fill = np.where(support > 0.02, blurred, channel[nearest[0], nearest[1]])
        channel[recolour] = fill[recolour]
    layer[:h, :w, 3] = new_alpha
    layer[layer[..., 3] < 1] = 0
    print('alpha changed px', int((np.abs(new_alpha - alpha) > 8).sum()), 'recoloured', int(recolour.sum()))
    Image.fromarray(np.clip(np.round(layer), 0, 255).astype(np.uint8), 'RGBA').save(path)


if __name__ == '__main__':
    main()
