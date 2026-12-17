#!/usr/bin/env python3
"""Protection spheres for build_actor_lods.py's EXTRA_PROTECT (after rob_witch_claude's lod1_escape_points.py): for
every escaping LOD1 face in a reduction_uv_audit.py JSON, a sphere around it (centroid, the farthest corner plus 5 mm)
in glTF space. Accumulates into <spheres json>.

    lod1_escape_spheres.py <audit json> <spheres json>
"""
import json
import os
import sys

import numpy as np

audit = json.load(open(sys.argv[1]))
old = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else []
added = 0
for prim in list(audit['nodes'].values())[0][1]:
    for f in prim['faces_list']:
        tri = np.array(f['tri'])
        c = tri.mean(0)
        r = float(np.linalg.norm(tri - c, axis=1).max()) + 0.005
        old.append([*c.round(5).tolist(), round(r, 5)])
        added += 1
json.dump(old, open(sys.argv[2], 'w'))
print('ESCAPE spheres added', added, 'total', len(old))
