#!/usr/bin/env python3
"""Head masters for the head retexture (L1's references_hd/head/, 2026-12-11: pale ashen skin, dark sunken eye
sockets, amber eyes) into requests/head_masters_a/ with the upload rule: alpha < 16 set to 0 and RGB zeroed under
alpha 0; alpha otherwise untouched. Writes review/head/prep_a.png (the four views on grey).
Usage (project folder): prep_head_masters.py"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / 'references_hd' / 'head'
OUT = HERE / 'requests' / 'head_masters_a'
VIEWS = ('01_front', '02_back', '03_left', '04_right')
OUT.mkdir(parents=True, exist_ok=True)
(HERE / 'review' / 'head').mkdir(parents=True, exist_ok=True)
tiles = []
for v in VIEWS:
    a = np.asarray(Image.open(SRC / f'{v}.png').convert('RGBA')).copy()
    low = a[..., 3] < 16
    a[low] = 0
    Image.fromarray(a).save(OUT / f'{v}.png')
    grey = np.full(a.shape[:2] + (3,), 128.0)
    al = a[..., 3:4] / 255.0
    tiles.append((a[..., :3] * al + grey * (1 - al)).astype(np.uint8))
    print(v, a.shape, 'cleared', int(low.sum()), 'opaque', int((a[..., 3] > 0).sum()))
sheet = Image.fromarray(np.concatenate(tiles, 1)).resize((4 * 512, 512), Image.Resampling.LANCZOS)
sheet.save(HERE / 'review' / 'head' / 'prep_a.png')
print('WROTE', OUT, HERE / 'review' / 'head' / 'prep_a.png')
