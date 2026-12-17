#!/usr/bin/env python3
"""Right-hand probe for the spear socket: at a clip time, world positions of Bip02 R Hand and its digit joints, the
hand's local axes in world space, the vertex hull of the hand (vertices whose dominant joint is the hand or a digit),
and the clip's root height. Usage: hand_probe.py <glb> [clip] [time]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

glb = Glb(Path(sys.argv[1]))
clip = sys.argv[2] if len(sys.argv) > 2 else 'Standing'
t = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
m = Model(glb)
names = [n.get('name') for n in glb.json['nodes']]
idx = {n: i for i, n in enumerate(names)}
w = m.world(m.sample(clip, t))
H = 'Bip02 R Hand'
hw = w[idx[H]]
print('hand pos', np.round(hw[:3, 3], 3).tolist(), 'axes x', np.round(hw[:3, 0] / np.linalg.norm(hw[:3, 0]), 2).tolist(),
      'y', np.round(hw[:3, 1] / np.linalg.norm(hw[:3, 1]), 2).tolist(), 'z',
      np.round(hw[:3, 2] / np.linalg.norm(hw[:3, 2]), 2).tolist(), 'scale', round(float(np.linalg.norm(hw[:3, 0])), 4))
for n in names:
    if n and n.startswith('Bip02 R Finger'):
        p = w[idx[n]][:3, 3]
        print(f'{n:18s} {np.round(p, 3).tolist()} from hand {np.round(np.linalg.inv(hw) @ np.append(p, 1), 3)[:3].tolist()}')
pr = m.primitives[0]
jn = [names[j] for j in m.joints]
dom = np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))])
sp = m.skinned_positions(w)[0][0]
hv = np.array([d.startswith('Bip02 R Hand') or d.startswith('Bip02 R Finger') for d in dom])
loc = (np.linalg.inv(hw) @ np.c_[sp[hv], np.ones(hv.sum())].T).T[:, :3]
print('hand vertices', int(hv.sum()), 'local min', np.round(loc.min(0), 3).tolist(), 'max', np.round(loc.max(0), 3).tolist())
