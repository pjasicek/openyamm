"""Clean a neck's left edge against the hair: one smooth edge line, even skin beside it, a necklace left alone.

usage: python girlc_mm6/edge_clean.py <body.png> <out.png> --rows y0,y1 [--band "x:top-bottom ..."] [--start 46]
       [--width 7] [--sigma 1.4] [--edge-sigma 1.5] [--keep 0.3] [--rim 1.04] [--edge "y:x ..."]

1. In each row the edge is the first column from --start where skin begins (sub-pixel, from the luminance step).
   Rows whose edge touches a --band pixel (the necklace) are skipped; the edge line is interpolated over them and
   smoothed along y by --edge-sigma, so the row-to-row jitter that reads as a dotted seam goes away. --edge gives
   the line instead (interpolated), for a neck whose shadow beside the edge would be taken for hair.
2. The skin from the edge --width columns inward is replaced by a masked Gaussian blur of itself (--sigma), keeping
   --keep of the old pixel; the band pixels are neither changed nor used, and the rows right above and below a band
   (half-covered copies) are not used as samples. The effect fades out over the last two columns.
3. The edge pixel is mixed from the hair left of it and the skin right of it by the edge's coverage; the first two
   skin pixels are lit by --rim and half of it. Pixels left of the edge (the hair) stay as they are.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--rows', required=True)
parser.add_argument('--band', default='')
parser.add_argument('--start', type=int, default=46)
parser.add_argument('--width', type=int, default=7)
parser.add_argument('--sigma', type=float, default=1.4)
parser.add_argument('--edge-sigma', type=float, default=1.5)
parser.add_argument('--keep', type=float, default=0.3)
parser.add_argument('--rim', type=float, default=1.04)
parser.add_argument('--edge')
args = parser.parse_args()

pixels = np.asarray(Image.open(args.body).convert('RGBA')).astype(np.float64)
h, w = pixels.shape[:2]
rgb = pixels[..., :3]
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
luma = 0.3 * r + 0.59 * g + 0.11 * b
skin = (r > 120) & (r - b > 25) & (g > 0.45 * r)
y0, y1 = (int(v) for v in args.rows.split(','))

protected = np.zeros((h, w), bool)
near_band = np.zeros((h, w), bool)
for entry in args.band.split():
    column, rows = entry.split(':')
    top, bottom = (int(v) for v in rows.split('-'))
    protected[top:bottom + 1, int(column)] = True
    near_band[top - 1:bottom + 2, int(column)] = True

rows = np.arange(y0, y1 + 1)
edge = np.full(rows.size, np.nan)
for i, y in enumerate(rows):
    x = args.start
    while x < w - 3 and not (skin[y, x] and skin[y, x + 1] and skin[y, x + 2]):
        x += 1
    if near_band[y, x - 2:x + 3].any():
        continue
    hair, inside = luma[y, x - 2], luma[y, x + 1]
    coverage = np.clip((luma[y, x - 1] - hair) / max(inside - hair, 1.0), 0, 1)
    edge[i] = x - coverage
if args.edge:
    knots = np.array([[float(v) for v in item.split(':')] for item in args.edge.split()])
    edge = np.interp(rows, knots[:, 0], knots[:, 1])
else:
    valid = ~np.isnan(edge)
    edge = np.interp(rows, rows[valid], edge[valid])
    edge = ndimage.gaussian_filter1d(edge, args.edge_sigma, mode='nearest')

region = np.zeros((h, w), float)
for i, y in enumerate(rows):
    first = int(np.ceil(edge[i]))
    for k in range(args.width):
        region[y, first + k] = 1.0 if k < args.width - 2 else (args.width - k) / 3
sample = (region > 0) & ~near_band
weights = ndimage.gaussian_filter(sample.astype(float), args.sigma)
blurred = np.dstack([ndimage.gaussian_filter(rgb[..., c] * sample, args.sigma) for c in range(3)])
blurred /= np.maximum(weights, 1e-6)[..., None]
change = region * (1 - args.keep)
change[protected] = 0
change[near_band & ~protected & (region > 0)] = region[near_band & ~protected & (region > 0)]
result = rgb * (1 - change[..., None]) + blurred * change[..., None]

for i, y in enumerate(rows):
    e = edge[i]
    column = int(np.floor(e))
    for k, light in ((1, args.rim), (2, 1 + (args.rim - 1) / 2)):
        if not protected[y, column + k]:
            result[y, column + k] *= light
    if protected[y, column]:
        continue
    cover = column + 1 - e
    result[y, column] = result[y, column - 1] * (1 - cover) + result[y, column + 1] * cover

out = pixels.copy()
out[..., :3] = result
Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8), 'RGBA').save(args.out)
for y, e in zip(rows, edge):
    print(y, round(float(e), 2))
