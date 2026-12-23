"""Give the skin inside canvas boxes the hue of a reference patch of skin, its light and shade kept (girlb, 2026-12-21:
the arms were orange beside the shoulder and the belly).

usage: python skin_tone.py <character row> <layer dir> --reference x0,y0,x1,y1 --box key:x0,y0,x1,y1 ...
       [--strength 1] [--feather 8] [--per-pixel]

The reference is the body's median skin colour in that box. Per box the layer's skin pixels keep their brightness and
take the reference's ratio of red to green to blue (a power curve per channel through the box's own median, so shadows
stay darker and redder). With --per-pixel every pixel gets the
reference's hue at its own brightness (a patch of mixed pale, yellow and grey skin becomes one tone).
Eased in over --feather px at the box's border. In place.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import conform
import poses


def skin(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (r > 40) & (r > g) & (g >= b) & (g > 0.45 * r) & (b > 0.28 * r) & (b < 0.92 * r)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--reference', required=True)
    parser.add_argument('--box', nargs='+', required=True)
    parser.add_argument('--strength', type=float, default=1)
    parser.add_argument('--feather', type=int, default=8)
    parser.add_argument('--per-pixel', action='store_true')
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    points = poses.geometry(args.row)

    def cut(key, text):
        x0, y0, x1, y1 = (int(v) for v in text.split(','))
        ox, oy = points[key][0] * 2, points[key][1] * 2
        return max(x0 - ox, 0), max(y0 - oy, 0), x1 - ox, y1 - oy

    layers = {key: np.asarray(poses.layer(names, key, args.layer_dir)).astype(float) for key in names}
    x0, y0, x1, y1 = cut('bod', args.reference)
    patch = layers['bod'][y0:y1, x0:x1]
    reference = np.median(patch[(patch[..., 3] > 200) & skin(patch)][:, :3], 0)
    light = np.array([0.3, 0.59, 0.11])
    for item in args.box:
        key, text = item.split(':')
        x0, y0, x1, y1 = cut(key, text)
        part = layers[key][max(y0, 0):y1, max(x0, 0):x1]
        mask = (part[..., 3] > 0) & skin(part)
        own = np.median(part[mask & (part[..., 3] > 200)][:, :3], 0)
        target = reference * (own @ light) / (reference @ light)
        print(key, 'median', own.round(), '->', target.round())
        toned = part[..., :3] * target / own
        if args.per_pixel:
            level = part[..., :3] @ light
            mask &= level > 70
            hue = reference / (reference @ light)
            deep = np.clip(level / (reference @ light), 0.3, 1)[..., None] ** np.array([-0.12, 0.05, 0.12])
            toned = level[..., None] * hue * deep
            toned[..., 0] = np.minimum(toned[..., 0], 252)
        toned *= ((part[..., :3] @ light) / np.maximum(toned @ light, 1))[..., None]
        h, w = mask.shape
        ys, xs = np.mgrid[0:h, 0:w]
        edge = np.minimum.reduce([ys + 1, xs + 1, h - ys, w - xs]) / args.feather
        weight = ndimage.gaussian_filter(mask.astype(float), 0.8) * mask * np.clip(edge, 0, 1) * args.strength
        part[..., :3] += (toned - part[..., :3]) * weight[..., None]
    for key, layer in layers.items():
        Image.fromarray(np.clip(np.round(layer), 0, 255).astype(np.uint8), 'RGBA').save(
            f'{args.layer_dir}/{names[key]}.png')


if __name__ == '__main__':
    main()
