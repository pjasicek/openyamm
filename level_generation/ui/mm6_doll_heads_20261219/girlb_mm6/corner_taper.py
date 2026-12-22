"""Slant the square lower right corner of the body into a lappet tip: from canvas (x0, y0) to (x1, y1) the right edge
runs on a straight line (anti-aliased); pixels right of it become transparent. Alpha only shrinks.

usage: python girlb_mm6/corner_taper.py <layer dir> --from X0,Y0 --to X1,Y1
"""
import argparse
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
import poses

parser = argparse.ArgumentParser()
parser.add_argument('layers')
parser.add_argument('--from', dest='start', required=True)
parser.add_argument('--to', dest='end', required=True)
args = parser.parse_args()
x0, y0 = (float(v) for v in args.start.split(','))
x1, y1 = (float(v) for v in args.end.split(','))
poses.BODY_POINT = (60, 47)
names = poses.assets(41)
bx, by = (v * 2 for v in poses.geometry(41)['bod'])
path = f'{args.layers}/{names["bod"]}.png'
bod = np.asarray(Image.open(path).convert('RGBA')).astype(float)
xs = np.arange(bod.shape[1]) + bx
for y in range(int(y0), int(y1) + 1):
    edge = x0 + (x1 - x0) * (y + 0.5 - y0) / (y1 - y0)
    cover = np.clip(edge - xs, 0, 1)
    sel = xs >= edge - 1
    bod[y - by, sel, 3] = np.minimum(bod[y - by, sel, 3], cover[sel] * 255)
Image.fromarray(bod.round().clip(0, 255).astype(np.uint8)).save(path)
