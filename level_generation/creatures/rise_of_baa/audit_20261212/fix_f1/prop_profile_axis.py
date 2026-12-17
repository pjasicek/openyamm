"""Lane F1: radius profile of a prop along its main axis near the socket origin (prop node space), to pick
fist_solve_rob.py's --radius and --grip. Usage: prop_profile_axis.py <prop glb> [near m]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

g = Glb(sys.argv[1])
near_m = float(sys.argv[2]) if len(sys.argv) > 2 else 0.12
node = g.json['nodes'][0]
P = g.accessor(g.json['meshes'][node['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
near = P[np.linalg.norm(P, axis=1) < near_m]
c = near.mean(0)
u = np.linalg.eigh(np.cov((near - c).T))[1][:, -1]
if u[1] < 0:
    u = -u
print('centre', np.round(c, 4), 'axis', np.round(u, 3), 'origin s', round(float(-c @ u), 4))
v = P - c
s = v @ u
r = np.linalg.norm(v - np.outer(s, u), axis=1)
for a in np.arange(-0.16, 0.16, 0.01):
    k = (s >= a) & (s < a + 0.01)
    if k.any():
        print(f'  s {a:+.2f}..{a + 0.01:+.2f}: n {k.sum():4d} r med {np.median(r[k]) * 100:5.2f} max {r[k].max() * 100:5.2f} cm')
