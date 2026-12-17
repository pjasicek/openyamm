#!/usr/bin/env python3
"""Where body parts sit in the imp's UV atlases: for named 3D boxes (Blender coords, imp faces -Y), the UV box
(image fractions, v down) of the largest face cluster in UV space. Usage: where.py"""
import numpy as np
from pathlib import Path
from scipy import ndimage
HERE = Path(__file__).resolve().parents[2]
D = np.load(HERE / 'work/uv_v4_uv.npz')
co, tri, UV, HU, head, zone = D['co'], D['tri'], D['UV'], D['HU'], D['head'], D['zone']
fc = co[tri].mean(1)
print('bbox', co.min(0).round(2), co.max(0).round(2))
for z in range(5):
    m = zone == z
    print('zone', z, 'centroid', fc[m].mean(0).round(2), 'min', fc[m].min(0).round(2), 'max', fc[m].max(0).round(2))
boxes = {
    'chest': ((-0.25, -1, 0.15), (0.25, 0.05, 0.55)),
    'belly': ((-0.2, -1, -0.15), (0.2, 0.05, 0.15)),
    'upperarm_L': ((0.25, -1, 0.0), (0.7, 1, 0.5)),
    'wing_R': ((-1.3, -1, 0.3), (-0.6, 1, 1.2)),
    'wing_L': ((0.6, -1, 0.3), (1.3, 1, 1.2)),
}
for name, (lo, hi) in boxes.items():
    m = np.all((fc > lo) & (fc < hi), 1) & ~head
    uv = UV[m].mean(1)
    if not len(uv):
        print(name, 'none'); continue
    g = np.zeros((64, 64), bool)
    ix = np.clip((uv[:, 0] * 64).astype(int), 0, 63); iy = np.clip(((1 - uv[:, 1]) * 64).astype(int), 0, 63)
    g[iy, ix] = True
    lab, n = ndimage.label(ndimage.binary_dilation(g, iterations=1))
    big = np.bincount(lab[iy, ix])[1:].argmax() + 1
    sel = lab[iy, ix] == big
    u0, u1 = uv[sel, 0].min(), uv[sel, 0].max(); v0, v1 = 1 - uv[sel, 1].max(), 1 - uv[sel, 1].min()
    print('%-11s faces %5d  cluster %4d  uv box %.3f %.3f %.3f %.3f  zones %s' % (
        name, m.sum(), sel.sum(), u0, v0, u1, v1, np.bincount(zone[m], minlength=5).tolist()))
