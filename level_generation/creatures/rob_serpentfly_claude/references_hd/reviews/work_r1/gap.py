import sys
import numpy as np
from PIL import Image

p = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
im = np.array(Image.open(p).convert('RGBA')).astype(int)
reg = im[y0:y1, x0:x1]
a = reg[..., 3]
rgb = reg[..., :3]
sat = rgb.max(axis=2) - rgb.min(axis=2)
greyish = (a > 200) & (sat < 12) & (rgb.mean(axis=2) > 90) & (rgb.mean(axis=2) < 170)
print('opaque px', int((a > 200).sum()), 'neutral grey opaque px', int(greyish.sum()))
ys, xs = np.nonzero(greyish)
if len(xs):
    print('grey bbox', xs.min() + x0, ys.min() + y0, xs.max() + x0, ys.max() + y0)
    print('sample', rgb[ys[len(ys) // 2], xs[len(xs) // 2]], a[ys[len(ys) // 2], xs[len(xs) // 2]])
