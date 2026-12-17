"""Robe outline from the masters, in figure-height units: for 01_front and 03_left/04_right, per row from the cord
down, the left and right edge of the opaque run through the figure's centre column; head top and sole bottom from the
centre band. Usage: measure_robe.py <masters dir> <out json>"""
import sys
import json
import numpy as np
from PIL import Image

src, out = sys.argv[1:3]
res = {}
for name in ('01_front.png', '02_back.png', '03_left.png', '04_right.png'):
    im = np.asarray(Image.open(f'{src}/{name}').convert('RGBA')).astype(np.float32)
    a = im[..., 3] > 128
    rgb = im[..., :3]
    cols = np.where(a.any(0))[0]
    rows = np.where(a.any(1))[0]
    # centre column: median x of the opaque pixels in the lowest 15 % rows (feet / robe)
    bottom = rows.max()
    low = a[int(bottom - 0.25 * (bottom - rows.min())):bottom + 1]
    cx = int(np.median(np.where(low)[1]))
    band = a[:, cx - 40:cx + 41]
    top = int(np.where(band.any(1))[0].min())
    H = bottom - top
    edges = []
    for y in range(top, bottom + 1):
        row = a[y]
        if not row[cx]:
            edges.append(None)
            continue
        l = cx
        while l > 0 and row[l - 1]:
            l -= 1
        r = cx
        while r < row.size - 1 and row[r + 1]:
            r += 1
        lum = rgb[y, l:r + 1].mean()
        edges.append([round((y - top) / H, 4), round((l - cx) / H, 4), round((r - cx) / H, 4), round(float(lum), 1)])
    res[name] = {'top': top, 'bottom': int(bottom), 'cx': cx, 'H_px': int(H), 'rows': edges}
    # print a coarse table from 50 % height down
    print(name, 'top', top, 'bottom', bottom, 'cx', cx, 'H', H)
    for e in edges[::20]:
        if e and e[0] > 0.45:
            print('  ', e)
json.dump(res, open(out, 'w'))
