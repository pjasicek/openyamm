"""Hip input for pose B (girlb, girlc: the same doll type): the canvas box 160,290,300,470 at four times the size, the hip hand left over from
pose A (skin in --skin x0,y0,x1,y1 of the box) covered with the blurred colours around it.

usage: python girlb_mm6/hip_in.py <layer dir> <out.png> [--skin 55,90,90,130] [--row 41]
"""
import argparse
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from scipy import ndimage
import doll

parser = argparse.ArgumentParser()
parser.add_argument('layers')
parser.add_argument('out')
parser.add_argument('--skin', default='55,90,90,130')
parser.add_argument('--row', type=int, default=41)
args = parser.parse_args()
BOX = (160, 290, 300, 470)
x0, y0, x1, y1 = (int(v) for v in args.skin.split(','))
p = np.asarray(doll.pose_picture(args.row, args.layers, (60, 47), 'B').crop(BOX).convert('RGB')).astype(float)
r, g, b = (p[..., i] for i in range(3))
yy, xx = np.mgrid[0:p.shape[0], 0:p.shape[1]]
box = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
skin = box & (r > 120) & (g > 0.55 * r) & (b > 0.45 * r) & (r - b > 25)
skin = ndimage.binary_dilation(ndimage.binary_closing(skin, iterations=3), iterations=2) & box
skin &= np.abs(p - [52, 48, 44]).max(2) > 12
near = ndimage.distance_transform_edt(skin, return_distances=False, return_indices=True)
p = np.where(skin[..., None], ndimage.gaussian_filter(p[near[0], near[1]], (3, 3, 0)), p)
Image.fromarray(p.clip(0, 255).astype(np.uint8)).resize((560, 720), Image.LANCZOS).save(args.out)
print('covered', int(skin.sum()))
