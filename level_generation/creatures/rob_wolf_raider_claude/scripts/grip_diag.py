"""Where the right fist sinks into the handle: per finger joint (dominant weight), the deepest skin inside the
handle cylinder within the palm width, in the posed check GLB (Standing 0 s). Also the handle radius as the gate
measures it near the hand. Usage: python3 grip_diag.py [body glb] [prop glb]"""
import sys
from pathlib import Path

import numpy as np

N = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

body = sys.argv[1] if len(sys.argv) > 1 else str(N / 'export' / 'check' / 'rider_v1_check.glb')
prop = sys.argv[2] if len(sys.argv) > 2 else str(N / 'export' / 'check' / 'rider_v1_scimitar.glb')
g = Glb(body)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
W = m.world(m.sample('Standing', 0.0))
pal = W[m.joints] @ m.inverse_binds
pm = Model(Glb(prop))
PV = pm.primitives[0]['positions']
S = W[ni['Sword']]
Q = (np.c_[PV, np.ones(len(PV))] @ S.T)[:, :3]
u = S[:3, 1] / np.linalg.norm(S[:3, 1])
c0 = S[:3, 3]
kn = np.mean([W[ni[f'B_R_Finger{i}']][:3, 3] for i in range(1, 5)], 0)
span = np.linalg.norm(W[ni['B_R_Finger1']][:3, 3] - W[ni['B_R_Finger4']][:3, 3])
sc = (kn - c0) @ u
sq = (Q - c0) @ u
v = Q - c0
rq = np.linalg.norm(v - np.outer(v @ u, u), axis=1)
slab = np.abs(sq - sc) <= span / 2 + 0.02
print(f'handle radius near the hand: median {np.median(rq[slab]) * 100:.2f} cm, p75 {np.percentile(rq[slab], 75) * 100:.2f}'
      f', max {rq[slab].max() * 100:.2f}; knuckle centroid at s {sc:.3f}, span {span * 100:.1f} cm')
R = float(np.median(rq[slab]))
jn = [names[j] for j in m.joints]
for p in m.primitives:
    X = np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', p['weights'], pal[p['joints']]),
                  np.c_[p['positions'], np.ones(len(p['positions']))])[:, :3]
    dom = p['joints'][np.arange(len(X)), np.argmax(p['weights'], 1)]
    s = (X - c0) @ u
    r = np.linalg.norm((X - c0) - np.outer(s, u), axis=1)
    on = np.abs(s - sc) <= span / 2
    for k in sorted(set(dom.tolist())):
        nm = jn[k]
        if not (nm.startswith('B_R_Finger') or nm == 'B_R_Hand'):
            continue
        sel = (dom == k) & on
        if not sel.any():
            continue
        depth = R - r[sel]
        print(f'{nm:18s} verts {int(sel.sum()):4d}  min r {r[sel].min() * 100:5.2f} cm  sink {max(0, depth.max()) * 100:5.2f}'
              f'  inside {int((depth > 0).sum())}')
