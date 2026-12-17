#!/usr/bin/env python3
"""Median colour per luminance band of a cut-out creature image (alpha or red-on-grey viewer shot), to read how hue
moves from shadow to highlight. Usage: hue_by_lum.py <image> [--box x0,y0,x1,y1]"""
import colorsys, sys
import numpy as np
from PIL import Image
a = sys.argv[1:]
im = Image.open(a[0])
if '--box' in a:
    b = [float(x) for x in a[a.index('--box') + 1].split(',')]; w, h = im.size
    im = im.crop((int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)))
rgba = np.asarray(im.convert('RGBA')).astype(float) / 255
rgb = rgba[..., :3]
m = rgba[..., 3] > 0.9 if (rgba[..., 3] < 0.5).mean() > 0.05 else (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.06)
px = rgb[m]
lin = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4)
lum = lin @ [0.2126, 0.7152, 0.0722]
qs = [0, 10, 30, 50, 70, 90, 97, 100]
edges = np.percentile(lum, qs)
for lo, hi, q0, q1 in zip(edges[:-1], edges[1:], qs[:-1], qs[1:]):
    s = (lum >= lo) & (lum <= hi)
    c = np.median(px[s], 0)
    hh, ss, vv = colorsys.rgb_to_hsv(*c)
    print('p%2d-%3d lum %.4f rgb %s hue %5.1f sat %.2f' % (q0, q1, np.median(lum[s]), (c * 255).round().astype(int), hh * 360, ss))
