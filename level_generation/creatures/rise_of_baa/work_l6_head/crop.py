"""Crop a box from images and stack them side by side at a given zoom. Usage: crop.py <out> <x0> <y0> <x1> <y1> <zoom>
<img> [<img> ...]"""
import sys

import numpy as np
from PIL import Image

out, x0, y0, x1, y1, z = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6])
tiles = []
for p in sys.argv[7:]:
    im = Image.open(p).convert('RGB').crop((x0, y0, x1, y1))
    tiles.append(np.asarray(im.resize((int((x1 - x0) * z), int((y1 - y0) * z)), Image.NEAREST)))
Image.fromarray(np.concatenate(tiles, 1)).save(out)
print('wrote', out)
