"""Glaive masters: colour and half-width along the shaft axis of 01_profile_full.png (and 03_head_edge.png), to plan
the build. Usage: glaive_probe.py <prop_glaive dir>"""
import sys

import numpy as np
from PIL import Image

D = sys.argv[1]
im = np.asarray(Image.open(f'{D}/01_profile_full.png').convert('RGB')).astype(int)
fg = np.abs(im - 128).max(2) >= 10
xs = range(660, 3440, 20)
for x in xs:
    col = np.where(fg[:, x])[0]
    if not len(col):
        print(x, '-'); continue
    print(x, col.min(), col.max(), col.max() - col.min(), im[(col.min() + col.max()) // 2, x], im[476, x])
e = np.asarray(Image.open(f'{D}/03_head_edge.png').convert('RGB')).astype(int)
fe = np.abs(e - 128).max(2) >= 10
print('03', e.shape)
for x in range(0, 2048, 40):
    col = np.where(fe[:, x])[0]
    print('03', x, (col.min(), col.max(), col.max() - col.min(), e[(col.min() + col.max()) // 2, x]) if len(col) else '-')
p2 = np.asarray(Image.open(f'{D}/02_head_profile.png').convert('RGB')).astype(int)
f2 = np.abs(p2 - 128).max(2) >= 10
for x in range(0, 2048, 40):
    col = np.where(f2[:, x])[0]
    print('02', x, (col.min(), col.max(), col.max() - col.min()) if len(col) else '-')
