"""Arm edge stretch over a clip: per 48 fps frame the max edge length / rest over edges with both ends dominated by one
arm's joints (clavicle to fingers), and the worst edge's joints. Usage: stretch_probe.py <glb> <clip> <L|R> [glb ...]
(several glbs: one line each)."""
import sys

import numpy as np

sys.path.insert(0, __import__('os').path.dirname(__file__))
from glbtool import Glb, Model  # noqa: E402

CLIP, SIDE = sys.argv[2], sys.argv[3]
for path in [sys.argv[1]] + sys.argv[4:]:
    g = Glb(path); m = Model(g)
    names = [n.get('name') for n in g.json['nodes']]
    jn = [names[j] for j in m.joints]
    P = m.primitives
    USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
    tri_all, dom_all, off = [], [], 0
    for pr in [P[k] for k in USE]:
        tri_all.append(pr['triangles'] + off); off += len(pr['positions'])
        dom_all.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
    tris = np.concatenate(tri_all); dom = np.concatenate(dom_all)
    ARMK = ['Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky']
    armv = np.isin(dom, [j for j in jn if f' {SIDE} ' in j and any(k in j for k in ARMK)])
    E = np.unique(np.sort(np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), axis=1), axis=0)
    E = E[armv[E[:, 0]] & armv[E[:, 1]]]

    def X_at(loc):
        sp = m.skinned_positions(m.world(loc)); return np.concatenate([sp[k][0] for k in USE])
    X0 = X_at({}); L0 = np.linalg.norm(X0[E[:, 0]] - X0[E[:, 1]], axis=1)
    dur = float(m.clip_times(CLIP)[-1]); worst = (0, 0, None)
    for t in np.arange(0, dur + 1e-6, 1 / 48):
        X = X_at(m.sample(CLIP, float(t)))
        r = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L0
        k = int(r.argmax())
        if r[k] > worst[0]:
            worst = (float(r[k]), float(t), (dom[E[k, 0]], dom[E[k, 1]]))
    print(f'{path}: max {worst[0]:.2f} at {worst[1]:.3f} s, edge {worst[2]}')
