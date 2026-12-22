"""Model a front-facing kneecap on a pose picture's standing leg (shading only), as a repaint for pose_repaint.py.

usage: python girla_mm6/kneecap.py <layer dir> <out.png> --at CX,CY [--size R] [--box x0,y0,x1,y1] [--scale 3]
Canvas coordinates of pose A. Light on the kneecap (a soft oval, brighter at its top), the quadriceps tendon as a
faint light run-in above, the patellar tendon below, and the two hollows beside and below the kneecap in shadow.
Writes the --box (default 120,360,270,710) of the shaded picture, --scale times the size.
"""
import argparse
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, '.')
import doll

parser = argparse.ArgumentParser()
parser.add_argument('layers')
parser.add_argument('out')
parser.add_argument('--at', required=True)
parser.add_argument('--size', type=float, default=6.0)
parser.add_argument('--box', default='120,360,270,710')
parser.add_argument('--scale', type=int, default=3)
parser.add_argument('--gain', type=float, default=1.0)
args = parser.parse_args()
cx, cy = (float(v) for v in args.at.split(','))
r = args.size
k = args.scale
pic = doll.pose_picture(39, args.layers, (60, 47), 'A')
p = np.asarray(pic.resize((pic.width * k, pic.height * k), Image.LANCZOS)).astype(float)
fg = np.abs(p - [52, 48, 44]).max(2) > 12
yy, xx = np.mgrid[0:p.shape[0], 0:p.shape[1]].astype(float) / k
g = lambda x0, y0, sx, sy: np.exp(-(((xx - x0) / sx) ** 2 + ((yy - y0) / sy) ** 2) / 2)
light = (0.20 * g(cx, cy - 0.15 * r, 0.62 * r, 0.75 * r)        # the kneecap, brighter at its top
         + 0.10 * g(cx, cy - 1.15 * r, 0.45 * r, 0.6 * r)       # quadriceps tendon running in from above
         + 0.07 * g(cx, cy + 1.25 * r, 0.25 * r, 0.6 * r))      # patellar tendon below
shade = (0.22 * g(cx - 0.85 * r, cy + 0.8 * r, 0.35 * r, 0.55 * r)
         + 0.22 * g(cx + 0.85 * r, cy + 0.8 * r, 0.35 * r, 0.55 * r)
         + 0.12 * g(cx, cy + 0.95 * r, 0.6 * r, 0.22 * r))       # rim under the kneecap
f = (1 + args.gain * light) * (1 - args.gain * shade)
q = np.where(fg[..., None], p * f[..., None], p)
x0, y0, x1, y1 = (int(v) * k for v in args.box.split(','))
Image.fromarray(q[y0:y1, x0:x1].clip(0, 255).astype(np.uint8)).save(args.out)
