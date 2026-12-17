"""Adds protected points for build_lods_seam.py from a reduction_uv_audit.py JSON: for every escaping LOD1 face, the
LOD0 vertices (glTF positions of the runtime LOD0) within the face's bounding sphere plus 5 mm, so the next collapse
keeps the LOD0 triangulation there. Accumulates into <points json>.
Usage: lod1_escape_points.py <audit json> <lod0 glb> <points json>"""
import json, os, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

audit = json.load(open(sys.argv[1]))
m = Model(Glb(Path(sys.argv[2])))
P = np.unique(np.round(np.concatenate([p['positions'] for p in m.primitives]), 6), axis=0)
old = json.load(open(sys.argv[3])) if os.path.exists(sys.argv[3]) else []
have = {tuple(np.round(p, 6)) for p in old}
added = 0
levels = list(audit['nodes'].values())[0]
for prim in levels[1]:
    for f in prim['faces_list']:
        tri = np.array(f['tri']); c = tri.mean(0)
        r = np.linalg.norm(tri - c, axis=1).max() + 0.005
        for p in P[np.linalg.norm(P - c, axis=1) <= r]:
            k = tuple(np.round(p, 6))
            if k not in have:
                have.add(k); old.append([float(v) for v in p]); added += 1
json.dump(old, open(sys.argv[3], 'w'))
print('ESCAPE points added', added, 'total', len(old))
