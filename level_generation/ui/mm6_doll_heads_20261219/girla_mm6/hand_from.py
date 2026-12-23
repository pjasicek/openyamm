"""Take a hand's pixels from another version of the same layer (same alpha), from a row down, colour-matched.

usage: python girla_mm6/hand_from.py <layer.png> <source layer.png> <out.png> --from-row Y [--ease 3]
       [--match-rows y0,y1] [--alpha] [--side down|left]
Below --from-row the layer takes the source's colours, eased in over --ease rows. The source's skin is scaled per
channel so its median in --match-rows equals the layer's there (default the 6 rows above --from-row). Alpha stays (with --alpha it is the source's too below the row, for a hand the repaint shrank); where the source has no pixel, its nearest opaque one is taken.
--side left: the arm lies across (girlc's raised fist, rhu/rhb): the hand is left of column --from-row, and
--match-rows names columns.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('source')
parser.add_argument('out')
parser.add_argument('--from-row', type=int, required=True)
parser.add_argument('--ease', type=int, default=3)
parser.add_argument('--match-rows')
parser.add_argument('--alpha', action='store_true')
parser.add_argument('--side', choices=('down', 'left'), default='down')
args = parser.parse_args()
lay = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
src = np.asarray(Image.open(args.source).convert('RGBA')).astype(float)
if args.side == 'left':  # columns become rows, the hand's side last
    lay = lay.transpose(1, 0, 2)[::-1]
    src = src.transpose(1, 0, 2)[::-1]
    width = lay.shape[0]
    args.from_row = width - args.from_row
    if args.match_rows:
        c0, c1 = (int(v) for v in args.match_rows.split(','))
        args.match_rows = f'{width - c1},{width - c0}'
from scipy import ndimage
src_alpha = src[..., 3].copy()
idx = ndimage.distance_transform_edt(src[..., 3] < 200, return_indices=True)[1]
src[..., :3] = src[idx[0], idx[1], :3]
src[..., 3] = 255
y0, y1 = (int(v) for v in args.match_rows.split(',')) if args.match_rows else (args.from_row - 6, args.from_row)
skin = lambda q: (q[..., 0] - q[..., 2] > 30) & (q[..., 0] > 120) & (q[..., 1] > 0.55 * q[..., 0]) & (q[..., 3] > 250)
band = np.zeros(lay.shape[:2], bool)
band[y0:y1] = True
src_skin = skin(src) & (src_alpha > 250)
gain = np.median(lay[band & skin(lay)][:, :3], 0) / np.median(src[band & src_skin][:, :3], 0)
print('gain', gain.round(3))
rows = np.arange(lay.shape[0])[:, None, None]
w = np.clip((rows - args.from_row + 1) / args.ease, 0, 1)
out = lay.copy()
out[..., :3] = lay[..., :3] * (1 - w) + np.clip(src[..., :3] * gain, 0, 255) * w
if args.alpha:
    out[..., 3] = lay[..., 3] * (1 - w[..., 0]) + src_alpha * w[..., 0]
if args.side == 'left':
    out = out[::-1].transpose(1, 0, 2)
Image.fromarray(np.ascontiguousarray(out.clip(0, 255).astype(np.uint8)), 'RGBA').save(args.out)
