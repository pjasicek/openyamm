#!/usr/bin/env python3
"""Maestro's chest griffin colour (texture polish, rob_POLISH 2026-12-11), from a stand frame and a hand-picked chest
box (frame pixels): the emblem is the emblem-coloured pixels inside the box (A: blue on the grey-white surcoat, B:
white on the blue tunic), the cloth is the tunic-coloured pixels inside the box. Prints median sRGB / HSV and linear
luminance of both, luminance percentiles of the emblem (its own shading) and writes a debug overlay.
Usage: polish_maestro_emblem.py <tier a|b> <frame png> <x0,y0,x1,y1> <overlay png>"""
import colorsys
import sys
import numpy as np
from PIL import Image
tier, src, box, dbg = sys.argv[1:5]
x0, y0, x1, y1 = [int(v) for v in box.split(',')]
im = np.asarray(Image.open(src).convert('RGBA')).astype(float) / 255
rgb, a = im[..., :3], im[..., 3] > 0.5
hsv = np.asarray(Image.fromarray((rgb * 255).astype(np.uint8)).convert('HSV')).astype(float) / 255
H, S, V = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
inbox = np.zeros_like(a); inbox[y0:y1, x0:x1] = True
blue = a & inbox & (H > 205) & (H < 262) & (S > 0.3)
white = a & inbox & (S < 0.25) & (V > 0.4)
emb, cloth = (blue, white) if tier == 'a' else (white, blue)
lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4) @ [0.2126, 0.7152, 0.0722]
for name, m in (('emblem', emb), ('cloth', cloth)):
    med = np.median(rgb[m], 0)
    h, s, v = colorsys.rgb_to_hsv(*med)
    p = np.percentile(lin[m], [10, 50, 90])
    print('%s %-6s n %4d rgb %s hsv (%.0f, %.2f, %.2f) lum p10/50/90 %.4f %.4f %.4f' % (
        tier.upper(), name, m.sum(), (med * 255).round().astype(int), h * 360, s, v, *p))
ov = (rgb * 0.5 * 255).astype(np.uint8)
ov[emb] = (255, 255, 0); ov[cloth] = (0, 255, 0)
ov[y0, x0:x1] = ov[y1 - 1, x0:x1] = (255, 0, 255); ov[y0:y1, x0] = ov[y0:y1, x1 - 1] = (255, 0, 255)
Image.fromarray(ov).resize((ov.shape[1] * 3, ov.shape[0] * 3), Image.NEAREST).save(dbg)
