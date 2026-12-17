#!/usr/bin/env python3
"""rob_prophet: after cut_crown.py, list the triangles of every mesh that still reach above the LOD0 head's top
(1.503 m) or lie in the crown's flat band (|z| < 0.03, outside the skull's width), per mesh: count, highest point.
Usage: crown_leftovers.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
for mesh in g.doc['meshes']:
    pr = mesh['primitives'][0]
    pos = g.accessor(pr['attributes']['POSITION']).astype(float)
    tri = g.accessor(pr['indices']).reshape(-1, 3)
    c = pos[tri].mean(1)
    high = c[:, 1] > 1.503
    side = (c[:, 1] > 1.36) & (np.abs(c[:, 2]) < 0.03) & (np.abs(c[:, 0]) > 0.11)
    print(f'{mesh["name"]}: above head top {int(high.sum())} (max {pos[tri[high]][..., 1].max() if high.any() else 0:.3f}), '
          f'ray band beside the skull {int(side.sum())}')
