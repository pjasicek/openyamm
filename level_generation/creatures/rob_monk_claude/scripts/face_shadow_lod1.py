"""T2R face graft: how Monk_LOD1_Shadow's triangles correspond to Monk_LOD1's in the base (l6_head_split.py reorders
shadow faces by the colour faces' head flags, index for index): centroid distance of triangle i in both, and the
distance from each shadow triangle to its nearest colour triangle."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
g = Glb(HERE / 'base' / 'mm6_mnk1.glb')
for ci, si in ((1, 5), (2, 6)):
    c, s = g.doc['meshes'][ci]['primitives'][0], g.doc['meshes'][si]['primitives'][0]
    cc = g.accessor(c['attributes']['POSITION'])[g.accessor(c['indices']).reshape(-1, 3)].mean(1)
    sc = g.accessor(s['attributes']['POSITION'])[g.accessor(s['indices']).reshape(-1, 3)].mean(1)
    di = np.linalg.norm(cc - sc, axis=1)
    nn = np.array([np.linalg.norm(cc - p, axis=1).min() for p in sc])
    print(f'{g.doc["meshes"][ci]["name"]} / {g.doc["meshes"][si]["name"]}: index-for-index centroid distance max '
          f'{di.max() * 1000:.3f} mm (> 0.01 mm: {int((di > 1e-5).sum())}); nearest colour centroid max '
          f'{nn.max() * 1000:.3f} mm')
