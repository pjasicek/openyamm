"""Alpha histogram of the haze (pixels more than 6 px from the body) inside a box, and outside it.

usage: python3 haze_box.py <png> x0 y0 x1 y1
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

path = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
a = np.asarray(Image.open(path).convert('RGBA'))
al = a[..., 3]
body = al >= 200
lab, cnt = ndimage.label(body)
sizes = ndimage.sum(body, lab, range(1, cnt + 1))
body = lab == (int(np.argmax(sizes)) + 1)
body = ndimage.binary_fill_holes(ndimage.binary_closing(body, iterations=3))
near = ndimage.binary_dilation(body, iterations=6)
box = np.zeros_like(near)
box[y0:y1, x0:x1] = True
for name, m in (('in box', box & ~near), ('outside box', ~box & ~near)):
    v = al[m]
    nz = v[v > 0]
    print(path.split('/creatures/')[-1], name, 'px', int(m.sum()), 'alpha>0', int(nz.size),
          'alpha>=4', int((v >= 4).sum()), 'alpha>=16', int((v >= 16).sum()), 'alpha>=64', int((v >= 64).sum()),
          'max', int(v.max()) if v.size else 0)
