"""Lift a skirt's hem in one broad, round wave whose top lies just above the legs' gap (MM6's skirt has such a wave).

usage: python girld_mm6/hem_wave.py <closed fit.png> <real fit.png> <mask.png> <out.png> [--centre 445]
       [--half 170] [--target 1028] [--belt 850] [--search 980,1140] [--keep x0,y0,x1,y1] [--right-depth 30]
       [--left-depth 55]

Qwen paints the skirt straight across the crotch whatever the guide, and the outline's legs part higher. <closed fit>
is the painting fitted with the gap closed (girld_mm6/fit_mask.py: the hem unbent), <real fit> the same painting
fitted to the real outline (its legs below the gap). Per column the hem (lowest gold row in --search) moves up by
lift(x) = (hem at --centre - --target) * a raised cosine of half width --half; the cloth above follows, eased from
nothing at --belt to the full lift at the hem, so the sequin rows swing up gently. Below the lifted hem the real fit
shows, its legs stretched up from under its own hem down to --legs-end (its own hem lay lower except at the gap);
--keep (the hand over the hip) stays the real fit too. Rows and columns are in the padded pose-A frame.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('closed')
parser.add_argument('real')
parser.add_argument('mask')
parser.add_argument('out')
parser.add_argument('--centre', type=float, default=445)
parser.add_argument('--half', type=float, default=170)
parser.add_argument('--target', type=float, default=1028)
parser.add_argument('--belt', type=float, default=850)
parser.add_argument('--search', default='980,1140')
parser.add_argument('--keep')
parser.add_argument('--legs-end', type=float, default=1210)
parser.add_argument('--right-depth', type=float)
parser.add_argument('--left-depth', type=float)
args = parser.parse_args()

closed = np.asarray(Image.open(args.closed).convert('RGB')).astype(float)
real = np.asarray(Image.open(args.real).convert('RGB')).astype(float)
mask = np.asarray(Image.open(args.mask).convert('L')) > 127
H, W = mask.shape
r, g, b = closed[..., 0], closed[..., 1], closed[..., 2]
gold = (r > 140) & (g > 115) & (b < 130) & (r - b > 50)
s0, s1 = (int(v) for v in args.search.split(','))
hem = np.full(W, np.nan)
for x in range(W):
    rows = np.flatnonzero(gold[s0:s1, x])
    if len(rows):
        hem[x] = s0 + rows.max() + 1
columns = np.arange(W)
known = ~np.isnan(hem)
hem_line = ndimage.gaussian_filter1d(np.interp(columns, columns[known], hem[known]), 3)
centre = int(round(args.centre))
u = np.clip(np.abs(columns - args.centre) / args.half, 0, 1)
bell = 0.5 * (1 + np.cos(np.pi * u))
left_side = columns < args.centre
# default: Qwen's hem lifted by the arch on both sides
new_hem = hem_line - (hem_line[centre] - args.target) * bell
if args.right_depth is not None:
    # on the right a falling arch of --right-depth (Qwen's hem rises there; the cloth is stretched down)
    new_hem = np.where(left_side, new_hem, args.target + args.right_depth * (1 - bell))
if args.left_depth is not None:
    # on the left the arch ends --left-depth below its top: the skirt is shorter there than Qwen painted it
    new_hem = np.where(left_side, np.minimum(hem_line, args.target + args.left_depth * (1 - bell)), new_hem)
lift = hem_line - new_hem
print('hem at the centre %.1f -> %.1f; new hem at' % (hem_line[centre], new_hem[centre]),
      ', '.join('%d: %.0f' % (x, new_hem[x]) for x in range(280, 640, 40)))

yy, xx = np.mgrid[0:H, 0:W].astype(float)
span = np.maximum(new_hem[None, :] - args.belt, 1)
t = np.clip((yy - args.belt) / span, 0, 1)
ease = t * t * (3 - 2 * t)
source_y = yy + lift[None, :] * ease
warped = np.stack([ndimage.map_coordinates(closed[..., c], [source_y, xx], order=1) for c in range(3)], 2)
# below the lifted hem the legs of the real fit, stretched up from under its own hem to --legs-end
rr, rg, rb = real[..., 0], real[..., 1], real[..., 2]
real_gold = (rr > 140) & (rg > 115) & (rb < 130) & (rr - rb > 50)
real_hem = np.array([s0 + np.flatnonzero(real_gold[s0:s1, x]).max() + 1 if real_gold[s0:s1, x].any() else np.nan
                     for x in range(W)])
real_hem = np.where(np.isnan(real_hem), new_hem, real_hem)
start = np.maximum(real_hem + 10, new_hem)
legs_y = start[None, :] + (yy - new_hem[None, :]) * (args.legs_end - start[None, :]) / np.maximum(
    args.legs_end - new_hem[None, :], 1)
legs_y = np.where(yy < args.legs_end, legs_y, yy)
legs = np.stack([ndimage.map_coordinates(real[..., c], [legs_y, xx], order=1) for c in range(3)], 2)
# above the belt the closed fit, the skirt down to the lifted hem warped, below it the legs (1 px blend)
weight = np.clip(new_hem[None, :] - yy, 0, 1)[..., None]
out = warped * weight + legs * (1 - weight)
out = np.where((yy < args.belt)[..., None], closed, out)
if args.keep:
    x0, y0, x1, y1 = (int(v) for v in args.keep.split(','))
    box = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    out = np.where(box[..., None], real, out)
soft = np.clip(ndimage.gaussian_filter(mask.astype(float), 2.5) * 3 - 1, 0, 1)[..., None]
out = out * soft + 128 * (1 - soft)
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(args.out)
