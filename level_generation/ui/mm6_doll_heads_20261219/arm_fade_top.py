"""Fade a forearm layer's top rows out where the body layer is opaque behind them, so the body's upper arm runs on
into the forearm without a seam at the elbow.

usage: python arm_fade_top.py <arm.png> <body.png> <out.png> --arm-at X,Y --body-at X,Y [--rows 12]

The arm's alpha is scaled from 0 at row 0 to full at row --rows, but only where the body behind is opaque (the
outline of the two together stays the same, so the bench masks stay covered).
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
parser.add_argument('--rows', type=int, default=12)
args = parser.parse_args()

ax, ay = (int(v) for v in args.arm_at.split(','))
bx, by = (int(v) for v in args.body_at.split(','))
arm = np.asarray(Image.open(args.arm).convert('RGBA')).astype(np.float64)
body = np.asarray(Image.open(args.body).convert('RGBA')).astype(np.float64)
h, w = arm.shape[:2]
behind = np.zeros((h, w))
part = body[ay - by:ay - by + h, ax - bx:ax - bx + w, 3]
behind[:part.shape[0], :part.shape[1]] = part / 255
ramp = np.clip(np.arange(h) / args.rows, 0, 1)[:, None]
keep = 1 - behind * (1 - ramp)
arm[..., 3] *= keep
arm[arm[..., 3] < 1] = 0
Image.fromarray(arm.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
