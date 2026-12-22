"""Blend the top rows of an arm layer into the body colours behind it, so the elbow shows no seam.

usage: python seam_blend.py <arm.png> <body.png> <out.png> --arm-at X,Y --body-at X,Y [--rows 8] [--cols x0,x1] [--reach 8]

--arm-at and --body-at are where the layers' top left corners sit on the x2 canvas. In the arm's first --rows rows the
colour moves toward the body's colour at the same canvas pixel, or the nearest opaque body pixel up to --reach px
above it (fully at row 0, not at all at row --rows). --inset N: take that body pixel only N rows inside the body's
outline (its edge pixels are darker and leave streaks). Used on girlb's raised forearm (lho), lighter than the upper arm with a straight edge at the elbow.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('arm')
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--arm-at', required=True)
parser.add_argument('--body-at', required=True)
parser.add_argument('--rows', type=int, default=8)
parser.add_argument('--cols')
parser.add_argument('--reach', type=int, default=8)
parser.add_argument('--inset', type=int, default=0)
args = parser.parse_args()
ax, ay = (int(v) for v in args.arm_at.split(','))
bx, by = (int(v) for v in args.body_at.split(','))
arm = np.asarray(Image.open(args.arm).convert('RGBA')).copy()
body = np.asarray(Image.open(args.body).convert('RGBA'))
x0, x1 = (int(v) for v in args.cols.split(',')) if args.cols else (0, arm.shape[1])
colour = arm[..., :3].astype(float)
for y in range(min(args.rows, arm.shape[0])):
    weight = (1 - y / args.rows) ** 1.5
    for x in range(x0, x1):
        if arm[y, x, 3] == 0:
            continue
        u, v = x + ax - bx, y + ay - by
        if not 0 <= u < body.shape[1]:
            continue
        # The body pixel behind it, or the nearest opaque one up to --reach px above (where the upper arm ends).
        for k in range(args.reach + 1):
            if all(0 <= v - k - i < body.shape[0] and body[v - k - i, u, 3] > 200 for i in range(args.inset + 1)):
                k += args.inset
                colour[y, x] += (body[v - k, u, :3] - colour[y, x]) * weight
                break
arm[..., :3] = np.clip(colour, 0, 255).astype(np.uint8)
Image.fromarray(arm, 'RGBA').save(args.out)
