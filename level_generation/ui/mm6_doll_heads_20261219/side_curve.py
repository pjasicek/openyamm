"""Set the left or right edge of the body (or of --key, an arm layer) to a given smooth curve over some rows (a 2 px step or a slit beside an arm).

usage: python side_curve.py <character row> <layer dir> --side left --points "y:x y:x ..." [--rim 3] [--key bod]

Canvas points, x of the outermost pixel, joined by a monotone spline from the first to the last row. Pixels it adds
and the --rim outermost ones take the colour just inside. Never outside the original's outline. In place.
"""
import argparse

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator

import conform
import poses


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--side', choices=['left', 'right'], required=True)
    parser.add_argument('--points', required=True)
    parser.add_argument('--rim', type=int, default=3)
    parser.add_argument('--key', default='bod')
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    ox, oy = (2 * v for v in poses.geometry(args.row)[args.key])
    path = f'{args.layer_dir}/{names[args.key]}.png'
    image = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    original = np.asarray(conform.original(names[args.key]))[..., 3]
    points = np.array([[float(v) for v in item.split(':')] for item in args.points.split()])
    curve = PchipInterpolator(points[:, 0], points[:, 1])
    sign = 1 if args.side == 'left' else -1
    for y in range(int(points[0, 0]), int(points[-1, 0]) + 1):
        row = image[y - oy]
        covered = np.nonzero(row[:, 3] >= 128)[0]
        first = covered[0 if sign > 0 else -1]
        edge = float(curve(y)) - ox
        inside = int(round(edge)) + sign * args.rim
        colour = row[inside, :3].copy()
        for x in range(min(first, int(edge)) - 2, max(first, int(edge)) + 3):
            depth = sign * (x - edge)
            if depth < args.rim and 0 <= x < len(row):
                row[x, :3] = colour
                cover = min(max(depth + 1, 0), 1) * (original[y - oy, x] > 0)
                row[x, 3] = round(255 * cover)
                if cover == 0:
                    row[x] = 0
    Image.fromarray(np.clip(np.round(image), 0, 255).astype(np.uint8), 'RGBA').save(path)


if __name__ == '__main__':
    main()
