"""usage: blend.py <base.png> <master.png> <out.png> [x0 y0 x1 y1]  red=base luminance, cyan=master luminance"""
import sys

import numpy as np
from PIL import Image

b = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(float)
m = np.asarray(Image.open(sys.argv[2]).convert('RGBA')).astype(float)


def lum(a):
    l = a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
    # local contrast: subtract blurred
    from PIL import ImageFilter
    im = Image.fromarray(np.clip(l, 0, 255).astype(np.uint8))
    bl = np.asarray(im.filter(ImageFilter.GaussianBlur(12))).astype(float)
    return np.clip((l - bl) * 3 + 128, 0, 255) * (a[..., 3] / 255.0)


lb = lum(b)
lm = lum(m)
out = np.stack([lb, lm, lm], axis=-1).astype(np.uint8)
im = Image.fromarray(out)
if len(sys.argv) > 4:
    x0, y0, x1, y1 = (int(v) for v in sys.argv[4:8])
    im = im.crop((x0, y0, x1, y1))
im.save(sys.argv[3])
