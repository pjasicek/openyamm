"""Lay the original MM6 doll's head (hair, headband, lock) onto a composed pose A, scaled at the eyes.

usage: python girla_mm6/mm6_head_on.py <mm6 body.png> <in_poseA.png> <mask_A.png> <out.png> [--eyes X,Y] [--sx F]
       [--xknots P0,P1,P2] [--mm6-eyes X,Y] [--edges L,R] [--neck-x X] [--hair blond|dark|auburn] [--lock y0,y1,x0,slope]

The MM6 eye middle (--mm6-eyes, girla 61.5,25) lands on pose A's --eyes (default 390,128), 4.27 pose pixels per MM6
pixel (eye distance 15 -> 64). --xknots: pose x of the MM6 hair's left edge, eye middle and right edge (--edges, girla
43,86), linear between and beyond, so the hair fills the outline on both sides while face and neck stay centred.
--sx: other horizontal scale instead. --scale: the whole head that much larger (girlc 1.2). Down to MM6 row 52 the MM6 head replaces the old head (fading out below row 52
except the neck column around --neck-x and the hair); between the --lock rows only its hair right of x0 + (60 - y) *
slope (the lock beside the neck, girla 50,66,67,0.4) is laid on. --hair: what counts as hair (blond: golden; dark:
black or blue-black; auburn: red-brown, girlc). Nothing goes outside mask_A.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('mm6')
parser.add_argument('pose')
parser.add_argument('mask')
parser.add_argument('out')
parser.add_argument('--eyes', default='390,128')
parser.add_argument('--sx', type=float)
parser.add_argument('--scale', type=float, default=1.0, help='head size factor on top of 4.27')
parser.add_argument('--xknots')
parser.add_argument('--mm6-eyes', default='61.5,25')
parser.add_argument('--edges', default='43,86')
parser.add_argument('--neck-x', type=float)
parser.add_argument('--hair', default='blond', choices=('blond', 'dark', 'auburn'))
parser.add_argument('--lock', default='50,66,67,0.4')
args = parser.parse_args()
S = 4.27 * args.scale
MM6_EYES = tuple(float(v) for v in args.mm6_eyes.split(','))
POSE_EYES = tuple(float(v) for v in args.eyes.split(','))
NECK_X = args.neck_x if args.neck_x is not None else MM6_EYES[0]
GREY = 128.0
src = np.asarray(Image.open(args.mm6).convert('RGB')).astype(float)
magenta = (src[..., 0] > 200) & (src[..., 1] < 60) & (src[..., 2] > 200)
alpha = (~magenta).astype(float) * 255
pose = np.asarray(Image.open(args.pose).convert('RGB')).astype(float)
mask = np.asarray(Image.open(args.mask).convert('L')).astype(float) / 255
h, w = pose.shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(float)
sx = MM6_EYES[0] + (xx - POSE_EYES[0]) / (args.sx or S)
if args.xknots:
    kp = [float(v) for v in args.xknots.split(',')]
    km = [float(v) for v in args.edges.split(',')]
    km = [km[0], MM6_EYES[0], km[1]]
    left = km[0] + (xx - kp[0]) * (km[1] - km[0]) / (kp[1] - kp[0])
    right = km[1] + (xx - kp[1]) * (km[2] - km[1]) / (kp[2] - kp[1])
    sx = np.where(xx < kp[1], left, right)
sy = MM6_EYES[1] + (yy - POSE_EYES[1]) / S
pm = src * alpha[..., None] / 255
a = ndimage.map_coordinates(alpha, [sy, sx], order=1, mode='constant') / 255
c = np.dstack([ndimage.map_coordinates(pm[..., k], [sy, sx], order=3, mode='constant') for k in range(3)])
c = c / np.maximum(a[..., None], 1e-3)
r, g, b = c[..., 0], c[..., 1], c[..., 2]
if args.hair == 'blond':
    hair = (g > 0.45 * r) & (b < 0.38 * r) & (r > 60)
elif args.hair == 'auburn':
    hair = ((g < 0.5 * r) & (r < 210)) | (c.max(-1) < 60)
else:
    hair = (c.max(-1) < 75) | ((b > r + 8) & (c.max(-1) < 140))
hair = ndimage.binary_opening(hair, iterations=2)
hair_soft = ndimage.gaussian_filter(hair.astype(float), 1.0)
neck = np.clip((12 - np.abs(sx - NECK_X)) / 2, 0, 1)
head_part = np.clip((58 - sy) / 6, 0, 1) * np.where(sy > 46, np.maximum(neck, hair_soft), 1)
ly0, ly1, lx0, slope = (float(v) for v in args.lock.split(','))
lock = hair & (sy >= ly0) & (sy < ly1) & (sx > lx0 + (60 - sy) * slope)
lab, n = ndimage.label(lock)
sizes = ndimage.sum(lock, lab, range(1, n + 1))
lock = np.isin(lab, 1 + np.flatnonzero(sizes >= 150))
lock_part = ndimage.gaussian_filter(lock.astype(float), 1.0)
wgt = np.where(sy < 58, a * head_part, 0) + np.where(sy >= ly0, a * lock_part, 0)
wgt = np.clip(wgt, 0, 1)
# the old head goes: down to MM6 row 52 the backdrop is grey wherever the MM6 head is not
near = np.abs(xx - POSE_EYES[0]) < 130 * args.scale
old = near & (sy < 52)
res = pose.copy()
res[old] = GREY
res = res * (1 - wgt[..., None]) + c * wgt[..., None]
res = res * mask[..., None] + GREY * (1 - mask[..., None])
Image.fromarray(res.clip(0, 255).astype(np.uint8)).save(args.out)
