#!/usr/bin/env python3
"""T -> R phase, lane B1: mean colour, HSV and pixel share of hue classes in images (masters against paints), to see
whether a paint drifted from its masters in one class (gold trim, blue armour, red kilt, skin). Alpha 0 pixels and
near-black gutters are skipped.
Usage: t2r_hue_stats.py <png> [<png> ...]"""
import colorsys
import sys

import numpy as np
from PIL import Image

CLASSES = {'gold/yellow': (35, 65, 0.45), 'blue': (205, 255, 0.35), 'red': (-20, 18, 0.4), 'skin/orange': (15, 35, 0.3)}
for path in sys.argv[1:]:
    im = np.array(Image.open(path).convert('RGBA')).reshape(-1, 4).astype(np.float64)
    im = im[(im[:, 3] > 200) & (im[:, :3].max(1) > 12)]
    if len(im) > 400000:
        im = im[np.random.default_rng(0).choice(len(im), 400000, replace=False)]
    rgb = im[:, :3] / 255
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in rgb])
    h = hsv[:, 0] * 360
    out = []
    for name, (lo, hi, smin) in CLASSES.items():
        hh = np.where(h > 180, h - 360, h) if lo < 0 else h
        m = (hh >= lo) & (hh < hi) & (hsv[:, 1] >= smin) & (hsv[:, 2] > 0.15)
        if m.sum() == 0:
            continue
        c = (rgb[m].mean(0) * 255).round().astype(int)
        out.append(f'{name} {100 * m.mean():.1f}% rgb {tuple(c)} s {hsv[m, 1].mean():.2f} v {hsv[m, 2].mean():.2f}')
    print(path.split('/')[-1], '|', ' | '.join(out))
