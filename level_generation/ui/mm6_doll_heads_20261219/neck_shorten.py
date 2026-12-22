"""Shorten a doll's neck: the head moves down by --drop rows, the neck between --chin and --base is squeezed to make
room, inside the band of columns --band x0,x1 (eased over --fade columns); the shoulders outside it stay put.

usage: python neck_shorten.py <body.png> <out.png> --chin 106 --base 130 --drop 6 --band 30,106 [--fade 8]

Rows are the layer's own rows (a padded free body included).
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--chin', type=int, required=True)
parser.add_argument('--base', type=int, required=True)
parser.add_argument('--drop', type=float, required=True)
parser.add_argument('--band', required=True)
parser.add_argument('--fade', type=int, default=8)
args = parser.parse_args()

pixels = np.asarray(Image.open(args.body).convert('RGBA')).astype(np.float64)
h, w = pixels.shape[:2]
x0, x1 = (int(v) for v in args.band.split(','))
cols = np.arange(w)
weight = np.clip(np.minimum(cols - x0, x1 - cols) / max(args.fade, 1) + 0.5, 0, 1)
y = np.arange(h, dtype=np.float64)
c, b = args.chin, args.base


def source_rows(drop):
    src = y.copy()
    head = y < c + drop
    src[head] = y[head] - drop
    neck = (y >= c + drop) & (y < b)
    src[neck] = c + (y[neck] - c - drop) * (b - c) / (b - c - drop)
    return src


src_y = np.stack([source_rows(args.drop * wgt) for wgt in weight], axis=1)
alpha = pixels[..., 3:] / 255
pre = np.dstack([pixels[..., :3] * alpha, pixels[..., 3:]])
coords = [src_y, np.broadcast_to(cols[None, :].astype(float), (h, w))]
warped = np.dstack([ndimage.map_coordinates(pre[..., k], coords, order=1, cval=0) for k in range(4)])
a = warped[..., 3:] / 255
out = np.dstack([np.where(a > 0, warped[..., :3] / np.maximum(a, 1e-6), 0), warped[..., 3:]])
Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
