#!/usr/bin/env python3
"""Which hand skin sinks into the scythe's handle (gltf venv; diagnostic for grip_audit_gate.py's sink): Standing 0 s,
hand and finger skin of the right side sampled on its triangles (7 barycentric points) and vertices, depth inside the
handle cylinder (axis = the socket's +Y through its origin, radius from the prop's wrap) within +-PALM of the origin
along the axis; per dominant bone the deepest sink in cm. Usage: sink_probe_ex.py <glb> <prop glb>"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor')); sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model  # noqa: E402
from glb_mesh import read_mesh  # noqa: E402

src, propf = sys.argv[1:3]
PALM = 0.065
BARY = np.array([[1 / 3, 1 / 3, 1 / 3], [2 / 3, 1 / 6, 1 / 6], [1 / 6, 2 / 3, 1 / 6], [1 / 6, 1 / 6, 2 / 3],
                 [0.5, 0.5, 0.0], [0.0, 0.5, 0.5], [0.5, 0.0, 0.5], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
m = Model(Glb(src)); doc = m.glb.json
names = [n.get('name') for n in doc['nodes']]; jn = [names[j] for j in m.joints]
P = m.primitives; USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
tris, dom, off = [], [], 0
for k in USE:
    pr = P[k]; tris.append(pr['triangles'] + off); off += len(pr['positions'])
    dom.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
tris = np.concatenate(tris); dom = np.concatenate(dom)
HANDK = ('Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
hv = np.array([' R ' in d and any(k in d for k in HANDK) for d in dom])
ht = tris[hv[tris].all(1)]
PP, _, _, _ = read_mesh(propf)
wrap = PP[np.abs(PP[:, 1]) < 0.055]; R = float(np.median(np.linalg.norm(wrap[:, [0, 2]], axis=1)))
W = m.world(m.sample('Standing', 0.0)); sp = m.skinned_positions(W); X = np.concatenate([sp[k][0] for k in USE])
M = W[names.index('Scythe')]; c = M[:3, 3]; u = M[:3, 1] / np.linalg.norm(M[:3, 1])
S = np.einsum('bk,tkd->tbd', BARY, X[ht]).reshape(-1, 3)
lab = np.repeat(dom[ht[:, 0]], len(BARY))
sx = (S - c) @ u; rx = np.linalg.norm((S - c) - np.outer(sx, u), axis=1)
on = np.abs(sx) <= PALM
print('R cm', round(R * 100, 2))
for b in sorted(set(lab[on])):
    k = on & (lab == b)
    s = (R - rx[k]).max() * 100
    if s > 0.3:
        print(f'{b:24s} sink {s:5.2f} cm  at axial {sx[k][np.argmax(R - rx[k])] * 100:+5.1f} cm')
