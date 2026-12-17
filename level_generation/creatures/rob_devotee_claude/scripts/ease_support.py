"""Ease the approach and release while keeping the locked interval of the two-hand staff pose."""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
from glb_pose import Glb

g = Glb(sys.argv[1])
d = g.json
attack = next(a for a in d['animations'] if a['name'] == 'Attack')
changed = set()
for c in attack['channels']:
    target = c['target']
    name = d['nodes'][target['node']]['name']
    if target['path'] != 'rotation' or not name.startswith('B_L_'):
        continue
    sampler = attack['samplers'][c['sampler']]
    ts = g.accessor(sampler['input']).ravel()
    q = g.accessor(sampler['output'])
    if 'Finger' in name:
        for start, end in ((.28, .60), (1.80, 2.10)):
            idx = np.flatnonzero((ts >= start - 1e-5) & (ts <= end + 1e-5))
            r = Rotation.from_quat(q[idx])
            t = (ts[idx] - ts[idx[0]]) / (ts[idx[-1]] - ts[idx[0]])
            ease = t*t*(3-2*t)
            if start > 1:  # Open early to clear the staff on release.
                ease += 1.3*t*(1-t)**2
            q[idx] = Slerp([0, 1], r[[0, -1]])(ease).as_quat()
    elif any(part in name for part in ('Arm', 'Forearm', 'Hand')):
        for start, end in ((.33, .605), (1.80, 2.13)):
            idx = np.flatnonzero((ts >= start - 1e-5) & (ts <= end))
            r = Rotation.from_quat(q[idx])
            v = (r[0].inv()*r).as_rotvec()
            for _ in range(11 if 'UpperArm' in name else 4):
                v[1:-1] = .25*(v[:-2] + v[2:]) + .5*v[1:-1]
            q[idx] = (r[0]*Rotation.from_rotvec(v)).as_quat()
    else:
        continue
    for j in range(1, len(q)):
        if q[j-1] @ q[j] < 0:
            q[j] *= -1
    sampler['output'] = g.append_accessor(q, 'VEC4')
    changed.add(name)
assert {'B_L_Hand', 'B_L_UpperArm', 'B_L_Finger42'} <= changed
g.write(sys.argv[2])
