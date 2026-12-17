#!/usr/bin/env python3
"""Crossbowman (lane L6b): winding check of the attachment GLBs: signed volume of each (closed) mesh (> 0: the
triangles wind counter-clockwise seen from outside, as glTF wants) and the share of triangles whose face normal
agrees with the stored vertex normals. Usage: xb_winding.py <glb> [...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

for p in sys.argv[1:]:
    g = Glb(p)
    for mesh in g.json['meshes']:
        for pr in mesh['primitives']:
            P = np.asarray(g.accessor(pr['attributes']['POSITION']), float)
            T = np.asarray(g.accessor(pr['indices'])).astype(np.int64).reshape(-1, 3)
            a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
            vol = float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6)
            fn = np.cross(b - a, c - a)
            agree = None
            if 'NORMAL' in pr['attributes']:
                N = np.asarray(g.accessor(pr['attributes']['NORMAL']), float)
                agree = float(np.mean(np.einsum('ij,ij->i', fn, N[T].mean(1)) > 0))
            print(f'WINDING {Path(p).name} {mesh.get("name")}: signed volume {vol * 1e6:.1f} cm3, normals agree '
                  f'{agree if agree is None else round(agree, 3)}')
