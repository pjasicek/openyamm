"""Make a layer's half-transparent pixels in a box solid, each in the colour of the nearest solid pixel (the bottom
edge of the upper arm where the forearm layer joins below: the soft edge showed as a dotted line).

usage: python solid_edge.py <layer.png> <out.png> --box x0,y0,x1,y1 [--min 1]
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--box', required=True)
parser.add_argument('--min', type=int, default=1)
args = parser.parse_args()

x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
a = np.asarray(Image.open(args.layer).convert('RGBA')).astype(np.float64)
box = np.zeros(a.shape[:2], bool)
box[y0:y1, x0:x1] = True
soft = box & (a[..., 3] >= args.min) & (a[..., 3] < 250)
_, (iy, ix) = ndimage.distance_transform_edt(a[..., 3] < 250, return_indices=True)
a[..., :3][soft] = a[..., :3][iy[soft], ix[soft]]
a[..., 3][soft] = 255
print('solid px', int(soft.sum()))
Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
