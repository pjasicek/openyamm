"""Give a doll's bluish-black hair the colours of the portrait's hair (per-channel histogram matching).

usage: python girlb_mm6/hair_match.py <body.png> <portrait.png> <out.png> [--rows 100] [--low-rows 80,85]
Hair is every pixel with blue above red by more than 6 and no channel above 150 (skin, gold and leather fail this
test). In the body only rows above --rows count, and below the first --low-rows value only columns from the second on
(the strand over the right shoulder, not the shadows on the left one).
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('body')
parser.add_argument('portrait')
parser.add_argument('out')
parser.add_argument('--rows', type=int, default=100)
parser.add_argument('--low-rows', default='80,85')
args = parser.parse_args()


def hair(a):
    c = a[..., :3]
    return (a[..., 3] > 0) & (c[..., 2] > c[..., 0] + 6) & (c.max(-1) < 150)


p = np.asarray(Image.open(args.portrait).convert('RGBA')).astype(float)
h = np.asarray(Image.open(args.body).convert('RGBA')).astype(float)
mp = hair(p) & (p[..., 3] > 200)
mh = hair(h)
mh[args.rows:] = False
low_y, low_x = (int(v) for v in args.low_rows.split(','))
mh[low_y:, :low_x] = False
out = h.copy()
q = np.linspace(0, 100, 101)
for ch in range(3):
    src = np.percentile(h[..., ch][mh], q)
    dst = np.percentile(p[..., ch][mp], q)
    out[..., ch][mh] = np.interp(h[..., ch][mh], src, dst)
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(args.out)
print('hair pixels', int(mh.sum()))
