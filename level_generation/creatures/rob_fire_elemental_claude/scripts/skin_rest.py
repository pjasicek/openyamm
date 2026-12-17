"""Skin a GLB's first skinned primitive at the nodes' rest (or a clip time) in numpy and report the bounds of the
vertices bound mostly to given joints. Usage: skin_rest.py <glb> <joint> [joint ...] [--clip NAME --t SECONDS]"""
import sys
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
from glb import Glb

args = sys.argv[1:]
clip = None; tsec = 0.0
if '--clip' in args:
    i = args.index('--clip'); clip = args[i + 1]; tsec = float(args[i + 3]); args = args[:i]
g = Glb(args[0]); want = args[1:]
d = g.doc; nodes = d['nodes']
parent = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}


def qm(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


trs = {i: [np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float),
           np.array(n.get('scale', [1, 1, 1]), float)] for i, n in enumerate(nodes)}
if clip:
    anim = next(a for a in d['animations'] if a['name'] == clip)
    for ch in anim['channels']:
        s = anim['samplers'][ch['sampler']]
        tt = g.accessor(s['input']); vv = g.accessor(s['output'])
        k = int(np.clip(np.searchsorted(tt, tsec), 0, len(tt) - 1))
        trs[ch['target']['node']][{'translation': 0, 'rotation': 1, 'scale': 2}[ch['target']['path']]] = vv[k]
W = {}


def world(i):
    if i in W:
        return W[i]
    t, r, s = trs[i]
    M = np.eye(4); M[:3, :3] = qm(r / np.linalg.norm(r)) * s; M[:3, 3] = t
    if i in parent:
        M = world(parent[i]) @ M
    W[i] = M
    return M


node = next(n for n in nodes if 'skin' in n and 'mesh' in n)
skin = d['skins'][node['skin']]
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
mats = np.stack([world(j) @ ibm[k] for k, j in enumerate(skin['joints'])])
jn = [nodes[j]['name'] for j in skin['joints']]
prim = d['meshes'][node['mesh']]['primitives'][0]
P = g.accessor(prim['attributes']['POSITION']); J = g.accessor(prim['attributes']['JOINTS_0']).astype(int)
Wt = g.accessor(prim['attributes']['WEIGHTS_0'])
Ph = np.c_[P, np.ones(len(P))]
out = np.zeros((len(P), 3))
for k in range(4):
    out += Wt[:, k:k + 1] * np.einsum('nij,nj->ni', mats[J[:, k]], Ph)[:, :3]
print('all bounds', out.min(0).round(3), out.max(0).round(3))
for w in want:
    sel = jn.index(w)
    m = (J[:, 0] == sel) & (Wt[:, 0] > 0.5)
    print(w, int(m.sum()), 'bind', P[m].min(0).round(3), P[m].max(0).round(3), 'skinned', out[m].min(0).round(3),
          out[m].max(0).round(3))
