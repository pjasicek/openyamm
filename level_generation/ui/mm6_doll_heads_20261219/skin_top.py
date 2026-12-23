"""Match the skin at the top of a forearm layer to the upper arm's skin right above it (the elbow shows no lighter block).

usage: python skin_top.py <arm.png> <body.png> <out.png> --arm-at X,Y --body-at X,Y [--rows 12] [--sample 8]

--arm-at/--body-at: the layers' top left corners on the x2 canvas. The body's skin pixels in the --sample rows above
the arm's top (same columns) give the target colour; the arm's skin in its first rows is scaled per channel toward it,
fully at row 0, not at all at row --rows. Skin: opaque, red clearly above blue.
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
parser.add_argument('--sample', type=int, default=8)
args = parser.parse_args()

ax, ay = (int(v) for v in args.arm_at.split(','))
bx, by = (int(v) for v in args.body_at.split(','))
arm = np.asarray(Image.open(args.arm).convert('RGBA')).astype(np.float64)
body = np.asarray(Image.open(args.body).convert('RGBA')).astype(np.float64)
h, w = arm.shape[:2]


def skin(a):
    return (a[..., 3] > 200) & (a[..., 0] > a[..., 2] + 40)


top = ay - by
region = body[:top + h, ax - bx:ax - bx + w]
# per column: the body's skin colour in its last opaque skin rows above the arm's first skin row
gain = np.ones((w, 3))
for x in range(min(w, region.shape[1])):
    rows = np.nonzero(skin(arm[:, x:x + 1])[:, 0])[0]
    above = [y for y in range(top - 1, max(top - 30, 0), -1) if skin(region[y:y + 1, x:x + 1])[0, 0]]
    if len(rows) and len(above) >= 2:
        target = region[above[:3], x, :3].mean(0)
        own = arm[rows[:3], x, :3].mean(0)
        gain[x] = target / np.maximum(own, 1)
for c in range(3):
    gain[:, c] = np.convolve(np.pad(gain[:, c], 2, mode='edge'), np.ones(5) / 5, mode='valid')
weight = np.clip(1 - np.arange(h) / args.rows, 0, 1)[:, None, None] * skin(arm)[..., None]
arm[..., :3] = arm[..., :3] * (1 - weight) + arm[..., :3] * gain[None] * weight
own, target = gain.min(0), gain.max(0)
print(args.arm, 'gain range', own.round(2), target.round(2))
Image.fromarray(arm.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
