"""T2R face graft: Monk_LOD1_Shadow vertex i against Monk_LOD1 vertex i in the base: offset length, its component
along the colour normal, and whether the other attributes match (to make the face's shadow copy the same way)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
g = Glb(HERE / 'base' / 'mm6_mnk1.glb')
c, s = g.doc['meshes'][1]['primitives'][0], g.doc['meshes'][5]['primitives'][0]
cv = g.accessor(c['attributes']['POSITION']).astype(float)
sv = g.accessor(s['attributes']['POSITION']).astype(float)
cn = g.accessor(c['attributes']['NORMAL']).astype(float)
d = sv - cv
ln = np.linalg.norm(d, axis=1)
along = (d * cn).sum(1)
print(f'offset length p50 {np.median(ln) * 1000:.3f} max {ln.max() * 1000:.3f} mm; along normal p50 '
      f'{np.median(along) * 1000:.3f} min {along.min() * 1000:.3f} max {along.max() * 1000:.3f} mm; '
      f'zero offsets {int((ln < 1e-7).sum())} of {len(ln)}')
for k in ('NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0', 'JOINTS_1', 'WEIGHTS_1'):
    a, b = g.accessor(c['attributes'][k]), g.accessor(s['attributes'][k])
    print(k, 'equal' if np.array_equal(a, b) else f'differs (max {np.abs(a.astype(float) - b).max():.4f})')
print('indices equal', np.array_equal(g.accessor(c['indices']), g.accessor(s['indices'])))
