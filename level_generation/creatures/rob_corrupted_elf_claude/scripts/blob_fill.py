#!/usr/bin/env python3
"""Inpaint a small paint fault in a texture: inside --box (texture px), texels whose colour differs from the box's
7x7 median-filtered colour by more than --thr (sum of RGB differences), dilated by 1 px, are refilled by iterated
neighbour averaging from the texels around them (a harmonic fill). Used on tier A's head paint for a dotted dark and
white blob under the figure's left eye (texels no master saw cleanly). Usage:
blob_fill.py <in png> <out png> --box x0,y0,x1,y1 [--thr 40] [--copy-mask]"""
import argparse
import shutil

import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--box', required=True)
ap.add_argument('--thr', type=float, default=40)
ap.add_argument('--copy-mask', action='store_true')
a = ap.parse_args()
x0, y0, x1, y1 = [int(v) for v in a.box.split(',')]
img = np.asarray(Image.open(a.src).convert('RGB')).astype(np.float32)
sub = img[y0:y1, x0:x1]
med = np.stack([ndimage.median_filter(sub[..., c], size=7) for c in range(3)], -1)
bad = np.abs(sub - med).sum(-1) > a.thr
bad = ndimage.binary_dilation(bad)
bad[[0, -1], :] = False
bad[:, [0, -1]] = False
fill = sub.copy()
fill[bad] = med[bad]
k = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], np.float32) / 4
for _ in range(400):
    avg = np.stack([ndimage.convolve(fill[..., c], k, mode='nearest') for c in range(3)], -1)
    fill[bad] = avg[bad]
img[y0:y1, x0:x1] = fill
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(a.out)
if a.copy_mask:
    shutil.copy(a.src.replace('.png', '_mask.png'), a.out.replace('.png', '_mask.png'))
print(f'refilled {bad.sum()} texels in box {a.box} -> {a.out}')
