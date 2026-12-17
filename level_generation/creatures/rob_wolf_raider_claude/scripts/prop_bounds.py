"""Scimitar prop facts for gates.json, in the standalone prop's Z-up coordinates (glTF (x, y, z) -> (x, -z, y)):
bounding box, long axis, the hilt (below the guard top, 0.213 of the length from the pommel end) and the blade tip.
Usage: python3 prop_bounds.py <prop glb>"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

m = Model(Glb(sys.argv[1]))
V = np.vstack([p['positions'] for p in m.primitives])
V = np.c_[V[:, 0], -V[:, 2], V[:, 1]]
lo, hi = V.min(0), V.max(0)
ax = int(np.argmax(hi - lo))
L = hi[ax] - lo[ax]
# which end is the pommel: the end whose slab is wider across (guard and claws) within 25 % of the length
w = []
for end, sgn in ((lo[ax], 1), (hi[ax], -1)):
    s = V[(V[:, ax] - end) * sgn < 0.25 * L]
    w.append(np.ptp(s[:, [i for i in range(3) if i != ax]], 0).max())
pommel = lo[ax] if w[0] > w[1] else hi[ax]
sgn = 1 if pommel == lo[ax] else -1
gt = pommel + sgn * 0.213 * L
hilt = V[(V[:, ax] - pommel) * sgn < 0.213 * L * 0.8]
blade = V[(V[:, ax] - pommel) * sgn > 0.3 * L]
tip = V[np.argmax((V[:, ax] - pommel) * sgn)]
out = {'lo': lo.round(4).tolist(), 'hi': hi.round(4).tolist(), 'axis': ax, 'length': round(float(L), 4),
       'pommel': round(float(pommel), 4), 'guard_top': round(float(gt), 4),
       'hilt_lo': hilt.min(0).round(4).tolist(), 'hilt_hi': hilt.max(0).round(4).tolist(),
       'hilt_centre': hilt.mean(0).round(4).tolist(), 'tip': tip.round(4).tolist(),
       'blade_extent': np.ptp(blade, 0).round(4).tolist()}
print(json.dumps(out))
