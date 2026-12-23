"""Stray pixels of one colour class inside a canvas box take the colour of the nearest good pixels round them (left
over backdrop on a fist, grey on a boot, skin beside a bodice).

usage: python repair_colour.py <character row> <layer dir> --key bod --box x0,y0,x1,y1
       --bad grey|notskin|skin|red|dim|notred

grey: hardly any colour; notskin: whatever is no skin; skin; red: velvet; dim: no
skin or shaded skin (a lit upper edge). Alpha stays. In place.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import conform
import poses


def bad_pixels(rgb, kind):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    skin = (r > 95) & (r > 1.18 * g) & (g > 1.05 * b) & (g > 0.5 * r)
    if kind == 'grey':
        return (rgb.max(2) - rgb.min(2) < 22 + 0.1 * rgb.max(2)) & (rgb.max(2) > 45)
    if kind == 'notred':
        return r < 1.7 * rgb[..., 1] + 4
    if kind == 'dim':
        return ~skin | (r < 165)
    if kind == 'red':
        return (r > 40) & (g < 0.3 * r)
    return skin if kind == 'skin' else ~skin


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--key', default='bod')
    parser.add_argument('--box', required=True)
    parser.add_argument('--bad', choices=['grey', 'notskin', 'skin', 'red', 'dim', 'notred'], required=True)
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    ox, oy = (2 * v for v in poses.geometry(args.row)[args.key])
    x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
    path = f'{args.layer_dir}/{names[args.key]}.png'
    layer = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    part = layer[max(y0 - oy, 0):y1 - oy, max(x0 - ox, 0):x1 - ox]
    bad = (part[..., 3] > 0) & bad_pixels(part[..., :3], args.bad)
    good = (part[..., 3] > 200) & ~ndimage.binary_dilation(bad)
    nearest = ndimage.distance_transform_edt(~good, return_distances=False, return_indices=True)
    filled = part[nearest[0], nearest[1], :3]
    filled = np.stack([ndimage.gaussian_filter(filled[..., c], 0.8) for c in range(3)], 2)
    part[bad, :3] = filled[bad]
    Image.fromarray(np.clip(np.round(layer), 0, 255).astype(np.uint8), 'RGBA').save(path)
    print(args.key, args.bad, int(bad.sum()), 'px')


if __name__ == '__main__':
    main()
