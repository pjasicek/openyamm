#!/usr/bin/env python3
"""Local contrast of a rendered creature (master with alpha, or a viewer shot on its grey background), so the
model's skin can be compared with the masters' and Maestro's. The creature is cut out (alpha, or red pixels on the
grey viewer background), scaled to a 600 px tall silhouette, then measured on log2 linear luminance:
  med   median linear luminance (sRGB of it in brackets)
  p10 / p90   in stops from the median (spread of shadows and highlights)
  band  std of a difference of Gaussians (sigma 1 and 4 px at 600 px): pebbles, veins, wrinkles
  form  std of a difference of Gaussians (sigma 4 and 16 px): muscle and form shading
Usage: contrast_stats.py <image> [--box x0,y0,x1,y1 fractions] [--label name]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
a = sys.argv[1:]
box = None; label = a[0].split('/')[-1]
if '--box' in a:
    i = a.index('--box'); box = [float(x) for x in a[i + 1].split(',')]; del a[i:i + 2]
if '--label' in a:
    i = a.index('--label'); label = a[i + 1]; del a[i:i + 2]
im = Image.open(a[0])
if box:
    w, h = im.size
    im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
rgba = np.asarray(im.convert('RGBA')).astype(float) / 255
rgb = rgba[..., :3]
if (rgba[..., 3] < 0.5).mean() > 0.05:
    m = rgba[..., 3] > 0.9
else:
    # viewer: grey-blue background, red creature
    # (dark shadows too: anything away from the background colour, sampled along the top rows)
    bg = np.median(rgb[30:60].reshape(-1, 3), 0)
    m = (rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2]) > 0.06) | (rgb.max(-1) < 0.55 * bg.max())
    m[:28] = False; m[-70:] = False          # the viewer's top bar and its label box
m = ndimage.binary_erosion(ndimage.binary_opening(m, iterations=2), iterations=3)
ys, xs = np.nonzero(m)
y0, y1 = ys.min(), ys.max()
s = 600.0 / (y1 - y0 + 1)
lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
lum = lin @ np.array([0.2126, 0.7152, 0.0722])
L = np.log2(np.maximum(lum, 1e-4))
if abs(s - 1) > 0.02:
    L = ndimage.zoom(L, s, order=1); m = ndimage.zoom(m.astype(float), s, order=1) > 0.99
    lum = ndimage.zoom(lum, s, order=1)
inner = ndimage.binary_erosion(m, iterations=10)
def dog(a_, s1, s2):
    # normalised (masked) blurs so the background does not bleed in
    w1 = ndimage.gaussian_filter(m.astype(float), s1); w2 = ndimage.gaussian_filter(m.astype(float), s2)
    b1 = ndimage.gaussian_filter(a_ * m, s1) / np.maximum(w1, 1e-6); b2 = ndimage.gaussian_filter(a_ * m, s2) / np.maximum(w2, 1e-6)
    return b1 - b2
fine = dog(L, 1.0, 4.0)[inner]; form = dog(L, 4.0, 16.0)[inner]
v = L[inner]; med = float(np.median(v))
ml = 2 ** med
srgb = 1.055 * ml ** (1 / 2.4) - 0.055 if ml > 0.0031308 else ml * 12.92
print('%-28s med %.4f (sRGB %3d)  p10 %+.2f  p90 %+.2f stops  band %.3f  form %.3f  px %d' % (
    label, ml, int(srgb * 255), np.percentile(v, 10) - med, np.percentile(v, 90) - med, fine.std(), form.std(), inner.sum()))
