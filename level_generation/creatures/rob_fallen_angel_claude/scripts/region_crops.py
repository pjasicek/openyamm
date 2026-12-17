"""Crop the UV boxes of the texels whose rest position lies in a 3D box, from several maps of the same layout, side by
side (enlarged 3x), with the texels outside the box dimmed. Usage:
region_crops.py <posmap npz> <x0,y0,z0,x1,y1,z1> <out png> <png> [<png> ...]"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

pos = np.load(sys.argv[1])['pos']
b = np.array([float(v) for v in sys.argv[2].split(',')])
lo, hi = np.minimum(b[:3], b[3:]), np.maximum(b[:3], b[3:])
inside = np.isfinite(pos[..., 0]) & np.all((pos >= lo) & (pos <= hi), axis=-1)
lab, n = ndimage.label(ndimage.binary_dilation(inside, iterations=3))
tiles = []
for k in range(1, n + 1):
    ys, xs = np.nonzero(lab == k)
    if len(ys) < 40:
        continue
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    row = []
    for p in sys.argv[4:]:
        im = np.asarray(Image.open(p).convert('RGB').resize(pos.shape[1::-1]), np.float32)
        c = im[y0:y1, x0:x1].copy()
        c[~inside[y0:y1, x0:x1]] *= 0.45
        row.append(Image.fromarray(c.astype(np.uint8)).resize(((x1 - x0) * 3, (y1 - y0) * 3), Image.NEAREST))
    tiles.append(row)
    print('BOX', k, 'uv px', x0, y0, x1, y1)
W = sum(max(t[i].width for t in tiles) for i in range(len(tiles[0]))) + 10 * len(tiles[0])
H = sum(t[0].height for t in tiles) + 10 * len(tiles)
out = Image.new('RGB', (W, H), (30, 30, 30))
y = 0
for t in tiles:
    x = 0
    for im in t:
        out.paste(im, (x, y))
        x += im.width + 10
    y += t[0].height + 10
out.save(sys.argv[3])
print('CROPS', sys.argv[3], out.size)
