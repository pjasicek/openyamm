"""Make a doll's head smaller inside its old outline: the head and its outline shrink, the background shows around it.

usage: python shrink_head.py <body.png> <out.png> --scale 0.9 --center-x 67 --chin 88 --base 112 [--dx 0]
       [--outline <png>]

Rows above --chin are scaled by --scale about (--center-x, --base); between --chin and --base the scale eases back to
1, so the neck and the hair on the shoulders join the unchanged body below --base without a step. Alpha is the warped
alpha and never reaches outside the old outline (the masks stay covered).
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--scale', type=float, required=True)
parser.add_argument('--center-x', type=float, required=True)
parser.add_argument('--chin', type=int, required=True)
parser.add_argument('--base', type=int, required=True)
parser.add_argument('--dx', type=float, default=0)
parser.add_argument('--outline')
args = parser.parse_args()

pixels = np.asarray(Image.open(args.body).convert('RGBA')).astype(np.float64)
h, w = pixels.shape[:2]
alpha = pixels[..., 3:] / 255
premultiplied = np.dstack([pixels[..., :3] * alpha, pixels[..., 3:]])


def scale_at(v):
    t = np.clip((v - args.chin) / (args.base - args.chin), 0, 1)
    return args.scale + (1 - args.scale) * t


def scale_eased(v):
    return np.clip((v - args.chin) / (args.base - args.chin), 0, 1)


# output row of each source row: rows are packed by their scale from the base upwards
source = np.linspace(0, args.base, args.base * 16 + 1)
step = source[1] - source[0]
heights = scale_at(source) * step
target = args.base - np.concatenate([np.cumsum(heights[::-1])[::-1][1:], [0]])
out_rows = np.arange(args.base, dtype=np.float64)
src_y = np.interp(out_rows, target, source, left=-1)
shift = args.dx * (1 - scale_eased(src_y))
src_x = args.center_x + (np.arange(w)[None, :] - args.center_x - shift[:, None]) / scale_at(src_y)[:, None]
coords = [np.broadcast_to(src_y[:, None], (args.base, w)), src_x]
warped = np.dstack([ndimage.map_coordinates(premultiplied[..., c], coords, order=1, cval=0) for c in range(4)])
result = premultiplied.copy()
result[:args.base] = warped
a = result[..., 3:] / 255
rgb = np.where(a > 0, result[..., :3] / np.maximum(a, 1e-6), 0)
out = np.dstack([rgb, result[..., 3:]])
bound = np.asarray(Image.open(args.outline).convert('RGBA'))[..., 3] if args.outline else pixels[..., 3]
out[bound == 0] = 0
Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
print('head top row', int(np.nonzero(out[..., 3].any(1))[0][0]))
