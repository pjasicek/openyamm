"""Shade the pixels a layer gained since an earlier copy of it: a contact shadow where a filled arm meets the body.

usage: python shade_fresh.py <before.png> <after.png> <out.png> [--factor 0.55] [--ramp 2] [--rows y0,y1]

Pixels opaque in <after> but under half alpha in <before> (within --rows) are darkened to --factor, easing in over
--ramp px from the old edge and softened (sigma 1). Used on girlb's hanging arm (rhd), whose restored strip against
the body was one flat light colour and looked lit through.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('before')
parser.add_argument('after')
parser.add_argument('out')
parser.add_argument('--factor', type=float, default=0.55)
parser.add_argument('--ramp', type=float, default=2)
parser.add_argument('--rows')
args = parser.parse_args()
before = np.asarray(Image.open(args.before).convert('RGBA'))
after = np.asarray(Image.open(args.after).convert('RGBA')).copy()
fresh = (after[..., 3] > 0) & (before[..., 3] < 128)
if args.rows:
    y0, y1 = (int(v) for v in args.rows.split(','))
    keep = np.zeros(fresh.shape[0], bool)
    keep[y0:y1] = True
    fresh &= keep[:, None]
depth = np.clip(ndimage.distance_transform_edt(fresh) / args.ramp, 0, 1)
depth = ndimage.gaussian_filter(depth, 1.0)
factor = 1 - (1 - args.factor) * depth
after[..., :3] = np.clip(after[..., :3] * factor[..., None], 0, 255).astype(np.uint8)
print('shaded px', int(fresh.sum()))
Image.fromarray(after, 'RGBA').save(args.out)
