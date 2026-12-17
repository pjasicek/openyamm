"""Debug: can the right thumb reach the index's middle phalanx round the handle? Hand rest frame (bind), the
solved finger deltas applied to the index. Prints thumb segment lengths, the root's distance to the handle axis and
to the index's outer line, in cm. Usage: python3 rider_dbg_thumb.py"""
import json
import sys
from pathlib import Path

import numpy as np

N = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402


def gl2bl(P):
    P = np.asarray(P, float)
    return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)


g = Glb(str(N / 'export' / 'check' / 'rider_v1_check.glb'))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
W0 = m.world({})
H = {nm: gl2bl(W0[i][:3, 3]) for i, nm in enumerate(names)}
SOL = json.load(open(N / 'work' / 'rider_solve_v1.json'))
DL = {k: np.array(v) for k, v in SOL['deltas'].items()}
D = np.load(N / 'work' / 'rider_pose_v1.npz', allow_pickle=True)
M = D['sword_rest']
u = M[:3, 1] / np.linalg.norm(M[:3, 1])
c = M[:3, 3]
th = ['B_R_Finger0'] + [names[k] for k in g.json['nodes'][ni['B_R_Finger0']].get('children', [])]
th.append([names[k] for k in g.json['nodes'][ni[th[1]]].get('children', [])][0])
seg = [np.linalg.norm(H[th[i + 1]] - H[th[i]]) for i in range(2)]
print('thumb chain', th, 'segments cm', [round(s * 100, 1) for s in seg], 'tip est', round(seg[1] * 80, 1))


def radial(p):
    v = p - c
    return np.linalg.norm(v - (v @ u) * u), v @ u


ix = ['B_R_Finger1', 'B_R_Finger11', 'B_R_Finger12']
P = [H[x] for x in ix]
R = np.eye(3)
Q = [P[0]]
for i in range(1, 3):
    R = R @ DL[ix[i - 1]] if False else R
# posed index in the hand frame: cumulative deltas relative to the hand
Rc = np.eye(3)
Pc = [P[0].copy()]
for i in range(3):
    Rc = Rc @ (np.linalg.inv(np.eye(3)) @ (DL[ix[i]]))
    if i < 2:
        Pc.append(Pc[-1] + Rc @ (P[i + 1] - P[i]))
tip = Pc[-1] + Rc @ ((P[2] - P[1]) * 0.8)
Pc.append(tip)
for nm, p in zip(ix + ['tip'], Pc):
    r, s = radial(p)
    print(f'index {nm:14s} radial {r * 100:5.1f} along {s * 100:6.1f}')
for nm in th:
    r, s = radial(H[nm])
    print(f'thumb {nm:16s} radial {r * 100:5.1f} along {s * 100:6.1f}')
mid = (Pc[1] + Pc[2]) / 2
print('thumb root to index middle phalanx centre', round(float(np.linalg.norm(mid - H[th[0]])) * 100, 1), 'cm; thumb reach',
      round((seg[0] + seg[1] * 1.8) * 100, 1), 'cm')
