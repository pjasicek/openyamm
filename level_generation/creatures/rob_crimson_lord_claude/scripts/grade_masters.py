#!/usr/bin/env python3
"""Crimson Lord master edits before the upload (orchestrator 2026-12-11: head toward Maestro's gaunt grey vampire with
black hair; shoes one colour, black). Per view:
- head (rows above HEAD_ROWS of the figure's height, from the alpha top): hair (value 0.12-0.62, saturation < 0.09: neutral grey)
  darkened to near black (value x 0.42, strand contrast kept); skin (warm hue, value >= 0.25, saturation 0.06-0.45, not the red eyes)
  desaturated to grey (saturation x 0.35, value x 0.93);
- boots (rows below BOOT_ROWS of the figure height): brown leather (hue 0-50, saturation > 0.12) desaturated and
  darkened to the other views' black (saturation x 0.15, value x 0.8).
Usage: grade_masters.py <in dir> <out dir>"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD_ROWS, BOOT_ROWS = 0.115, 0.70
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    im = np.asarray(Image.open(src / f'{v}.png').convert('RGBA')).copy()
    rgb, a = im[..., :3], im[..., 3]
    hsv = np.asarray(Image.fromarray(rgb).convert('HSV'), np.float32) / 255
    H, S, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    rows = np.nonzero((a > 127).any(1))[0]
    top, bot = rows[0], rows[-1]
    y = (np.arange(im.shape[0])[:, None] - top) / (bot - top)
    y = np.broadcast_to(y, a.shape)
    head = (y < HEAD_ROWS) & (a > 0)
    hair = head & (V >= 0.12) & (V < 0.62) & (S < 0.09)          # grey hair is neutral; shaded skin stays warm
    # hair is one mass on the crown: opened, the largest component kept (shaded jaw and the collar lining fall out),
    # holes filled, feathered 1.5 px
    hm = ndimage.binary_opening(hair, iterations=3)
    lab, n = ndimage.label(hm)
    if n:
        hm = lab == (1 + int(np.argmax(ndimage.sum(hm, lab, range(1, n + 1)))))
    hm = ndimage.binary_fill_holes(ndimage.binary_dilation(hm, iterations=2)) & head & (S < 0.16)
    hw = ndimage.gaussian_filter(hm.astype(np.float32), 1.5)
    hair = hw > 0.02
    skin = head & (V >= 0.25) & (S >= 0.06) & (S < 0.45) & ((H < 50) | (H > 340)) & ~hair
    boots = (y > BOOT_ROWS) & (a > 0) & ((H < 50) | (H > 340)) & (S > 0.12)
    S2, V2 = S.copy(), V.copy()
    V2 *= 1 - 0.58 * hw
    S2[skin] *= 0.35
    V2[skin] *= 0.93
    S2[boots] *= 0.15
    V2[boots] *= 0.8
    out = np.stack([hsv[..., 0], S2, V2], -1)
    rgb2 = np.asarray(Image.fromarray((np.clip(out, 0, 1) * 255).round().astype(np.uint8), 'HSV').convert('RGB'))
    im[..., :3] = rgb2
    Image.fromarray(im).save(dst / f'{v}.png')
    print(v, 'hair', int(hair.sum()), 'skin', int(skin.sum()), 'boots', int(boots.sum()))
