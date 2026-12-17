import sys

import numpy as np
from PIL import Image, ImageFilter

# cracks.py base master dst x0 y0 x1 y1 [mode]: dark-line (crack) maps, base red, master green, both yellow.
# mode 'glow' takes the master's bright orange veins instead of dark lines.
base, master, dst = sys.argv[1:4]
x0, y0, x1, y1 = (int(v) for v in sys.argv[4:8])
mode = sys.argv[8] if len(sys.argv) > 8 else 'dark'


def lum(p):
    im = Image.open(p).convert('RGBA').crop((x0, y0, x1, y1))
    a = np.array(im).astype(float)
    return a, Image.fromarray((a[..., :3] @ np.array([0.299, 0.587, 0.114])).astype(np.uint8))


def dark_lines(p):
    a, l = lum(p)
    s = np.array(l.filter(ImageFilter.GaussianBlur(2))).astype(float)
    bg = np.array(l.filter(ImageFilter.GaussianBlur(14))).astype(float)
    return ((s < bg - 14) & (a[..., 3] > 128))


def glow(p):
    a, _ = lum(p)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 170) & (r - b > 110) & (a[..., 3] > 128)


mb = dark_lines(base)
mm = glow(master) if mode == 'glow' else dark_lines(master)
out = np.zeros(mb.shape + (3,), np.uint8)
out[mb, 0] = 255
out[mm, 1] = 255
Image.fromarray(out).save(dst)
near = np.array(Image.fromarray((mb * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 0
print('master px', int(mm.sum()), 'within 4px of a base crack', round(float((mm & near).sum() / max(1, mm.sum())), 3),
      'base crack px', int(mb.sum()))
