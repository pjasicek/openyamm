#!/usr/bin/env python3
"""Tier C: the skull belt's end skulls stand 15-19 px proud of the base outline at the hips (reviewers r1-r3): paint
there has no mesh under it and can shift Meshy's fit of the view. In the waist rows only, the master's alpha is cut to
the same-named base master's figure dilated by DILATE px (base/references_hd/<view>.png); RGB is kept (prep_masters
zeroes it under alpha 0). Usage: clip_waist.py <src dir> <out dir>; writes review/masters_prep/waist_c.png."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
ROWS = (0.45, 0.66)
DILATE = 3
crops = []
for v in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
    im = np.asarray(Image.open(src / f'{v}.png').convert('RGBA')).copy()
    base = np.asarray(Image.open(HERE / 'base' / 'references_hd' / f'{v}.png').convert('RGBA'))
    assert base.shape == im.shape, (v, base.shape, im.shape)
    h = im.shape[0]
    fig = ndimage.binary_dilation(base[..., 3] > 127, iterations=DILATE)
    rows = np.zeros(h, bool)
    rows[int(ROWS[0] * h):int(ROWS[1] * h)] = True
    cut = rows[:, None] & ~fig & (im[..., 3] > 0)
    before = im.copy()
    im[cut, 3] = 0
    Image.fromarray(im).save(out / f'{v}.png')
    print(v, 'waist px cut', int(cut.sum()), 'of them alpha >= 128:', int((before[..., 3][cut] >= 128).sum()))
    r0, r1 = int(ROWS[0] * h), int(ROWS[1] * h)
    for arr in (before, im):
        bg = Image.new('RGBA', (im.shape[1], h), (128, 128, 128, 255))
        bg.alpha_composite(Image.fromarray(arr))
        crops.append(bg.crop((150, r0, 874, r1)).convert('RGB'))
W = crops[0].width
sheet = Image.new('RGB', (W * 2 + 8, (crops[0].height + 6) * 5), (30, 30, 30))
for i, c in enumerate(crops):
    sheet.paste(c, ((i % 2) * (W + 8), (i // 2) * (c.height + 6)))
(HERE / 'review' / 'masters_prep').mkdir(parents=True, exist_ok=True)
sheet.save(HERE / 'review' / 'masters_prep' / 'waist_c.png')
