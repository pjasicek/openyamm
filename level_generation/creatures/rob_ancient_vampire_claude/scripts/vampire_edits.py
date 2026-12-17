#!/usr/bin/env python3
"""Ancient Vampire master edits before the upload (orchestrator 2026-12-11), on the head-aligned set (align_head.py):
- eyes toward dark sockets: around each eye centre (picked on review/masters_prep/eyes_grid.png) a soft dark socket
  (value x 0.4 at the centre, Gaussian sigma 6 px) and the orange irises (hue 12-60, saturation > 0.3, within 9 px)
  value x 0.15;
- the orange front-panel strip below the belt (front view): belt rows found as rows with > 150 orange pixels in
  x 420-605; below them to row 800, orange pixels in x 430-600 take the robe from 75 px to the right (grey wool), edge
  feathered 1 px.
Usage: vampire_edits.py <in dir> <out dir>"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

EYES = {'00_three_quarter': [(545, 139), (587, 139)], '01_front': [(487, 115), (535, 115)],
        '03_left': [(352, 109)], '04_right': [(666, 130)]}
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)


def hsv_of(rgb):
    h = np.asarray(Image.fromarray(rgb).convert('HSV'), np.float32) / 255
    return h[..., 0] * 360, h[..., 1], h[..., 2]


for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    im = np.asarray(Image.open(src / f'{v}.png').convert('RGBA')).copy()
    rgb = im[..., :3].astype(np.float32)
    H, S, V = hsv_of(im[..., :3])
    yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]
    mult = np.ones(im.shape[:2], np.float32)
    for cx, cy in EYES.get(v, []):
        d2 = (xx - cx) ** 2 + (yy - cy) ** 2
        mult *= 1 - 0.6 * np.exp(-d2 / (2 * 6.0 ** 2))
        iris = (d2 < 81) & (H > 12) & (H < 60) & (S > 0.3)
        mult[iris] *= 0.375                       # with the socket's 0.4 at the centre: iris about 0.15
    mult = np.clip(mult, 0.05, 1)
    rgb *= mult[..., None]
    n_strip = 0
    if v == '01_front':
        o = (H > 12) & (H < 50) & (S > 0.45) & (im[..., 3] > 200)
        belt = [y for y in range(460, 640) if o[y, 420:606].sum() > 150]
        y0 = max(belt) + 2
        strip = np.zeros_like(o)
        strip[y0:800, 430:600] = o[y0:800, 430:600]
        strip = ndimage.binary_dilation(strip, iterations=1)
        w = ndimage.gaussian_filter(strip.astype(np.float32), 1.0)
        w = np.clip(w * 1.5, 0, 1)
        src_rgb = np.roll(rgb, -75, axis=1)
        rgb = rgb * (1 - w[..., None]) + src_rgb * w[..., None]
        n_strip = int(strip.sum())
        print(v, 'belt rows', min(belt), max(belt))
    im[..., :3] = np.clip(rgb, 0, 255).round().astype(np.uint8)
    Image.fromarray(im).save(dst / f'{v}.png')
    print(v, 'eyes', len(EYES.get(v, [])), 'strip px', n_strip)
