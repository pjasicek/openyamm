"""Give the left arm (right on the picture) one smooth outline from the upper arm over the elbow into the forearm, in
every pose (the user, 2026-12-20: the arm steps at the elbow and turns thin at the cuff).

usage: python arm_curve.py <character row> <layer dir> --joint 296 --own 308 --rows 270,396,384
       --left "y:x ..." --right "y:x ..." [--left-A ... --right-A ... --left-B ... --right-B ...]

The curves are canvas points (x of the outermost pixel) joined by a monotone spline: --left/--right for the body's
upper arm above row --joint, then --left-A/--right-A for pose A's forearm (lho) and --left-B/--right-B for the weapon
poses' (lhu, lhd). Each row of the arm is resampled between its old edges and the curves, so a cuff keeps its lines
and studs; the outermost 1.5 px, mixed with the backdrop, are dropped. --rows: the first row, the last of pose A's
forearm and of the weapon poses'. Down to row --own the source is body and
forearm together, below it the forearm alone. Below --joint the forearm layer gets the row, columns it does not reach
go into the body (the mean of the poses). Nothing is drawn outside the original's outline. In place.
"""
import argparse

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator

import conform
import poses

SIZE = (350, 756)
RIM = 1.5


def curve(text):
    points = sorted(tuple(float(v) for v in item.split(':')) for item in text.split())
    return PchipInterpolator([p[0] for p in points], [p[1] for p in points], extrapolate=True)


def run_at(alpha, seed):
    """First and last covered column of the run at column seed (or the nearest covered one)."""
    covered = np.nonzero(alpha >= 128)[0]
    if not len(covered):
        return None
    start = stop = covered[np.abs(covered - seed).argmin()]
    while start > 0 and alpha[start - 1] >= 128:
        start -= 1
    while stop < len(alpha) - 1 and alpha[stop + 1] >= 128:
        stop += 1
    return start, stop


def resample(row, left, right):
    """The arm run of an RGBA canvas row between new outermost columns left and right (floats): colours, coverage."""
    run = run_at(row[:, 3], (left + right) / 2)
    if run is None:
        return None
    xs = np.arange(len(row))
    position = np.clip((xs - left) / max(right - left, 1), 0, 1)
    source = run[0] + RIM + position * (run[1] - run[0] - 2 * RIM)
    colours = np.stack([np.interp(source, xs, row[:, c]) for c in range(3)], 1)
    coverage = np.clip(xs + 1 - left, 0, 1) * np.clip(right + 1 - xs, 0, 1)
    return colours, coverage, run


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('layer_dir')
    parser.add_argument('--joint', type=int, required=True)
    parser.add_argument('--own', type=int, required=True)
    parser.add_argument('--rows', required=True)
    for name in ('left', 'right', 'left-A', 'right-A', 'left-B', 'right-B'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    names = poses.assets(args.row)
    poses.BODY_POINT = conform.original_points(args.row)
    points = poses.geometry(args.row)
    first, last_a, last_b = (int(v) for v in args.rows.split(','))
    keys = ('bod', 'lho', 'lhu', 'lhd')
    sizes = {key: poses.layer(names, key, args.layer_dir).size for key in keys}
    canvas = {key: np.asarray(poses.placed(poses.layer(names, key, args.layer_dir), points[key], SIZE)).astype(float)
              for key in keys}
    # never outside the original (check_doll's outside); at the elbow body and forearm together
    base = {key: np.asarray(poses.placed(conform.original(names[key]), points[key], SIZE))[..., 3] for key in keys}
    original = {key: np.maximum(base[key], base['bod']) if key != 'bod' else base[key] for key in keys}
    old = {key: image.copy() for key, image in canvas.items()}

    def put(key, y, colours, coverage, where):
        target = canvas[key][y]
        target[where, :3] = colours[where]
        target[where, 3] = np.round(coverage[where] * 255)

    # columns the weapon poses' forearm does not reach stay in the body at the elbow, in pose A too (one picture)
    shared = points['lhu'][0] * 2
    side = {}
    left, right = curve(args.left), curve(args.right)
    for y in range(first, args.joint):
        result = resample(old['bod'][y], float(left(y)), float(right(y)))
        if result:
            colours, coverage, run = result
            xs = np.arange(SIZE[0])
            coverage = np.where(original['bod'][y] > 0, coverage, 0)
            put('bod', y, colours, coverage, (coverage > 0) | ((xs >= run[0] - 1) & (xs <= run[1] + 1)))
    for key, a, b in (('lho', args.left_A, args.right_A), ('lhu', args.left_B, args.right_B),
                      ('lhd', args.left_B, args.right_B)):
        left, right = curve(a), curve(b)
        x0 = points[key][0] * 2
        x1 = min(x0 + sizes[key][0], SIZE[0])
        for y in range(args.joint, last_a if key == 'lho' else last_b):
            row = old[key][y]
            if y < args.own:  # the elbow: the forearm layer over the body
                body, cover = old['bod'][y], row[:, 3:] / 255
                row = np.concatenate([row[:, :3] * cover + body[:, :3] * (1 - cover),
                                      np.maximum(row[:, 3:], body[:, 3:])], 1)
            result = resample(row, float(left(y)), float(right(y)))
            if not result:
                continue
            colours, coverage, run = result
            xs = np.arange(SIZE[0])
            inside = (xs >= x0) & (xs < x1)
            touched = (coverage > 0) | ((xs >= run[0] - 1) & (xs <= run[1] + 1))
            coverage = np.where(original[key][y] > 0, coverage, 0)
            if y < args.own:
                inside &= xs >= shared
                canvas[key][y, :shared] = 0
                side.setdefault(y, []).append((colours, coverage, touched & (xs < shared)))
            put(key, y, colours, coverage, touched & inside)
    for y, parts in side.items():
        put('bod', y, np.mean([p[0] for p in parts], 0), np.mean([p[1] for p in parts], 0),
            np.logical_or.reduce([p[2] for p in parts]))
    for key in keys:
        x, y = points[key][0] * 2, points[key][1] * 2
        image = np.asarray(poses.layer(names, key, args.layer_dir)).copy()
        h, w = min(image.shape[0], SIZE[1] - y), min(image.shape[1], SIZE[0] - x)
        image[:h, :w] = np.clip(np.round(canvas[key][y:y + h, x:x + w]), 0, 255).astype(np.uint8)
        image[image[..., 3] == 0] = 0
        Image.fromarray(image, 'RGBA').save(f'{args.layer_dir}/{names[key]}.png')


if __name__ == '__main__':
    main()
