#!/usr/bin/env python3
"""Head masters for the per-tier head retextures (L1, 2026-12-11: references_hd/head/, head/tier_b/, head/tier_c/;
1254x1254 RGBA, 01_front, 02_back, 03_left, 04_right, alpha = the base head view's) into requests/head_masters_<t>/:
alpha < 16 set to 0 and RGB zeroed under alpha 0 (the upload rule). Nothing else changes.
Usage: prep_head_masters.py a b c"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
SRC = {'a': HERE / 'references_hd' / 'head', 'b': HERE / 'references_hd' / 'head' / 'tier_b',
       'c': HERE / 'references_hd' / 'head' / 'tier_c'}
for t in sys.argv[1:]:
    dst = HERE / 'requests' / f'head_masters_{t}'
    dst.mkdir(parents=True, exist_ok=True)
    for v in ('01_front', '02_back', '03_left', '04_right'):
        im = np.asarray(Image.open(SRC[t] / f'{v}.png').convert('RGBA')).copy()
        low = im[..., 3] < 16
        im[low, 3] = 0
        im[im[..., 3] == 0, :3] = 0
        Image.fromarray(im).save(dst / f'{v}.png')
        print(t, v, 'alpha < 16 cleared', int(low.sum()), 'opaque', int((im[..., 3] > 0).sum()))
