#!/usr/bin/env python3
"""Tier C 02_back (orchestrator 2026-12-11): the loincloth's torn hem hangs over the tail root, which the mesh does not
have (the cloth would paint onto the tail): red cloth pixels (hue < 15 or > 340, saturation > 0.35) below row Y0
(the crotch line, review/masters_prep/c02_hem.png) become transparent (dilated 2 px), so Meshy fills the tail root
from the other views. Other views copied unchanged. Usage: mask_hem.py <tier dir> <out dir>"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

Y0 = 768
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
for v in ['00_three_quarter', '01_front', '03_left', '04_right']:
    shutil.copy2(src / f'{v}.png', dst / f'{v}.png')
im = np.asarray(Image.open(src / '02_back.png').convert('RGBA')).copy()
h = np.asarray(Image.fromarray(im[..., :3]).convert('HSV'), np.float32) / 255
H, S = h[..., 0] * 360, h[..., 1]
red = ((H < 15) | (H > 340)) & (S > 0.35) & (im[..., 3] > 0)
red[:Y0] = False
red = ndimage.binary_dilation(red, iterations=2)
im[red] = 0
Image.fromarray(im).save(dst / '02_back.png')
print('hem pixels cleared', int(red.sum()))
