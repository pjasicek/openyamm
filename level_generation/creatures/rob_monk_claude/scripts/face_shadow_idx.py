"""T2R face graft: indices of Monk / Monk_Shadow and Monk_LOD1 / Monk_LOD1_Shadow in a GLB: dtype, shape, first
mismatch. Usage: face_shadow_idx.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
for ci, si in ((0, 4), (1, 5)):
    a = g.accessor(g.doc['meshes'][ci]['primitives'][0]['indices'])
    b = g.accessor(g.doc['meshes'][si]['primitives'][0]['indices'])
    print(g.doc['meshes'][ci]['name'], a.dtype, a.shape, '|', g.doc['meshes'][si]['name'], b.dtype, b.shape)
    if a.shape == b.shape:
        bad = np.nonzero(a.reshape(-1) != b.reshape(-1))[0]
        print('  mismatches', len(bad), 'first', bad[:5].tolist(), a.reshape(-1)[bad[:5]].tolist(),
              b.reshape(-1)[bad[:5]].tolist())
