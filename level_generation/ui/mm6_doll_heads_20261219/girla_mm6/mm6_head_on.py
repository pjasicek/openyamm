"""Lay the original MM6 doll's head (hair, headband, lock) onto a composed pose A, scaled at the eyes.

usage: python girla_mm6/mm6_head_on.py <mm6 body.png> <in_poseA.png> <mask_A.png> <out.png> [--eyes X,Y] [--sx F] [--xknots P0,P1,P2]
--xknots: pose x of the MM6 hair's left edge (x 43), eye middle (61.5) and right edge (86), linear between and beyond,
so the hair fills the outline on both sides while the face and neck stay centred. --sx: other horizontal scale, so the MM6 hair fits inside the outline with its own round edge.
The MM6 eye middle (61.5, 25) lands on pose A's (390, 128) or --eyes, 4.27 pose pixels per MM6 pixel (eye distance 15 -> 64).
Above MM6 row 50 the MM6 head replaces the old head; below it only its hair-coloured pixels (the lock) are laid on.
Nothing goes outside mask_A.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

mm6_path, pose_path, mask_path, out = sys.argv[1:5]
S, MM6_EYES = 4.27, (61.5, 25.0)
POSE_EYES = tuple(float(v) for v in sys.argv[sys.argv.index('--eyes') + 1].split(',')) if '--eyes' in sys.argv \
    else (390.0, 128.0)
GREY = 128.0
src = np.asarray(Image.open(mm6_path).convert('RGB')).astype(float)
magenta = (src[..., 0] > 200) & (src[..., 1] < 60) & (src[..., 2] > 200)
alpha = (~magenta).astype(float) * 255
pose = np.asarray(Image.open(pose_path).convert('RGB')).astype(float)
mask = np.asarray(Image.open(mask_path).convert('L')).astype(float) / 255
h, w = pose.shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(float)
SX = float(sys.argv[sys.argv.index('--sx') + 1]) if '--sx' in sys.argv else S
sx = MM6_EYES[0] + (xx - POSE_EYES[0]) / SX
if '--xknots' in sys.argv:
    kp = [float(v) for v in sys.argv[sys.argv.index('--xknots') + 1].split(',')]
    km = [43.0, MM6_EYES[0], 86.0]
    left = km[0] + (xx - kp[0]) * (km[1] - km[0]) / (kp[1] - kp[0])
    right = km[1] + (xx - kp[1]) * (km[2] - km[1]) / (kp[2] - kp[1])
    sx = np.where(xx < kp[1], left, right)
sy = MM6_EYES[1] + (yy - POSE_EYES[1]) / S
pm = src * alpha[..., None] / 255
a = ndimage.map_coordinates(alpha, [sy, sx], order=1, mode='constant') / 255
c = np.dstack([ndimage.map_coordinates(pm[..., k], [sy, sx], order=3, mode='constant') for k in range(3)])
c = c / np.maximum(a[..., None], 1e-3)
r, g, b = c[..., 0], c[..., 1], c[..., 2]
hair = (g > 0.45 * r) & (b < 0.38 * r) & (r > 60)
hair = ndimage.binary_opening(hair, iterations=2)
hair_soft = ndimage.gaussian_filter(hair.astype(float), 1.0)
head_part = np.clip((58 - sy) / 6, 0, 1) * np.where(sy > 46, np.maximum(np.clip((12 - np.abs(sx - 61.5)) / 2, 0, 1), hair_soft), 1)
lock = hair & (sy >= 50) & (sy < 66) & (sx > 67 + (60 - sy) * 0.4)
lab, n = ndimage.label(lock)
sizes = ndimage.sum(lock, lab, range(1, n + 1))
lock = np.isin(lab, 1 + np.flatnonzero(sizes >= 150))
lock_part = lock.astype(float)
lock_part = ndimage.gaussian_filter(lock_part, 1.0)
wgt = np.where(sy < 58, a * head_part, 0) + np.where(sy >= 50, a * lock_part, 0)
wgt = np.clip(wgt, 0, 1)
# the old head goes: down to MM6 row 52 the backdrop is grey wherever the MM6 head is not
near = np.abs(xx - POSE_EYES[0]) < 130
old = near & (sy < 52)
res = pose.copy()
res[old] = GREY
res = res * (1 - wgt[..., None]) + c * wgt[..., None]
res = res * mask[..., None] + GREY * (1 - mask[..., None])
Image.fromarray(res.clip(0, 255).astype(np.uint8)).save(out)
