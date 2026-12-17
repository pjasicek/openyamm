"""Bounds and principal axis of every mesh's first primitive in a GLB (positions as stored). Usage: glb_bounds.py <glb>"""
import sys

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb  # noqa: E402

g = Glb(sys.argv[1])
for mi, m in enumerate(g.json['meshes']):
    p = g.accessor(m['primitives'][0]['attributes']['POSITION'])
    c = p - p.mean(0)
    ev, evec = np.linalg.eigh(c.T @ c)
    print(m.get('name'), len(p), 'min', p.min(0).round(4), 'max', p.max(0).round(4), 'axis', evec[:, -1].round(3))
