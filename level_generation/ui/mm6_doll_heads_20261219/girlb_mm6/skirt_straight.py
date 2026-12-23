"""Let the skirt's right side fall straight down from its widest row instead of following the thigh inward.

usage: python girlb_mm6/skirt_straight.py <layer dir> <out body.png> --rows y0,y1 [--width 30] [--x-range 200,300]
       [--taper 12]
Canvas rows y0..y1 (the widest row of the skirt to the hem): the body's right edge in --x-range moves out to the edge
of row y0, but never past main's silhouette (empty hand and weapon poses, one pixel inside), smoothed over rows, and over the last --taper rows back to the old edge (the leg below the skirt keeps its outline).
The --width pixels left of the old edge are stretched to the new one (premultiplied alpha, linear), so the lappets
widen a little and no pixel is invented.
"""
import argparse
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from scipy import ndimage
import conform
import poses

parser = argparse.ArgumentParser()
parser.add_argument('layers')
parser.add_argument('out')
parser.add_argument('--rows', required=True)
parser.add_argument('--width', type=int, default=30)
parser.add_argument('--x-range', default='200,300')
parser.add_argument('--taper', type=int, default=12)
args = parser.parse_args()
y0, y1 = (int(v) for v in args.rows.split(','))
xa, xb = (int(v) for v in args.x_range.split(','))
row = 41
point = conform.original_points(row)
masks = conform.silhouette(row, conform.original, point)
allowed = masks['empty_hand'] & masks['weapon']
poses.BODY_POINT = point
bx, by = (v * 2 for v in poses.geometry(row)['bod'])
names = poses.assets(row)
bod = np.asarray(Image.open(f'{args.layers}/{names["bod"]}.png').convert('RGBA')).astype(float)


def edge(alpha_row):
    xs = np.nonzero(alpha_row[xa - bx:xb - bx] > 128)[0]
    return xa + xs.max() + 1 if xs.size else None  # canvas x just right of the last opaque pixel


top = edge(bod[y0 - by, :, 3])
old = np.array([edge(bod[y - by, :, 3]) or top for y in range(y0, y1 + 1)], float)
limit = np.array([np.nonzero(allowed[y, xa:xb])[0].max() + xa for y in range(y0, y1 + 1)], float)
target = np.minimum(top, limit)
target = np.maximum(old, ndimage.minimum_filter1d(target, 5))
target = np.maximum(old, ndimage.gaussian_filter1d(target, 1.5))
target = np.minimum(target, limit)
fade = np.clip((y1 - np.arange(y0, y1 + 1)) / max(args.taper, 1), 0, 1)
target = old + (target - old) * fade * fade * (3 - 2 * fade)
out = bod.copy()
pre = bod.copy()
pre[..., :3] *= bod[..., 3:] / 255
for i, y in enumerate(range(y0, y1 + 1)):
    e, t = old[i], target[i]
    if t <= e + 0.2:
        continue
    ly = y - by
    s = e - args.width
    xs = np.arange(bod.shape[1]) + bx + 0.5  # canvas pixel centres
    src = np.where(xs < s, xs, np.where(xs <= t, s + (xs - s) * (e - s) / (t - s), xs + 1000))
    for c in range(4):
        out[ly, :, c] = np.where(xs < s, pre[ly, :, c], np.interp(src - bx - 0.5, np.arange(bod.shape[1]),
                                                                   pre[ly, :, c], right=0))
    a = out[ly, :, 3]
    out[ly, :, :3] = np.where(a[:, None] > 0, out[ly, :, :3] / np.maximum(a[:, None], 1e-3) * 255, 0)
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(args.out)
print('moved out by up to %.1f px' % (target - old).max())
