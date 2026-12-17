"""Where are the base head paint's bright brass texels (rivets, bands) that the metal class misses? Prints counts per
material class and height band for hue 30-55, saturation > 0.45, value > 0.5 texels; writes review/paint_c/head_brass.png
(those texels white on the head paint). Usage: head_brass_probe.py"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
col = np.asarray(Image.open(HERE / 'base' / 'textures' / 'gua_head_basecolor.png').convert('RGB'))
cls = np.asarray(Image.open(HERE / 'base' / 'textures' / 'gua_head_material_classes.png'))
r = np.load(HERE / 'work' / 'head_raster1024.npz')
cov = r['tri_id'] >= 0
y = np.zeros(cov.shape)
y[cov] = (r['xyz'][r['tri_id'][cov]][:, :, 1] * r['bary'][cov]).sum(1)
hsv = np.asarray(Image.fromarray(col).convert('HSV'), np.float64)
H, S, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
brass = cov & (H >= 30) & (H <= 55) & (S > 0.45) & (V > 0.5)
for c in np.unique(cls[brass]):
    s = brass & (cls == c)
    print('class', c, 'texels', int(s.sum()), 'y p5/p50/p95', np.percentile(y[s], [5, 50, 95]).round(3))
skin = cov & (cls == 1)
print('skin y p5/p50/p95', np.percentile(y[skin], [5, 50, 95]).round(3), 'skin hue p50', np.median(H[skin]).round(1),
      'sat', np.median(S[skin]).round(2), 'val p95', np.percentile(V[skin], 95).round(2))
out = col.copy()
out[brass & (cls != 9)] = (255, 0, 255)
Image.fromarray(out).save(HERE / 'review' / 'paint_c' / 'head_brass.png')
