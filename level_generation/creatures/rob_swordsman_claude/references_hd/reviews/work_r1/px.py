"""Print RGBA stats in a box: python3 px.py <png> x0 y0 x1 y1"""
import sys

import numpy as np
from PIL import Image

a = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(int)
x0, y0, x1, y1 = [int(v) for v in sys.argv[2:6]]
b = a[y0:y1, x0:x1]
al = b[..., 3]
print('alpha max', al.max(), 'alpha>0 px', int((al > 0).sum()), 'alpha 1-4 px', int(((al > 0) & (al <= 4)).sum()))
nz = al > 0
if nz.any():
    print('rgb mean where alpha>0', b[nz][:, :3].mean(0))
