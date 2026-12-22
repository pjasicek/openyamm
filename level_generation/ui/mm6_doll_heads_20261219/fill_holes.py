"""Close small transparent holes inside a doll's layers (left by grey removal in hair, between neck and hair).

usage: python fill_holes.py <layer dir> [--most 60] [--row N]

In place, every png of <layer dir>: transparent or half transparent regions fully enclosed by opaque pixels, of at
most --most pixels, become opaque with the colour of the nearest opaque pixel, then lightly blurred inside the hole.
With --row, also the holes of the composed poses (check_doll.composite_holes: where the body is half transparent
next to an arm layer and neither covers the pixel): the body becomes opaque there (its outline already includes the
pixel, so the masks do not change), coloured as the median of the opaque pixels around it.
check_doll.py reports such holes as pinhole.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def holes(alpha, most=60):
    solid = alpha > 200
    enclosed = ndimage.binary_fill_holes(solid) & ~solid
    labels, count = ndimage.label(enclosed)
    sizes = ndimage.sum(enclosed, labels, range(1, count + 1))
    return np.isin(labels, 1 + np.nonzero(sizes <= most)[0])


def fill_composite(row, layer_dir):
    import check_doll
    import conform
    import poses
    names = poses.assets(row)
    poses.BODY_POINT = conform.original_points(row)
    points = poses.geometry(row)
    path = Path(layer_dir) / f'{names["bod"]}.png'
    body = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    bx, by = points['bod'][0] * 2, points['bod'][1] * 2
    for pose in 'ABC':
        layers = {key: poses.layer(names, key, layer_dir) for key in names}
        layers['bod'] = Image.fromarray(body.astype(np.uint8), 'RGBA')
        placed = {key: check_doll.place(layers[key], points[key]) for key in names}
        alpha, picture = check_doll.composite(placed, pose)
        for y, x in zip(*np.nonzero(check_doll.composite_holes(alpha))):
            if not (0 <= y - by < body.shape[0] and 0 <= x - bx < body.shape[1]) or body[y - by, x - bx, 3] == 0:
                continue
            window = (slice(y - 2, y + 3), slice(x - 2, x + 3))
            around = picture[window][alpha[window] >= 200]
            if len(around):
                body[y - by, x - bx, :3] = np.median(around, 0)
                body[y - by, x - bx, 3] = 255
    Image.fromarray(np.clip(body, 0, 255).astype(np.uint8), 'RGBA').save(path)
    # where the body has nothing, the half transparent pixel of an arm layer (its smoothed edge beside the body)
    # becomes opaque
    for pose in 'ABC':
        layers = {key: np.asarray(poses.layer(names, key, layer_dir)).copy() for key in names}
        placed = {key: check_doll.place(Image.fromarray(layers[key], 'RGBA'), points[key]) for key in names}
        alpha, _ = check_doll.composite(placed, pose)
        changed = set()
        for y, x in zip(*np.nonzero(check_doll.composite_holes(alpha))):
            key = max(poses.POSES[pose], key=lambda k: placed[k][y, x, 3])
            if placed[key][y, x, 3] == 0:
                continue
            layers[key][y - points[key][1] * 2, x - points[key][0] * 2, 3] = 255
            changed.add(key)
        for key in changed:
            Image.fromarray(layers[key], 'RGBA').save(Path(layer_dir) / f'{names[key]}.png')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('layer_dir')
    parser.add_argument('--most', type=int, default=60)
    parser.add_argument('--row', type=int)
    args = parser.parse_args()
    if args.row is not None:
        fill_composite(args.row, args.layer_dir)
    for path in sorted(Path(args.layer_dir).glob('*.png')):
        image = np.asarray(Image.open(path).convert('RGBA')).astype(float)
        hole = holes(image[..., 3], args.most)
        if not hole.any():
            continue
        _, (iy, ix) = ndimage.distance_transform_edt(hole | (image[..., 3] <= 200), return_indices=True)
        nearest = image[iy, ix, :3]
        soft = np.stack([ndimage.gaussian_filter(nearest[..., c], 1.0) for c in range(3)], -1)
        image[hole, :3] = soft[hole]
        image[hole, 3] = 255
        Image.fromarray(image.astype(np.uint8), 'RGBA').save(path)
        print(f'{path.name}: {int(hole.sum())} px filled')


if __name__ == '__main__':
    main()
