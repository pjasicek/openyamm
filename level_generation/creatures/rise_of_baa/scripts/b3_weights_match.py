#!/usr/bin/env python3
"""Lane B3: geometry and skin weights of a relayout against its source, where clips_unchanged.py can only say "mesh
bytes differ" (new UV seams split vertices; a head split moves triangles into their own primitive). For the first
mesh (LOD0) of both files: every vertex position of the copy must exist in the source (rounded to 0.01 mm) with the
same joints and weights (weights to 1e-4, zero-weight joints ignored), and both must hold the same set of triangles
as position triples. Exit 0 only when all match.
Usage: b3_weights_match.py <source glb> <copy glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
files = sys.argv[1:3]


def load(path):
    sys.argv = [sys.argv[0], path, '0']
    import importlib
    import b3_prim_weights as W
    W = importlib.reload(W)
    verts, tris = {}, set()
    for p in W.doc['meshes'][0]['primitives']:
        at = p['attributes']
        pos = np.round(W.acc(at['POSITION']).astype(np.float64) * 1e5).astype(np.int64)
        j = W.acc(at['JOINTS_0'])
        w = W.acc(at['WEIGHTS_0']).astype(np.float64)
        for k in range(len(pos)):
            key = tuple(pos[k])
            infl = tuple(sorted((int(a), round(float(b), 4)) for a, b in zip(j[k], w[k]) if b > 1e-6))
            verts.setdefault(key, set()).add(infl)
        t = W.acc(p['indices']).reshape(-1, 3)
        for a, b, c in t:
            tris.add(frozenset((tuple(pos[a]), tuple(pos[b]), tuple(pos[c]))))
    return verts, tris


v0, t0 = load(files[0])
v1, t1 = load(files[1])
missing = [k for k in v1 if k not in v0]
diff = [k for k in v1 if k in v0 and not v1[k] <= v0[k]]
print(f'{Path(files[1]).name} vs {Path(files[0]).name}, LOD0: {len(v1)} positions, {len(missing)} not in the source, '
      f'{len(diff)} with other joints/weights; triangles {len(t1)} vs {len(t0)}, '
      f'{len(t1 ^ t0)} differ')
sys.exit(0 if not missing and not diff and t1 == t0 else 1)
