"""Grow the doll's layers out to the original MM6 outline where the new art falls short of it (an arm painted or
smoothed thinner than the bench mask, fingers that stop early).

usage: python fill_to_mask.py <character row> <layer dir> [--exempt x0,y0,x1,y1 ...] [--reach 5] [--span 8]
       [--unmasked]

Works in place. For each pose of the bench masks (conform.silhouette) a pixel the original covers and the new layers do
not belongs to the original layer on top there. Per layer, each gap within --reach px of its art is filled by stretching
the art next to it: along rows where the gap lies beside the art, along columns where it lies above or below, the last
--span px of the row or column are resampled over themselves plus the gap. The edge shading moves out with the edge
instead of a smear of one colour. --exempt: canvas boxes left as they are (a head made smaller on purpose). Run before
conform.py smooth, which rounds the new edge. --unmasked: also the weapon poses' left forearms (lhd, lhu), which
the bench does not mask, to their originals (girlc, 2026-12-20: drawn thinner than the upper arm, the user saw the arm
turn suddenly thin at the cuff).
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import conform
import poses

SIZE = (350, 756)
MASK_POSES = {'empty_hand': ('bod', 'rhd', 'lho'), 'weapon': ('bod', 'rhu', 'lho', 'rhb')}
FREE_POSES = {'up': ('bod', 'rhu', 'lhu', 'rhb'), 'down': ('bod', 'rhu', 'lhd', 'rhb')}


def placed_alpha(image, point):
    canvas = Image.new('RGBA', SIZE)
    canvas.alpha_composite(image, (point[0] * 2, point[1] * 2))
    return np.asarray(canvas)[..., 3]


def stretch(line_rgb, line_alpha, gap, span):
    """Fill line[gap] (a run of missing pixels at one end of the art) by resampling the art's last `span` pixels."""
    start, stop = gap
    n = len(line_alpha)
    if start > 0 and line_alpha[start - 1] >= 200:  # art on the left, the gap continues it to the right
        art = start
        while art > 0 and start - art < span and line_alpha[art - 1] >= 200:
            art -= 1
        src = np.linspace(art, start - 1, stop - art)
        dst = np.arange(art, stop)
    elif stop < n and line_alpha[stop] >= 200:  # art on the right
        art = stop
        while art < n - 1 and art - stop < span - 1 and line_alpha[art + 1] >= 200:
            art += 1
        src = np.linspace(stop, art, art + 1 - start)
        dst = np.arange(start, art + 1)
    else:
        return 0
    if len(src) < 2:
        return 0
    old = line_rgb.astype(float).copy()
    lo = np.floor(src).astype(int)
    hi = np.minimum(lo + 1, n - 1)
    t = (src - lo)[:, None]
    line_rgb[dst] = np.round(old[lo] * (1 - t) + old[hi] * t).astype(np.uint8)
    line_alpha[dst] = 255
    return stop - start


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--exempt', nargs='*', default=[])
    parser.add_argument('--reach', type=float, default=5)
    parser.add_argument('--span', type=int, default=8)
    parser.add_argument('--unmasked', action='store_true')
    args = parser.parse_args()
    mask_poses = dict(MASK_POSES, **(FREE_POSES if args.unmasked else {}))
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    points = poses.geometry(args.row)
    layer_dir = Path(args.layer_dir)
    images = {key: np.asarray(Image.open(layer_dir / f'{names[key]}.png').convert('RGBA')).copy()
              for key in ('bod', 'rhd', 'rhu', 'rhb', 'lho') + (('lhu', 'lhd') if args.unmasked else ())}
    exempt = np.zeros(SIZE[::-1], bool)
    for box in args.exempt:
        x0, y0, x1, y1 = (int(v) for v in box.split(','))
        exempt[y0:y1, x0:x1] = True

    owned = {key: np.zeros(SIZE[::-1], bool) for key in images}
    for keys in mask_poses.values():
        new = np.zeros(SIZE[::-1], bool)
        top = np.full(SIZE[::-1], '', object)
        for key in keys:
            new |= placed_alpha(Image.fromarray(images[key], 'RGBA'), points[key]) >= 128
            top[placed_alpha(conform.original(names[key]), points[key]) > 0] = key
        for key in keys:
            owned[key] |= (top == key) & ~new & ~exempt

    for key, image in images.items():
        x, y = points[key][0] * 2, points[key][1] * 2
        h, w = image.shape[:2]
        gap = owned[key][y:y + h, x:x + w]
        alpha = image[..., 3]
        art = alpha >= 200  # the half transparent edge pixel often carries a fringe colour: it is refilled too
        distance, (iy, ix) = ndimage.distance_transform_edt(~art, return_indices=True)
        gap &= ~art & (distance <= args.reach)
        gap |= (alpha > 0) & ~art & ndimage.binary_dilation(gap, iterations=1)
        labels, count = ndimage.label(gap)
        filled = 0
        for i in range(1, count + 1):
            part = labels == i
            ys, xs = np.nonzero(part)
            # beside the art (rows) or above / below it (columns): the mean direction to the nearest art pixel
            along_rows = abs((ix[part] - xs).mean()) >= abs((iy[part] - ys).mean())
            if along_rows:
                for row in np.unique(ys):
                    cols = np.nonzero(part[row])[0]
                    for run in np.split(cols, np.nonzero(np.diff(cols) > 1)[0] + 1):
                        filled += stretch(image[row, :, :3], image[row, :, 3], (run[0], run[-1] + 1), args.span)
            else:
                for col in np.unique(xs):
                    rows = np.nonzero(part[:, col])[0]
                    for run in np.split(rows, np.nonzero(np.diff(rows) > 1)[0] + 1):
                        filled += stretch(image[:, col, :3], image[:, col, 3], (run[0], run[-1] + 1), args.span)
        print(names[key], 'filled px', filled)
        Image.fromarray(image, 'RGBA').save(layer_dir / f'{names[key]}.png')


if __name__ == '__main__':
    main()
