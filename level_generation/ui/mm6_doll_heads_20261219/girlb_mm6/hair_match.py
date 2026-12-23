"""Give a doll's hair the colours of the portrait's hair (per-channel histogram matching).

usage: python girlb_mm6/hair_match.py <body.png> <portrait.png> <out.png> [--rows 100] [--low-rows 80,85]
       [--mode blue|auburn] [--ref-rows N]
--mode blue (girlb): hair is every pixel with blue above red by more than 6 and no channel above 150 (skin, gold and
leather fail this test). --mode auburn (girlc): red-brown hair, green below half the red or nearly black, blue not
above green; in the portrait (or the MM6 doll layer given instead of it) the same, and no skin and no channel above
180. In the body only rows above --rows count, and below the first --low-rows value only columns from the second on
(girlb: the strand over the right shoulder, not the shadows on the left one); in the reference rows above --ref-rows.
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
parser.add_argument('--mode', default='blue', choices=('blue', 'auburn'))
parser.add_argument('--ref-rows', type=int)
parser.add_argument('--face', help='cx,cy,rx,ry: an ellipse of the body that is never hair (the portrait face)')
args = parser.parse_args()


def hair(a, ref=False):
    c = a[..., :3]
    if args.mode == 'blue':
        return (a[..., 3] > 0) & (c[..., 2] > c[..., 0] + 6) & (c.max(-1) < 150)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    m = (a[..., 3] > 0) & ((g < 0.5 * r) | (c.max(-1) < 40)) & (b < g + 4) & (r < 230)
    if ref:
        skin = (r - b > 30) & (r > 110) & (g > 0.5 * r)
        m = (a[..., 3] > 0) & ~skin & (c.max(-1) < 180) & (r >= b) & (b < g + 4)
    return m


p = np.asarray(Image.open(args.portrait).convert('RGBA')).astype(float)
h = np.asarray(Image.open(args.body).convert('RGBA')).astype(float)
mp = hair(p, ref=True) & (p[..., 3] > 200)
if args.ref_rows:
    mp[args.ref_rows:] = False
mh = hair(h)
mh[args.rows:] = False
low_y, low_x = (int(v) for v in args.low_rows.split(','))
mh[low_y:, :low_x] = False
if args.face:
    fx, fy, rx, ry = (float(v) for v in args.face.split(','))
    yy, xx = np.mgrid[0:h.shape[0], 0:h.shape[1]]
    mh &= ((xx - fx) / rx) ** 2 + ((yy - fy) / ry) ** 2 > 1
print('hair pixels', int(mh.sum()), 'reference', int(mp.sum()))
out = h.copy()
if args.mode == 'auburn':
    # by brightness rank: a pixel takes the reference's colour at the same rank, so the hue stays the reference's
    lum = lambda c: c[..., 0] * 0.3 + c[..., 1] * 0.59 + c[..., 2] * 0.11
    ref = p[..., :3][mp]
    ref = ref[np.argsort(lum(ref))]
    ref = ref[int(len(ref) * 0.02):int(len(ref) * 0.9)]  # the brightest tenth is nearly skin: no pale streaks
    ref = np.stack([np.convolve(np.pad(ref[:, ch], 6, mode='edge'), np.ones(13) / 13, 'valid') for ch in range(3)], 1)
    lh = lum(h[..., :3][mh])
    rank = np.argsort(np.argsort(lh)) / max(len(lh) - 1, 1)
    out[..., :3][mh] = ref[np.round(rank * (len(ref) - 1)).astype(int)]
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(args.out)
    raise SystemExit
q = np.linspace(0, 100, 101)
for ch in range(3):
    src = np.percentile(h[..., ch][mh], q)
    dst = np.percentile(p[..., ch][mp], q)
    out[..., ch][mh] = np.interp(h[..., ch][mh], src, dst)
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(args.out)
