#!/usr/bin/env python3
"""Distance of a follower node (Arrow) from a socket (Bow) and the follower's world scale over a clip's keys.
Usage: arrow_dist.py <glb> <socket> <follower> <clip>"""
import sys

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

m = Model(Glb(sys.argv[1]))
names = [n.get('name') for n in m.glb.json['nodes']]
s, f = names.index(sys.argv[2]), names.index(sys.argv[3])
for t in np.linspace(0, m.clip_times(sys.argv[4])[-1], 24):
    W = m.world(m.sample(sys.argv[4], float(t)))
    sc = np.cbrt(abs(np.linalg.det(W[f][:3, :3])))
    loc = np.linalg.solve(W[s][:3, :3], W[f][:3, 3] - W[s][:3, 3])
    print(f't {t:5.3f} dist {np.linalg.norm(W[f][:3, 3] - W[s][:3, 3]):6.3f} scale {sc:4.2f} in-bow {np.round(loc, 3)}')
