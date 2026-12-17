#!/usr/bin/env python3
"""Crossbowman A skin probe: crops of the body master's face (masters_a front/3q) and of the head views, side by side,
with the mean colour of skin-like pixels (hue 5-40 deg, sat 0.2-0.75, value 0.2-0.95) printed.
Usage: skin_probe.py <out png> <image> [image ...]  (each image may carry :x0,y0,x1,y1 as a crop box)"""
import sys

import numpy as np
from PIL import Image

out = sys.argv[1]
tiles = []
for arg in sys.argv[2:]:
    path, _, box = arg.partition(':')
    im = Image.open(path).convert('RGBA')
    if box:
        im = im.crop(tuple(int(v) for v in box.split(',')))
    a = np.asarray(im).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
    skin = (al > 0.5) & (hue > 5) & (hue < 40) & (sat > 0.2) & (sat < 0.75) & (mx > 0.2) & (mx < 0.95)
    m = rgb[skin].mean(0) * 255 if skin.any() else np.zeros(3)
    lum = (0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2])
    print(f'{arg}: skin px {int(skin.sum())} mean RGB {m.round(1)} lum {lum:.1f}')
    t = im.convert('RGB')
    t.thumbnail((400, 400))
    tiles.append(t)
W = sum(t.width for t in tiles)
H = max(t.height for t in tiles)
sheet = Image.new('RGB', (W, H), (128, 128, 128))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width
sheet.save(out)
print('WROTE', out)
