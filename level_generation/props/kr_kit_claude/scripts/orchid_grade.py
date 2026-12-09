#!/usr/bin/env python3
"""kr_orchid_bank's regrade (K6's lesson: regrade a region, do not repaint): Meshy painted the orchid blooms
cream-yellow and the leaves yellow-olive. On the graded paint (kept as maps/basecolor_paint.png), bright warm texels
(the blooms) become white with low-frequency patches of pale pink (white and pale-pink moth orchids, intended view
d04_v3), mid and dark yellow-greens (the leaves) turn a deeper green; the pale tiles keep their tone. Gutters are
re-filled by maps.py's pass only, so this runs on the filled map and keeps its padding (a per-texel colour map).
Usage: orchid_grade.py <prop>"""
import os
import shutil
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

name = sys.argv[1]
maps = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', name, 'maps')
src = os.path.join(maps, 'basecolor_paint.png')
if not os.path.exists(src):
    shutil.copy2(os.path.join(maps, 'basecolor.png'), src)
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
r, g, b = a[..., 0], a[..., 1], a[..., 2]
lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
warm = np.clip((r - b - 0.12) / 0.25, 0, 1)
bloom = np.clip((lum - 0.55) / 0.15, 0, 1) * warm
leaf = np.clip((g - b - 0.08) / 0.2, 0, 1) * np.clip((0.62 - lum) / 0.15, 0, 1)
rng = np.random.default_rng(7)
pink = np.clip((gaussian_filter(rng.random(lum.shape), 40) - 0.5) * 12 + 0.5, 0, 1)
white = np.stack([0.95, 0.94, 0.93] * 1, -1) if False else np.array([0.95, 0.94, 0.93])
blush = np.array([0.95, 0.80, 0.88])
target = (white * (1 - pink[..., None] * 0.7) + blush * pink[..., None] * 0.7) * (0.75 + 0.3 * lum[..., None])
out = a * (1 - bloom[..., None]) + target * bloom[..., None]
deep = np.stack([r * 0.62, g * 0.92, b * 1.05 + 0.02], -1)
out = out * (1 - leaf[..., None] * 0.85) + deep * leaf[..., None] * 0.85
Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)).save(os.path.join(maps, 'basecolor.png'), optimize=True)
print('ORCHID_GRADE bloom share', round(float((bloom > 0.5).mean()) * 100, 1), '% leaf share',
      round(float((leaf > 0.5).mean()) * 100, 1), '%')
