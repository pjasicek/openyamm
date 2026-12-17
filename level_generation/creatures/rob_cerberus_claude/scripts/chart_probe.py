"""UV charts of the hound layout (connected covered texels at 2K) with their 3D extent and mean paint colour, to find
the horn, claw, ear, eye and mouth charts. Usage: chart_probe.py <2K paint png> [min y]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
img = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float64)
hsv = np.asarray(Image.open(sys.argv[1]).convert('HSV'), np.float64)
r = np.load(HERE / 'work' / 'raster2048.npz')
lay = np.load(HERE / 'work' / 'layout.npz')
tri, bary = r['tri_id'], r['bary']
cov = tri >= 0
lab, n = ndimage.label(cov, np.ones((3, 3)))
np.save(HERE / 'work' / 'charts2048.npy', lab)
ys, xs = np.nonzero(cov)
P = (lay['xyz'][tri[ys, xs]] * bary[ys, xs][:, :, None]).sum(1)
L = lab[ys, xs]
ymin = float(sys.argv[2]) if len(sys.argv) > 2 else -1
for c in range(1, n + 1):
    m = L == c
    if m.sum() < 200:
        continue
    p = P[m]
    if p[:, 1].min() < ymin:
        continue
    col = img[ys[m], xs[m]].mean(0)
    hv = hsv[ys[m], xs[m]]
    print(f'chart {c:4d} texels {m.sum():7d} x [{p[:,0].min():.2f},{p[:,0].max():.2f}] y [{p[:,1].min():.2f},'
          f'{p[:,1].max():.2f}] z [{p[:,2].min():.2f},{p[:,2].max():.2f}] rgb {col.round(0)} '
          f'sat {np.median(hv[:,1])/255:.2f} val {np.median(hv[:,2])/255:.2f}')
print('charts', n)
