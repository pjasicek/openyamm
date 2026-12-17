"""Welded vertices, UV-seam vertices and triangles per primitive of a GLB (the LOD1 collapse floor). Args: <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
import build_actor_lods as bal
doc, binary = bal.read_glb(Path(sys.argv[1]))
for m in doc['meshes']:
    for prim in m['primitives']:
        a = prim['attributes']
        pos = np.frombuffer(bal.accessor_bytes(doc, binary, a['POSITION']), np.float32).reshape(-1, 3)
        uv = np.frombuffer(bal.accessor_bytes(doc, binary, a['TEXCOORD_0']), np.float32).reshape(-1, 2)
        key = np.round(pos, 6); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
        seen = {}
        for i, k in enumerate(inv): seen.setdefault(k, set()).add((round(float(uv[i, 0]), 6), round(float(uv[i, 1]), 6)))
        seam = sum(1 for s in seen.values() if len(s) > 1)
        nt = doc['accessors'][prim['indices']]['count'] // 3
        print(m.get('name'), doc['materials'][prim['material']]['name'], 'welded', len(u), 'seam', seam, 'tris', nt)
