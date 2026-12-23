"""Redraw one side of an arm layer as a smooth, anti-aliased curve: a straight run that kinks into stairs (girlc's hip
arm, the user marked it on 2026-12-23).

usage: python girlc_mm6/edge_aa.py <layer.png> <out.png> --side left|right --points "y:x ..." [--rim 2] [--inset 3]
       [--from-x X]
Layer coordinates; x is the curve's position (the outer side of the outermost pixel for --side left). The points are
joined by a monotone spline; each row's alpha becomes the pixel's coverage by the curve, never more than it was (the
curve should lie on or inside the old outline, so a masked layer stays inside its mask). The --rim outermost opaque
pixels of each row take the colour --inset pixels further in (no light or dark stripe along the edge). --from-x (left
side only): the edge is searched and changed from that column on, for an arm with the torso left of it in one layer.
"""
import argparse

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('layer')
    parser.add_argument('out')
    parser.add_argument('--side', choices=('left', 'right'), required=True)
    parser.add_argument('--points', required=True)
    parser.add_argument('--rim', type=int, default=2)
    parser.add_argument('--inset', type=int, default=3)
    parser.add_argument('--from-x', type=int, default=0)
    args = parser.parse_args()
    image = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
    if args.side == 'right':
        image = image[:, ::-1]
    out = image.copy()
    width = image.shape[1]
    pts = np.array([[float(v) for v in p.split(':')] for p in args.points.split()])
    if args.side == 'right':
        pts[:, 1] = width - pts[:, 1]
    curve = PchipInterpolator(pts[:, 0], pts[:, 1])
    xs = np.arange(width)
    for y in range(int(pts[0, 0]), int(pts[-1, 0]) + 1):
        edge = float(curve(y))
        cover = np.clip(xs + 1 - edge, 0, 1) * 255
        near = (xs < edge + 4) & (xs >= args.from_x)  # only the edge zone; the arm's other side stays
        out[y, near, 3] = np.minimum(image[y, near, 3], cover[near])
        solid = np.nonzero(out[y, :, 3] > 0)[0]
        solid = solid[solid >= args.from_x]
        if len(solid) == 0:
            continue
        first = solid[0]
        source = min(first + args.rim + args.inset - 1, width - 1)
        while source > first and image[y, source, 3] < 200:  # a thin part (a thumb tip): the nearest solid pixel
            source -= 1
        if image[y, source, 3] < 128:
            continue
        for x in range(first, min(first + args.rim, width)):
            out[y, x, :3] = image[y, source, :3]
    if args.side == 'right':
        out = out[:, ::-1]
    Image.fromarray(np.ascontiguousarray(out.clip(0, 255).astype(np.uint8)), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
