#!/usr/bin/env python3
"""Lane L6: light low-saturation pixels (sclera) in a box of a rendered shot: count, mean value and rgb; writes the
box scaled x6. Usage: l6_shot_eye_probe.py <shot png> <x0> <y0> <x1> <y1> <out png> [sat max 0.25] [value min 0.45]"""
import sys

import numpy as np
from PIL import Image

shot, x0, y0, x1, y1, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
smax = float(sys.argv[7]) if len(sys.argv) > 7 else 0.25
vmin = float(sys.argv[8]) if len(sys.argv) > 8 else 0.45
img = np.asarray(Image.open(shot).convert('RGB'))[y0:y1, x0:x1]
col = img.astype(np.float64) / 255
mx, mn = col.max(-1), col.min(-1)
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
s = (sat < smax) & (mx >= vmin)
print(f'{shot.split("/")[-1]} box {x0},{y0}-{x1},{y1}: sclera px {int(s.sum())} value {mx[s].mean():.3f} '
      f'p90 {np.percentile(mx[s], 90):.3f} rgb {(col[s].mean(0) * 255).round().tolist()}' if s.any() else 'none')
Image.fromarray(img).resize(((x1 - x0) * 6, (y1 - y0) * 6), Image.NEAREST).save(out)
