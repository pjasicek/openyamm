#!/usr/bin/env python3
"""Tier C hair value against Maestro (coordinator 2026-12-11: xm1102's snake hair is dark grey-black, ours pale
silver): mean luminance of the low-saturation pixels in the top HEAD fraction of the figure, Maestro's stand frames
(views 0-4) against our viewer shots review/shots/vm_c_<view>.png. Usage: hair_value.py [head fraction 0.17]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
NATIVE = HERE.parent / 'rise_of_baa' / 'native' / 'xm1102' / 'stand'
FRAC = float(sys.argv[1]) if len(sys.argv) > 1 else 0.17
VIEWS = ['front', 'quarter', 'right', 'rear', 'back']


def hair(img, bg=None):
    a = np.asarray(img.convert('RGBA'), np.float64)
    rgb = a[..., :3]
    if bg is None:
        fg = a[..., 3] > 128
    else:
        fg = np.abs(rgb - bg).sum(-1) > 30
    ys, xs = np.nonzero(fg)
    top, bot = ys.min(), ys.max()
    band = fg & (np.arange(fg.shape[0])[:, None] <= top + FRAC * (bot - top))
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    pick = band & (sat < 0.25)
    lum = rgb @ [0.2126, 0.7152, 0.0722]
    return float(lum[pick].mean()), int(pick.sum())


ratios = []
for i, v in enumerate(VIEWS):
    m, mn = hair(Image.open(NATIVE / f'xm1102sa{i}.png'))
    shot = Image.open(HERE / 'review' / 'shots' / f'vm_c_{v}.png').convert('RGB')
    bg = np.asarray(shot, np.float64)[5, 5]
    o, on = hair(shot, bg)
    ratios.append(m / o)
    print(f'view {i} {v:8s} maestro hair {m:5.1f} ({mn} px) | ours {o:5.1f} ({on} px) | ratio {m / o:.2f}')
print(f'mean ratio maestro/ours {np.mean(ratios):.2f}')
