"""Maestro's spider colours from the native standing views (xm1202 pattern, xm1203 black, xm1204 hairy): median sRGB
and linear luminance of the black chitin (value < 0.3), cream (warm, value > 0.5, saturation < 0.6) and purple
(hue 260-340, saturation > 0.25) pixels, plus a red mark (hue < 20 or > 340, saturation > 0.4).
Args: <rise_of_baa native dir>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(sys.argv[1])
for s in ('xm1202', 'xm1203', 'xm1204'):
    a = np.asarray(Image.open(root / s / 'standing_views.png').convert('RGBA')).astype(float) / 255
    px = a.reshape(-1, 4); px = px[px[:, 3] > 0.8][:, :3]
    px = px[px.min(1) < 0.95]
    hsv = np.asarray(Image.fromarray((px[None] * 255).astype(np.uint8)).convert('HSV'))[0].astype(float) / 255
    h, sat, v = hsv[:, 0] * 360, hsv[:, 1], hsv[:, 2]
    lin = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4)
    lum = lin @ np.array([0.2126, 0.7152, 0.0722])
    for name, m in (('all', v >= 0), ('black', v < 0.3), ('cream', (v > 0.5) & (sat < 0.6) & (h > 25) & (h < 70)),
                    ('purple', (h > 260) & (h < 340) & (sat > 0.25)), ('red', ((h < 20) | (h > 340)) & (sat > 0.4) & (v > 0.2)),
                    ('grey', (v >= 0.3) & (sat < 0.15))):
        if m.sum() < 20:
            print('MAESTRO', s, name, 'n', int(m.sum())); continue
        print('MAESTRO %s %-6s n %6d rgb %s lum %.4f p10/p90 %.4f %.4f' % (
            s, name, m.sum(), (np.median(px[m], 0) * 255).round().astype(int), np.median(lum[m]),
            np.percentile(lum[m], 10), np.percentile(lum[m], 90)))
