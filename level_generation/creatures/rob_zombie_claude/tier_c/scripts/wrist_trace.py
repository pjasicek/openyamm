"""Right wrist over a clip: the hand's rotation relative to its parent, change from rest, split into swing (bend off
the forearm axis) and twist (about it). Usage: wrist_trace.py <glb> <clip> [fps]"""
import sys

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
m = Model(g)
clip = sys.argv[2]
fps = float(sys.argv[3]) if len(sys.argv) > 3 else 20
names = [n.get('name') for n in g.json['nodes']]
h = names.index('B_R_Hand')
p = m.parent[h]
Wr = m.world({})


def rot(M):
    R = M[:3, :3]
    return R / np.linalg.norm(R, axis=0)


rel0 = rot(Wr[p]).T @ rot(Wr[h])
axis_w = Wr[h][:3, 3] - Wr[p][:3, 3]
if np.linalg.norm(axis_w) < 1e-6:
    axis_w = Wr[h][:3, 3] - Wr[m.parent[p]][:3, 3]
axis = rot(Wr[p]).T @ (axis_w / np.linalg.norm(axis_w))    # forearm axis in the parent frame
for t in np.arange(0, m.clip_times(clip)[-1] + 1e-9, 1 / fps):
    W = m.world(m.sample(clip, float(t)))
    D = (rot(W[p]).T @ rot(W[h])) @ rel0.T                    # change of the hand in the parent frame
    tot = np.degrees(np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1)))
    swing = np.degrees(np.arccos(np.clip(np.dot(D @ axis, axis), -1, 1)))
    print(f't {t:4.2f} total {tot:5.1f} swing {swing:5.1f}')
