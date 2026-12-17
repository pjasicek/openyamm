"""T2R face graft: the Monk shadow LOD meshes (extras.openyamm_shadow_lods) against their colour LODs in a GLB:
attributes, counts, and whether the shadow's triangles are the colour triangles (same positions, same order).
Usage: face_shadow_inspect.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
doc = g.doc
m0 = [m for m in doc['meshes'] if m['name'] == 'Monk'][0]
ex = m0.get('extras', {})
lods = [doc['meshes'].index(m0)] + ex.get('openyamm_lods', [])
print('extras', ex)
for lv, (ci, si) in enumerate(zip(lods, ex.get('openyamm_shadow_lods', []))):
    c, s = doc['meshes'][ci], doc['meshes'][si]
    cp, sp = c['primitives'][0], s['primitives'][0]
    cv = g.accessor(cp['attributes']['POSITION'])
    sv = g.accessor(sp['attributes']['POSITION'])
    ct = g.accessor(cp['indices']).reshape(-1, 3)
    st = g.accessor(sp['indices']).reshape(-1, 3)
    same = len(ct) == len(st) and np.allclose(cv[ct], sv[st], atol=1e-6)
    print(f'level {lv}: {c["name"]} v{len(cv)} t{len(ct)} {sorted(cp["attributes"])} | {s["name"]} v{len(sv)} '
          f't{len(st)} {sorted(sp["attributes"])} material {sp.get("material")} extras {s.get("extras")}; '
          f'same corners in order: {same}; shadow verts = colour verts: '
          f'{len(sv) == len(cv) and np.allclose(sv, cv[:len(sv)], atol=1e-6)}')
