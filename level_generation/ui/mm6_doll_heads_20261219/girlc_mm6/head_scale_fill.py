"""Make a doll's head a little smaller while its hair still fills the old outline.

usage: python girlc_mm6/head_scale_fill.py <body.png> <out.png> --scale 0.95 --centre 66,96 [--full 90] [--base 104]
       [--band 0.3]

Seen from --centre (the chin), every ray meets the old outline at radius R. The inner part of the ray, out to
(1 - band) * R, is shrunk by --scale about the centre (face and hair together); the outer band is stretched so
that its rim still ends on the outline, so the hair fills the outline and the alpha stays the old one. Rows above
--full take the whole scale, the effect eases out to nothing at --base, so the neck and body below stay as they
are. Colours are sampled bilinearly in premultiplied form.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--scale', type=float, required=True)
parser.add_argument('--centre', required=True)
parser.add_argument('--full', type=int, default=90)
parser.add_argument('--base', type=int, default=104)
parser.add_argument('--band', type=float, default=0.3)
args = parser.parse_args()

pixels = np.asarray(Image.open(args.body).convert('RGBA')).astype(np.float64)
h, w = pixels.shape[:2]
alpha = pixels[..., 3] / 255
premultiplied = np.dstack([pixels[..., :3] * alpha[..., None], alpha])
cx, cy = (float(v) for v in args.centre.split(','))

# Outline radius per angle: walk out along the ray until the alpha drops below one half.
angles = np.linspace(-np.pi, np.pi, 1441)
radius = np.zeros(angles.size)
steps = np.arange(0, max(h, w) * 1.5, 0.25)
for i, angle in enumerate(angles):
    xs = cx + np.cos(angle) * steps
    ys = cy + np.sin(angle) * steps
    inside = (xs >= 0) & (xs <= w - 1) & (ys >= 0) & (ys <= h - 1)
    values = np.zeros(steps.size)
    values[inside] = ndimage.map_coordinates(alpha, [ys[inside], xs[inside]], order=1)
    outside = np.nonzero(values < 0.5)[0]
    radius[i] = steps[outside[0]] if outside.size else steps[-1]

ys, xs = np.mgrid[0:h, 0:w].astype(np.float64)
t = np.clip((args.base - ys) / max(1, args.base - args.full), 0, 1)
t = t * t * (3 - 2 * t)
scale = 1 - (1 - args.scale) * t
dx, dy = xs - cx, ys - cy
r = np.hypot(dx, dy)
big_r = np.interp(np.arctan2(dy, dx), angles, radius)
inner = (1 - args.band) * big_r
inner_dst = scale * inner
src_r = np.where(r <= inner_dst, r / scale,
                 inner + (r - inner_dst) * (big_r - inner) / np.maximum(big_r - inner_dst, 1e-6))
factor = np.where(r > 1e-6, src_r / np.maximum(r, 1e-6), 1)
src_x = cx + dx * factor
src_y = cy + dy * factor
moved = np.dstack([ndimage.map_coordinates(premultiplied[..., c], [src_y, src_x], order=1, mode='nearest')
                   for c in range(4)])
result = pixels.copy()
change = (ys < args.base) & (alpha > 0)
moved_alpha = np.maximum(moved[..., 3], 1e-6)
colour = moved[..., :3] / moved_alpha[..., None]
result[..., :3] = np.where(change[..., None], colour, pixels[..., :3])
Image.fromarray(np.clip(np.rint(result), 0, 255).astype(np.uint8), 'RGBA').save(args.out)
