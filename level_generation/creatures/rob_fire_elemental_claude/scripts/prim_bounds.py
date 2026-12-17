"""Bounds (and the radius around the vertical axis per height band) of every LOD0 primitive, skinned at a clip time.
Usage: prim_bounds.py <glb> <clip> <seconds>"""
import sys
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
from glb import Glb  # noqa: E402
from cage_clear_lib import pose_mats, skinned  # noqa: E402

g = Glb(sys.argv[1]); d = g.doc
mats, prims, names = pose_mats(g, sys.argv[2], float(sys.argv[3]))
for p, nm in zip(prims, names):
    X = skinned(g, p, mats)
    print(nm, len(X), 'min', X.min(0).round(3), 'max', X.max(0).round(3))
    r = np.hypot(X[:, 0], X[:, 2])
    for y0 in np.arange(0, 2.6, 0.25):
        m = (X[:, 1] >= y0) & (X[:, 1] < y0 + 0.25)
        if m.any():
            print(f'   y {y0:4.2f} n {int(m.sum()):5d} r p50 {np.median(r[m]):.3f} max {r[m].max():.3f}'
                  f' cx {X[m, 0].mean():+.3f} cz {X[m, 2].mean():+.3f}')
