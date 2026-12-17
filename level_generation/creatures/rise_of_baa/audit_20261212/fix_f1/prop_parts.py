"""Lane F1: connected pieces of a prop GLB's first mesh (vertices welded by position): count, bbox, extent along the
longest axis and thickness. Usage: prop_parts.py <prop glb>"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

g = Glb(sys.argv[1])
pr = g.json['meshes'][0]['primitives'][0]
P = g.accessor(pr['attributes']['POSITION']).astype(float)
I = g.accessor(pr['indices']).reshape(-1, 3).astype(int)
_, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True)
inv = inv.ravel()
e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]])
n = inv.max() + 1
A = coo_matrix((np.ones(len(e)), (inv[e[:, 0]], inv[e[:, 1]])), shape=(n, n))
k, lab = connected_components(A, directed=False)
vlab = lab[inv]
for c in range(k):
    v = P[vlab == c]
    ext = v.max(0) - v.min(0)
    print(f'piece {c}: {len(v)} verts, min {np.round(v.min(0), 3)} max {np.round(v.max(0), 3)} extent {np.round(ext, 3)}')
