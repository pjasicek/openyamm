"""Where does one arm's forearm/hand go into the body? At one clip time: the deepest forearm and hand vertices (the arm
and hand gate's inside test), each with its own dominant joint, the dominant joint of the body face it is behind, and
both positions (bind-pose-free world metres, glTF y up). Usage: contact_probe.py <glb> <clip> <time s> <L|R>"""
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, __import__('os').path.dirname(__file__))
from glbtool import Glb, Model  # noqa: E402

IN, CLIP, TIME, SIDE = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
g = Glb(IN); m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
P = m.primitives
USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
tri_all, dom_all, off = [], [], 0
for pr in [P[k] for k in USE]:
    tri_all.append(pr['triangles'] + off); off += len(pr['positions'])
    dom_all.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
tris = np.concatenate(tri_all); dom = np.concatenate(dom_all)
tok = f' {SIDE} '
ARMK = ['Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Twist']
armv = np.isin(dom, [j for j in jn if tok in j and any(k in j for k in ARMK)])
testv = np.where(np.isin(dom, [j for j in jn if tok in j and any(k in j for k in ARMK[2:])]))[0]
body_f = np.where(~armv[tris].any(1))[0]
w = m.world(m.sample(CLIP, TIME))
sp = m.skinned_positions(w)
X = np.concatenate([sp[k][0] for k in USE])
BARY = np.array([[1 / 3, 1 / 3, 1 / 3], [0.6, 0.2, 0.2], [0.2, 0.6, 0.2], [0.2, 0.2, 0.6]])
T = X[tris[body_f]]
n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
S = np.einsum('kb,fbc->fkc', BARY, T).reshape(-1, 3); Nn = np.repeat(n, len(BARY), 0)
pts = X[testv]
d, i = cKDTree(S).query(pts, distance_upper_bound=0.06)
ok = np.isfinite(d)
behind = np.zeros(len(pts), bool)
behind[ok] = np.einsum('ij,ij->i', pts[ok] - S[i[ok]], Nn[i[ok]]) < -0.7 * d[ok]
order = np.argsort(-np.where(behind, d, 0))[:12]
for k in order:
    if not behind[k]:
        break
    f = body_f[i[k] // len(BARY)]
    fj = [dom[v] for v in tris[f]]
    print(f'{100 * d[k]:5.2f} cm  arm vertex {testv[k]} ({dom[testv[k]]}) at {np.round(pts[k], 3)}  behind face of {fj}')
