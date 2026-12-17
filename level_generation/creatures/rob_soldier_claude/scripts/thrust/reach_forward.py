"""Tier A thrust: hold the spear further from the body. The left forearm, reaching the shaft ahead of the right fist,
crossed the belly 5 cm inside it (contact_probe.py: Forearm_H vertices behind Spine faces at the waist). Over a window
(eased in t0-t1, held, eased out t2-t3) the right wrist target is moved by OFFSET metres (model frame, glTF y up, +z
forward) and the right arm re-solved by two-bone IK in its own bend plane, the hand's world rotation kept; the spear
rides the hand, so the left hand solved onto the shaft afterwards (attack_grip.py) follows it out. Half-joint helpers
are re-keyed later (helper_keys.py). Run before attack_grip.py.
Usage: reach_forward.py <in glb> <clip> <out glb> <dx> <dy> <dz> <t0> <t1> <t2> <t3>"""
import sys

import numpy as np

sys.path.insert(0, __import__('os').path.dirname(__file__))
from glbtool import Glb, Model, repack  # noqa: E402
from glb_pose import matrix_quaternion  # noqa: E402

IN, CLIP, OUT = sys.argv[1:4]
OFF = np.array([float(x) for x in sys.argv[4:7]])
T0, T1, T2, T3 = (float(x) for x in sys.argv[7:11])
g = Glb(IN); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]
N = {n: i for i, n in enumerate(names)}
UA, FA, HD = (N[f'Bip01 R {k}'] for k in ('UpperArm', 'Forearm', 'Hand'))


def unit(v):
    return v / max(np.linalg.norm(v), 1e-12)


def rot_between(a, b):
    a, b = unit(a), unit(b); v = np.cross(a, b); c = float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K * (1 / (1 + c))


def smooth01(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def local_of(w, node, Mw):
    Lm = np.linalg.inv(w[m.parent[node]]) @ Mw
    return [Lm[:3, 3].copy(), matrix_quaternion(Lm[:3, :3]), np.ones(3)]


L = float(m.clip_times(CLIP)[-1])
T = np.linspace(0.0, L, int(round(L * 60)) + 1)
B = np.minimum(smooth01((T - T0) / max(T1 - T0, 1e-6)), smooth01((T3 - T) / max(T3 - T2, 1e-6)))
Q = {n: [] for n in (UA, FA, HD)}; TR = {n: [] for n in (UA, FA, HD)}; miss = 0.0
for k, t in enumerate(T):
    loc = m.sample(CLIP, float(t)); w = m.world(loc)
    out = dict(loc)
    if B[k] > 0:
        S, E, W = w[UA][:3, 3], w[FA][:3, 3], w[HD][:3, 3]
        a, b = np.linalg.norm(E - S), np.linalg.norm(W - E)
        Wt = W + B[k] * OFF
        dv = Wt - S; d = min(np.linalg.norm(dv), a + b - 1e-4); u = unit(dv)
        perp = unit((E - S) - ((E - S) @ u) * u)
        cA = np.clip((a * a + d * d - b * b) / (2 * a * d), -1, 1)
        E2 = S + a * (cA * u + np.sqrt(1 - cA * cA) * perp)
        W2 = S + d * u
        miss = max(miss, float(np.linalg.norm(W2 - Wt)))
        R1 = rot_between(E - S, E2 - S)
        Mu = w[UA].copy(); Mu[:3, :3] = R1 @ w[UA][:3, :3]
        out[UA] = local_of(w, UA, Mu)
        w1 = m.world(out)
        R2 = rot_between(w1[HD][:3, 3] - w1[FA][:3, 3], W2 - E2)
        Mf = w1[FA].copy(); Mf[:3, :3] = R2 @ w1[FA][:3, :3]
        out[FA] = local_of(w1, FA, Mf)
        w2 = m.world(out)
        Mh = w[HD].copy(); Mh[:3, 3] = w2[HD][:3, 3]               # the hand keeps its world rotation
        out[HD] = local_of(w2, HD, Mh)
    for n in Q:
        trs = out.get(n, m.rest[n])
        Q[n].append(np.asarray(trs[1], float)); TR[n].append(np.asarray(trs[0], float))
an = next(a for a in doc['animations'] if a['name'] == CLIP)
tacc = g.append_accessor(T.astype(np.float32), 'SCALAR')
for n in Q:
    q = np.array(Q[n]); q /= np.linalg.norm(q, axis=1, keepdims=True)
    for j in range(1, len(q)):
        if q[j] @ q[j - 1] < 0: q[j] = -q[j]
    an['channels'] = [c for c in an['channels'] if not (c['target']['node'] == n and c['target']['path'] == 'rotation')]
    an['samplers'].append(dict(input=tacc, output=g.append_accessor(q.astype(np.float32), 'VEC4'), interpolation='LINEAR'))
    an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=n, path='rotation')))
repack(g); g.write(OUT)
print(f'reach: offset {OFF.tolist()} m over {T0}-{T3} s, wrist target missed by at most {1000 * miss:.1f} mm (arm reach)')
print('WROTE', OUT)
