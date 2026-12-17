"""The base's face opening holds two overlapping face sheets 1 mm apart (34 and 60 triangles, UV charts at
x 1432-1594 / y 1277-1506 and x 1307-1578 / y 1561-1827 of uv_rob1 at 2048). Meshy paints them a little differently,
and where they cross, the eye sockets show thin rings like spectacles. Copy the front sheet's paint (the second
chart) onto the other by the nearest 3D point, so the sheets match where they cross. Tier argument; reads and
writes textures/rob_<t>_fixed.png."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
t = sys.argv[1]
cfg = json.load(open(HERE / 'rob.json'))
r = np.load(HERE / 'work' / 'raster2048.npz')
tid, bary = r['tri_id'], r['bary']
xyz = np.load(HERE / cfg['layout'])['xyz']
cen = xyz.mean(1)
face = (np.abs(cen[:, 0]) < 0.08) & (cen[:, 1] > 1.33) & (cen[:, 1] < 1.47) & (cen[:, 2] > 0.12)
cov = tid >= 0
hit = np.zeros(tid.shape, bool)
hit[cov] = face[tid[cov]]
yy, xx = np.mgrid[0:2048, 0:2048]
dst = hit & (xx >= 1432) & (xx <= 1594) & (yy >= 1277) & (yy <= 1506)
src = hit & (xx >= 1307) & (xx <= 1578) & (yy >= 1561) & (yy <= 1827)
P = np.zeros(tid.shape + (3,))
P[cov] = (xyz[tid[cov]] * bary[cov][:, :, None]).sum(1)
p = HERE / 'textures' / f'rob_{t}_fixed.png'
img = np.asarray(Image.open(p).convert('RGB')).copy()
f = img.shape[0] // 2048
small = np.asarray(Image.fromarray(img).resize((2048, 2048), Image.LANCZOS)) if f > 1 else img
tree = cKDTree(P[src])
d, i = tree.query(P[dst])
cols = small[src][i]
if f == 1:
    img[dst] = cols
else:
    ys, xs = np.nonzero(dst)
    for dy in range(f):
        for dx in range(f):
            img[ys * f + dy, xs * f + dx] = cols
Image.fromarray(img).save(p)
print('FACE LAYERS', t, 'texels', int(dst.sum()), 'from', int(src.sum()), 'distance mm p50/p95', np.percentile(d * 1000, [50, 95]).round(2))
