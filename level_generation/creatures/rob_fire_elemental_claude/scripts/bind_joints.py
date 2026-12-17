"""Bind-pose joint positions of a GLB's first skin (inverse of the inverse bind matrices; glTF frame, Y up, +Z
front), next to the node rest positions. Usage: bind_joints.py <glb> [joint ...]"""
import sys
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
from glb import Glb

g = Glb(sys.argv[1])
d = g.doc
skin = d['skins'][0]
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
nodes = d['nodes']


def local(n):
    if 'matrix' in n:
        return np.array(n['matrix']).reshape(4, 4).T
    t = np.array(n.get('translation', [0, 0, 0])); q = n.get('rotation', [0, 0, 0, 1]); s = n.get('scale', [1, 1, 1])
    x, y, z, w = q
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M = np.eye(4); M[:3, :3] = R * np.array(s); M[:3, 3] = t
    return M


parent = {}
for i, n in enumerate(nodes):
    for c in n.get('children', []):
        parent[c] = i


def world(i):
    M = local(nodes[i])
    while i in parent:
        i = parent[i]; M = local(nodes[i]) @ M
    return M


want = sys.argv[2:]
for k, j in enumerate(skin['joints']):
    name = nodes[j].get('name')
    if want and name not in want:
        continue
    b = np.linalg.inv(ibm[k])[:3, 3]
    r = world(j)[:3, 3]
    print(f'{name:18s} bind {np.round(b, 4)} node {np.round(r, 4)}')
