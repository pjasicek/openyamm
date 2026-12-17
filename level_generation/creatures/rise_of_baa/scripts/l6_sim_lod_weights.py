#!/usr/bin/env python3
"""Lane L6 (grip_fix test): imitate l6_lod.sh's far-LOD rebuild on the weights: every mesh whose name holds one of the
given LOD tags (e.g. LOD2,LOD3; their shadows too) takes each vertex's JOINTS_0/WEIGHTS_0 from the nearest vertex of
the LOD0 mesh (the first skinned mesh). Geometry is kept; only the weights change.
Usage: l6_sim_lod_weights.py <in glb> <out glb> <tags comma separated>"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402
from l6_sleeve_joint import put  # noqa: E402

src, dst, tags = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
g = Glb(src)
doc = g.json
lod0 = next(m for m in doc['meshes'] if 'JOINTS_0' in m['primitives'][0]['attributes'])
a0 = lod0['primitives'][0]['attributes']
P0 = g.accessor(a0['POSITION']).astype(float)
J0 = g.accessor(a0['JOINTS_0']).astype(np.int64)
W0 = g.accessor(a0['WEIGHTS_0']).astype(float)
tree = cKDTree(P0)
for mesh in doc['meshes']:
    if not any(t in mesh['name'] for t in tags):
        continue
    for pr in mesh['primitives']:
        at = pr['attributes']
        if 'JOINTS_0' not in at:
            continue
        _, nn = tree.query(g.accessor(at['POSITION']).astype(float))
        put(g, at['JOINTS_0'], J0[nn])
        put(g, at['WEIGHTS_0'], W0[nn])
        print(mesh['name'], 'weights copied from LOD0 for', len(nn), 'vertices')
g.write(dst)
print('WROTE', dst)
