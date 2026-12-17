#!/usr/bin/env python3
"""Lane L6: LOD0 triangles whose face normal points against their vertex normals (flipped winding: the viewer shows
the inside of the head through them as dark wedges), and triangles whose vertex normals disagree strongly with the
face (hard creases), above a height. From the dump (work/lod0_before.npz).
Usage: l6_flipped.py <family> [ymin 1.45]"""
import sys
from pathlib import Path

import numpy as np

CREATURES = Path(__file__).resolve().parents[2]
family = sys.argv[1]
ymin = float(sys.argv[2]) if len(sys.argv) > 2 else 1.45
d = np.load(CREATURES / f'rob_{family}_claude' / 'work' / 'lod0_before.npz', allow_pickle=True)
tri, pos, nrm = d['tri'], d['pos'], d['nrm']
P = pos[tri]
fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
area = np.linalg.norm(fn, axis=1)
fn /= area[:, None] + 1e-12
vn = nrm[tri].mean(1)
vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
dot = (fn * vn).sum(1)
sel = P.mean(1)[:, 1] > ymin
print(f'triangles above {ymin}: {int(sel.sum())}; face vs vertex normal dot < 0: {int((sel & (dot < 0)).sum())}, '
      f'< 0.5: {int((sel & (dot < 0.5)).sum())}, zero-area: {int((sel & (area < 1e-10)).sum())}')
cosv = np.stack([(nrm[tri[:, k]] * fn).sum(1) for k in range(3)], 1)
print(f'  any corner normal against the face: {int((sel & (cosv.min(1) < 0)).sum())}')
