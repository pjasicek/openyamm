"""Push a repainted hand left, row by row, until its right edge lies inside the allowed outline (over the body).

usage: python girlb_mm6/hand_fit_right.py <hand layer.png> <allowed.png> <out.png> --from-row Y [--sigma 2]
<allowed.png>'s alpha is where the layer may have pixels (main's silhouette). Below --from-row each row moves left
by the amount its right edge sticks out (smoothed over rows, never less than needed), eased in over 4 rows; whatever
still sticks out after that is cut. Sub-pixel moves interpolate linearly.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('allowed')
parser.add_argument('out')
parser.add_argument('--from-row', type=int, required=True)
parser.add_argument('--sigma', type=float, default=2.0)
args = parser.parse_args()
im = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
ok = np.asarray(Image.open(args.allowed).convert('RGBA'))[..., 3] > 0
h, w = ok.shape
need = np.zeros(h)
for y in range(args.from_row, h):
    xs = np.nonzero(im[y, :, 3] > 128)[0]
    xa = np.nonzero(ok[y])[0]
    if xs.size and xa.size:
        need[y] = max(0, xs.max() - xa.max())
smooth = np.maximum(ndimage.gaussian_filter1d(ndimage.maximum_filter1d(need, 5), args.sigma), need)
ease = np.clip((np.arange(h) - args.from_row) / 4, 0, 1)
shift = smooth * ease
out = im.copy()
premul = im.copy()
premul[..., :3] *= im[..., 3:] / 255
xs = np.arange(w, dtype=float)
for y in range(args.from_row, h):
    if shift[y] <= 0:
        continue
    src = xs + shift[y]
    for c in range(4):
        out[y, :, c] = np.interp(src, xs, premul[y, :, c], right=0)
    a = out[y, :, 3]
    out[y, :, :3] = np.where(a[:, None] > 0, out[y, :, :3] / np.maximum(a[:, None], 1e-3) * 255, 0)
out[..., 3] = np.where(ok, out[..., 3], 0)
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(args.out)
print('largest shift %.1f px' % shift.max())
