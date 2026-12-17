"""List the largest regions inside the base silhouette that the tier leaves unpainted (and the reverse).

usage: python3 base_only.py <base_png> <tier_png>
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

b = np.asarray(Image.open(sys.argv[1]).convert('RGBA'))[..., 3] > 127
t = np.asarray(Image.open(sys.argv[2]).convert('RGBA'))[..., 3] > 127
for name, m in (('base_only', b & ~t), ('tier_only', t & ~b)):
    lab, n = ndimage.label(m)
    if n == 0:
        print(name, 'none')
        continue
    s = ndimage.sum(m, lab, range(1, n + 1))
    objs = ndimage.find_objects(lab)
    for i in np.argsort(s)[::-1][:4]:
        sl = objs[i]
        w = sl[1].stop - sl[1].start
        h = sl[0].stop - sl[0].start
        print(name, int(s[i]), 'px  x', sl[1].start, '-', sl[1].stop, ' y', sl[0].start, '-', sl[0].stop,
              ' mean width', round(float(s[i]) / max(1, h), 1))
