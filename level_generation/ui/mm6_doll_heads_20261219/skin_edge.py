"""Draw the edge between skin and dark cloth inside one box of a pose as a smooth curve instead of pixel teeth.

usage: python skin_edge.py <character row> <layer dir> --pose A --key rhd --box x0,y0,x1,y1 [--sigma 2]

Canvas box. The skin's area is blurred and cut to a soft curve; along it cloth and skin (each continued from its own
nearest pixels) are mixed. Written only into --key, the pose's own layer, so the shared body stays as it is. In place.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

import conform
import poses
from arm_dress import SIZE


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--pose', required=True)
    parser.add_argument('--key', required=True)
    parser.add_argument('--box', required=True)
    parser.add_argument('--sigma', type=float, default=2)
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    points = poses.geometry(args.row)
    canvas = Image.new('RGBA', SIZE)
    for key in ('bod',) + poses.POSES[args.pose]:
        canvas.alpha_composite(poses.placed(poses.layer(names, key, args.layer_dir), points[key], SIZE))
    x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
    part = np.asarray(canvas).astype(float)[y0:y1, x0:x1]
    solid = part[..., 3] >= 250
    skin = part[..., 0] > part[..., 2] + 15
    known = ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    area = skin[known[0], known[1]]
    soft = conform.smooth_alpha((area * 255).astype(np.uint8), args.sigma, level=128) / 255
    colours = []
    for side in (area, ~area):
        deep = ndimage.binary_erosion(side, iterations=1, border_value=1) & solid
        near = ndimage.distance_transform_edt(~deep, return_distances=False, return_indices=True)
        colours.append(part[near[0], near[1], :3])
    mixed = colours[0] * soft[..., None] + colours[1] * (1 - soft[..., None])
    band = ndimage.binary_dilation(area, iterations=3) & ndimage.binary_dilation(~area, iterations=3) & solid
    path = f'{args.layer_dir}/{names[args.key]}.png'
    layer = np.asarray(Image.open(path).convert('RGBA')).copy()
    ox, oy = points[args.key][0] * 2, points[args.key][1] * 2
    for y, x in zip(*np.nonzero(band)):
        py, px = y + y0 - oy, x + x0 - ox
        if 0 <= py < layer.shape[0] and 0 <= px < layer.shape[1]:
            layer[py, px] = (*np.round(mixed[y, x]).astype(np.uint8), 255)
    Image.fromarray(layer, 'RGBA').save(path)


if __name__ == '__main__':
    main()
