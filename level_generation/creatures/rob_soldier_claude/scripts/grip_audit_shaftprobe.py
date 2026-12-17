#!/usr/bin/env python3
"""Shaft centre and radius per 5 cm slab along prop z (prop/Xbase space). Usage: grip_audit_shaftprobe.py <prop glb>"""
import sys

import numpy as np

from grip_audit_lib import Glb

h = Glb(sys.argv[1])
P = np.concatenate([h.accessor(p['attributes']['POSITION']) for p in h.json['meshes'][0]['primitives']]).astype(float)
for z in np.arange(P[:, 2].min(), P[:, 2].max(), 0.05):
    k = (P[:, 2] >= z) & (P[:, 2] < z + 0.05)
    if not k.any():
        continue
    S = P[k]
    c = np.median(S[:, :2], 0)
    r = np.linalg.norm(S[:, :2] - c, axis=1)
    print(f'z {z:6.3f}: n {k.sum():4d} centre {c[0] * 1000:6.1f} {c[1] * 1000:6.1f} mm, r med {np.median(r) * 1000:5.1f}'
          f' max {r.max() * 1000:6.1f} distinct z {len(np.unique(np.round(S[:, 2], 4)))}')
