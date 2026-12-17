"""T2R prep (lane B3): does the Rubble mesh of mm8_m504 lie on the body's surface in bind pose? Per Rubble LOD0 triangle:
distance of its centre to the nearest EarthElemental LOD0 triangle centre, and the share of rubble area within 5 mm
(those can take the body layout's UVs by projection; the rest are the caps). Also lists mesh extras (LODs, shadows).
Usage: rubble_probe.py <glb>"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_prophet_claude' / 'scripts'))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
doc = g.doc
for i, m in enumerate(doc['meshes']):
    print(i, m['name'], m.get('extras', {}))


def tris(name):
    m = [x for x in doc['meshes'] if x['name'] == name][0]
    pr = m['primitives'][0]
    p = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
    f = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    return p[f]


body = tris('EarthElemental')
rub = tris('Rubble')
area = lambda t: np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2  # noqa: E731
tree = cKDTree(body.reshape(-1, 3))
d, _ = tree.query(rub.reshape(-1, 3))
d = d.reshape(-1, 3).max(1)
a = area(rub)
for tol in (0.001, 0.005, 0.02, 0.05):
    print(f'rubble triangles with every corner within {tol * 1000:.0f} mm of a body vertex: {(d < tol).mean():.1%} '
          f'of count, {a[d < tol].sum() / a.sum():.1%} of area')
print('body area', area(body).sum(), 'rubble area', a.sum())
