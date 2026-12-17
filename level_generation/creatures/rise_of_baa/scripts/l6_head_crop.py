#!/usr/bin/env python3
"""Lane L6: crop the face's UV area out of texture images, side by side, to judge skin paint (raw Meshy colour vs
graded). The face area = texels of LOD0 triangles whose bind-pose centre lies above a height and in front of the
head's centre (z > given), from the project's layout work/uv_rob1.npz.
Usage: l6_head_crop.py <family> <y min> <z min> <out.png> <image> [<image> ...]   (images in UV space, any size)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
family, ymin, zmin, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
HERE = CREATURES / f'rob_{family}_claude'
lay = np.load(HERE / 'work' / 'uv_rob1.npz')
uv, xyz = lay['uv'], lay['xyz']
c = xyz.mean(1)
sel = (c[:, 1] > ymin) & (c[:, 2] > zmin)
# the face charts: the selected triangles' UV centres binned at 1/32; keep the largest 8-connected group of bins
from scipy import ndimage
cen = uv[sel].mean(1)
grid = np.zeros((32, 32), int)
cell = np.clip((cen * 32).astype(int), 0, 31)
np.add.at(grid, (cell[:, 1], cell[:, 0]), 1)
lab, n = ndimage.label(grid > 0, structure=np.ones((3, 3)))
best = max(range(1, n + 1), key=lambda k: grid[lab == k].sum())
keep = lab[cell[:, 1], cell[:, 0]] == best
pts = uv[sel][keep].reshape(-1, 2)
lo, hi = pts.min(0), pts.max(0)
tiles = []
for path in sys.argv[5:]:
    im = Image.open(path).convert('RGB')
    w, h = im.size
    box = (int(lo[0] * w), int(lo[1] * h), int(np.ceil(hi[0] * w)), int(np.ceil(hi[1] * h)))
    t = im.crop(box)
    k = 700 / max(t.size)
    tiles.append(t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS))
sheet = Image.new('RGB', (sum(t.width for t in tiles) + 10 * len(tiles), max(t.height for t in tiles)), 'black')
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width + 10
sheet.save(out)
print('UV box', lo.round(3), hi.round(3), 'triangles', int(sel.sum()))
