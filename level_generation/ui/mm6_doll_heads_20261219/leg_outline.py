"""Cut the stairs of one layer's own outline to a smooth curve inside a canvas box, also where another pose's layer
lies near (conform.py smooth leaves the alpha alone there: the hip and thigh beside the hanging hand kept the MM6
mask's 2 px steps, seen in the weapon poses).

usage: python leg_outline.py <character row> <layer dir> --key bod --box x0,y0,x1,y1 [--sigma 5] [--level 140]
       [--keep x0,y0,x1,y1]

--keep: a part of the box left alone (the elbow, which another layer continues). Only inward, the outline's rim coloured from inside, eased over 6 px at the box's border. In place.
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
    parser.add_argument('--sigma', type=float, default=5)
    parser.add_argument('--level', type=int, default=140)
    parser.add_argument('--keep')
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    ox, oy = (2 * v for v in poses.geometry(args.row)[args.key])
    path = f'{args.layer_dir}/{names[args.key]}.png'
    image = np.asarray(Image.open(path).convert('RGBA')).copy()
    alpha = image[..., 3]
    x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
    ys, xs = np.mgrid[0:alpha.shape[0], 0:alpha.shape[1]]
    edge = np.minimum.reduce([xs + ox - x0, x1 - 1 - xs - ox, ys + oy - y0, y1 - 1 - ys - oy])
    weight = np.clip((edge + 1) / 7, 0, 1)
    if args.keep:
        kx0, ky0, kx1, ky1 = (int(v) for v in args.keep.split(','))
        weight[(xs + ox >= kx0) & (xs + ox < kx1) & (ys + oy >= ky0) & (ys + oy < ky1)] = 0
    # beyond the layer's border there is nothing: a flat cut there (the knee) is rounded too
    wide = conform.smooth_alpha(np.pad(alpha, 24), args.sigma, level=args.level)[24:-24, 24:-24]
    smooth = np.minimum(alpha, wide)
    image[..., 3] = np.round(alpha * (1 - weight) + smooth * weight)
    # the outermost 2 px, mixed with the backdrop before, take the colour just inside
    inside = ndimage.distance_transform_edt(image[..., 3] >= 128)
    nearest = ndimage.distance_transform_edt(inside <= 2.5, return_distances=False, return_indices=True)
    rim = (weight > 0) & (image[..., 3] > 0) & (inside <= 2.5)
    image[rim, :3] = image[nearest[0], nearest[1], :3][rim]
    image[image[..., 3] == 0] = 0
    Image.fromarray(image, 'RGBA').save(path)


if __name__ == '__main__':
    main()
