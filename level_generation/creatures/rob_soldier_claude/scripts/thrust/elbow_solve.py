"""Tier A thrust, elbow solve per arm (orchestrator 2026-12-10: the left forearm crossed the belly and sank up to 5.6 cm
into the skirt top; the wrists bent 77/95 deg while the spear was drawn back).

Per key of the clip (60 fps, run after retime_return.py), for one arm:
1. swing: the arm chain is turned about the shoulder-to-wrist axis by phi (the elbow moves on its circle, the wrist
   stays, the hand keeps its exact world pose, so it stays on the shaft); UpperArm and its helper UpperArm_H take it;
2. hinge: the upper arm is turned about its own axis by alpha so the elbow's hinge axis (Bip01 local +y, gates.json
   elbow_hinge_axis) is square to the forearm (the gate's elbow_plane_deg), the forearm and its helper keep their world
   pose; the helpers UpperArm_H and Forearm_H are then keyed to half their joint's local rotation (helper_keys.py).
phi is searched over SWING; the score uses the gates' own measures: the arm and hand gate's inside test (forearm and
hand vertices against every face not on that arm, nearest surface sample within 6 cm, behind it in a 45 deg cone),
wrist flexion (the swing of the hand against the forearm, about the finger axis, from rest), upper arm roll (twist
about the upper arm from rest, against its parent) and the arm's edge stretch (max edge length / rest), each above a
soft limit, plus a small cost per degree of phi. phi and alpha are then low-passed over the keys (memory "Smooth clip
corrections": solved on keys, then smoothed) and the pose rebuilt from the smoothed values.
Usage: elbow_solve.py <in glb> <clip> <out glb> <L|R> [report json]"""
import json
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

sys.path.insert(0, __import__('os').path.dirname(__file__))
from glbtool import Glb, Model, repack  # noqa: E402
from glb_pose import matrix_quaternion  # noqa: E402

IN, CLIP, OUT, SIDE = sys.argv[1:5]
REPORT = sys.argv[5] if len(sys.argv) > 5 else None
SWING = np.arange(-90.0, 90.1, 7.5)
SIGMA = 3.0                                   # keys (60 fps) of low-pass on phi and alpha
W_PHI = 0.004                                 # cm of depth per deg of swing
SOFT = {'flex': (55.0, 0.06), 'roll': (50.0, 0.08), 'stretch': (3.0, 2.0)}   # limit, cm per unit above it
import os
SOFT.update(json.loads(os.environ.get('ELBOW_SOFT', '{}')))       # e.g. '{"roll": [66, 1.0]}'
USE_HINGE = os.environ.get('ELBOW_HINGE', '1') == '1'
if 'ELBOW_SWING' in os.environ:                                  # e.g. '0': hinge fix only
    SWING = np.array(json.loads('[' + os.environ['ELBOW_SWING'] + ']'), float)
HINGE = np.array([0.0, 1.0, 0.0])

g = Glb(IN); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]
N = {n: i for i, n in enumerate(names)}
UA, UAH, FA, FAH, HD = (N[f'Bip01 {SIDE} {k}'] for k in ('UpperArm', 'UpperArm_H', 'Forearm', 'Forearm_H', 'Hand'))
FING = [N[f'Bip01 {SIDE} {k}1'] for k in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky') if f'Bip01 {SIDE} {k}1' in N]   # as gates.json hands.fingers
jn = [names[j] for j in m.joints]
tok = f' {SIDE} '

P = m.primitives
USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
tri_all, dom_all, off = [], [], 0
for pr in [P[k] for k in USE]:
    tri_all.append(pr['triangles'] + off); off += len(pr['positions'])
    dom_all.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
tris = np.concatenate(tri_all); dom = np.concatenate(dom_all)
ARMK = ['Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Twist']
HANDK = ['Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky']
armv = np.isin(dom, [j for j in jn if tok in j and any(k in j for k in ARMK)])
testv = np.where(np.isin(dom, [j for j in jn if tok in j and any(k in j for k in HANDK + ['Forearm'])]))[0]
body_f = np.where(~armv[tris].any(1))[0]
E = np.unique(np.sort(np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), axis=1), axis=0)
E = E[armv[E[:, 0]] & armv[E[:, 1]]]
BARY = np.array([[1 / 3, 1 / 3, 1 / 3], [0.6, 0.2, 0.2], [0.2, 0.6, 0.2], [0.2, 0.2, 0.6]])


def posed(loc):
    w = m.world(loc)
    sp = m.skinned_positions(w)
    return w, np.concatenate([sp[k][0] for k in USE])


w_rest, X_rest = posed({})
L_REST = np.linalg.norm(X_rest[E[:, 0]] - X_rest[E[:, 1]], axis=1)


def depth(X):
    T = X[tris[body_f]]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    S = np.einsum('kb,fbc->fkc', BARY, T).reshape(-1, 3); Nn = np.repeat(n, len(BARY), 0)
    pts = X[testv]
    d, i = cKDTree(S).query(pts, distance_upper_bound=0.06)
    ok = np.isfinite(d)
    v = pts[ok] - S[i[ok]]
    behind = np.einsum('ij,ij->i', v, Nn[i[ok]]) < -0.7 * d[ok]
    return float(d[ok][behind].max()) if behind.any() else 0.0


def unit(v):
    return v / max(np.linalg.norm(v), 1e-12)


def axang(axis, deg):
    a = unit(axis); t = np.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def twist_deg(R, axis):
    q = matrix_quaternion(R)
    return float(np.degrees(2 * np.arctan2(q[:3] @ unit(axis), q[3])))


def swing_deg(R, axis):
    tw = twist_deg(R, axis)
    S = R @ axang(axis, -tw)
    return float(np.degrees(np.arccos(np.clip((np.trace(S) - 1) / 2, -1, 1))))


# rest references (as run_gates.py: wrist swing about the finger axis, upper arm twist about the rest bone direction)
rest_rel_h = w_rest[FA][:3, :3].T @ w_rest[HD][:3, :3]
fing_axis_h = w_rest[HD][:3, :3].T @ unit(np.mean([w_rest[f][:3, 3] for f in FING], 0) - w_rest[HD][:3, 3])
ua_rest_local = w_rest[m.parent[UA]][:3, :3].T @ w_rest[UA][:3, :3]
ua_axis = w_rest[UA][:3, :3].T @ unit(w_rest[FA][:3, 3] - w_rest[UA][:3, 3])


def measures(w, X):
    rel_h = rest_rel_h.T @ (w[FA][:3, :3].T @ w[HD][:3, :3])
    flex = swing_deg(rel_h, fing_axis_h)
    ua_local = w[m.parent[UA]][:3, :3].T @ w[UA][:3, :3]
    roll = abs(twist_deg(ua_rest_local.T @ ua_local, ua_axis))
    stretch = float((np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L_REST).max())
    return dict(depth=depth(X), flex=flex, roll=roll, stretch=stretch)


def score(ms, phi):
    c = 100 * ms['depth'] + W_PHI * abs(phi)
    for k, (lim, wt) in SOFT.items():
        c += wt * max(0.0, ms[k] - lim)
    return c


def set_world(out, w, node, Mw):
    Lm = np.linalg.inv(w[m.parent[node]]) @ Mw
    out[node] = [Lm[:3, 3].copy(), matrix_quaternion(Lm[:3, :3]), np.ones(3)]


def hinge_alpha(w):
    """alpha (deg) about the upper arm's own axis putting its hinge axis square to the forearm"""
    u = unit(w[FA][:3, 3] - w[UA][:3, 3]); f = unit(w[HD][:3, 3] - w[FA][:3, 3])
    h = w[UA][:3, :3] @ HINGE
    al = np.arange(-60.0, 60.01, 0.5)
    vals = np.array([abs(f @ (axang(u, a) @ h)) for a in al])
    return float(al[np.argmin(vals + 1e-4 * np.abs(al))])


def pose(loc, phi, alpha):
    w = m.world(loc)
    out = dict(loc)
    if abs(phi) > 1e-9:
        S = w[UA][:3, 3]; Wr = w[HD][:3, 3]
        M = np.eye(4); M[:3, :3] = axang(Wr - S, phi); M[:3, 3] = S - M[:3, :3] @ S
        for node in (UA, UAH):
            set_world(out, w, node, M @ w[node])
    w1 = m.world(out)
    if abs(alpha) > 1e-9:
        S = w1[UA][:3, 3]; u = w1[FA][:3, 3] - S
        for node, share in ((UA, 1.0), (UAH, 0.5)):
            M = np.eye(4); M[:3, :3] = axang(u, share * alpha); M[:3, 3] = S - M[:3, :3] @ S
            set_world(out, w1, node, M @ w1[node])
        w2 = m.world(out)
        for node in (FA, FAH):                                   # forearm and its helper keep their world pose
            Lm = np.linalg.inv(w2[m.parent[node]]) @ w1[node]
            out[node] = [Lm[:3, 3].copy(), matrix_quaternion(Lm[:3, :3]), np.ones(3)]
    for joint, helper in ((UA, UAH), (FA, FAH)):                 # helpers: half the joint's local rotation
        out[helper] = [np.asarray(out.get(helper, m.rest[helper])[0], float),     # (helper_keys.py's rule)
                       half_q(joint, out.get(joint, m.rest[joint])[1]), np.ones(3)]
    w3 = m.world(out)
    set_world(out, w3, HD, w[HD])                                # the hand keeps its world pose
    return out


def half_q(joint, q):
    r0 = np.array(doc['nodes'][joint].get('rotation', [0, 0, 0, 1]), float)
    q = np.asarray(q, float)
    h = q * (1.0 if q @ r0 >= 0 else -1.0) + r0
    return h / np.linalg.norm(h)


L = float(m.clip_times(CLIP)[-1])
T = np.linspace(0.0, L, int(round(L * 60)) + 1)
PHI = np.zeros(len(T)); ALPHA = np.zeros(len(T)); before = []
for k, t in enumerate(T):
    loc = m.sample(CLIP, float(t))
    w0, X0 = posed(loc)
    ms0 = measures(w0, X0); before.append(ms0)
    if ms0['depth'] <= 0.0 and ms0['flex'] < SOFT['flex'][0] and not USE_HINGE:
        continue                                                 # nothing to fix at this key
    best = None
    for phi in SWING:
        l1 = pose(loc, phi, 0.0)
        a = hinge_alpha(m.world(l1)) if USE_HINGE else 0.0
        w2, X2 = posed(pose(loc, phi, a))
        c = score(measures(w2, X2), phi)
        if best is None or c < best[0]:
            best = (c, phi, a)
    PHI[k], ALPHA[k] = best[1], best[2]
PHI_S = gaussian_filter1d(PHI, SIGMA, mode='nearest')
ALPHA_S = gaussian_filter1d(ALPHA, SIGMA, mode='nearest')
nodes = (UA, UAH, FA, FAH, HD)
Q = {n: [] for n in nodes}; TR = {n: [] for n in nodes}; after = []
for k, t in enumerate(T):
    loc = m.sample(CLIP, float(t))
    out = pose(loc, PHI_S[k], ALPHA_S[k])
    w2, X2 = posed(out); after.append(measures(w2, X2))
    for n in nodes:
        trs = out.get(n, m.rest[n])
        Q[n].append(np.asarray(trs[1], float)); TR[n].append(np.asarray(trs[0], float))
an = next(a for a in doc['animations'] if a['name'] == CLIP)
tacc = g.append_accessor(T.astype(np.float32), 'SCALAR')
for n in nodes:
    q = np.array(Q[n]); q /= np.linalg.norm(q, axis=1, keepdims=True)
    for j in range(1, len(q)):
        if q[j] @ q[j - 1] < 0: q[j] = -q[j]
    tr = np.array(TR[n])
    an['channels'] = [c for c in an['channels'] if not (c['target']['node'] == n
                                                          and c['target']['path'] in ('rotation', 'translation'))]
    for path, val, kind in (('rotation', q, 'VEC4'), ('translation', tr, 'VEC3')):
        an['samplers'].append(dict(input=tacc, output=g.append_accessor(val.astype(np.float32), kind),
                                   interpolation='LINEAR'))
        an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=n, path=path)))
repack(g); g.write(OUT)


def worst(ms, key):
    v = np.array([x[key] for x in ms]); return [round(float(v.max()), 2), round(float(T[v.argmax()]), 3)]


rep = {'side': SIDE, 'phi deg min/max': [round(float(PHI_S.min()), 1), round(float(PHI_S.max()), 1)],
       'alpha deg min/max': [round(float(ALPHA_S.min()), 1), round(float(ALPHA_S.max()), 1)]}
for key, scale in (('depth', 100), ('flex', 1), ('roll', 1), ('stretch', 1)):
    b, a = worst(before, key), worst(after, key)
    rep[key] = {'before': [round(b[0] * scale, 2), b[1]], 'after': [round(a[0] * scale, 2), a[1]]}
print('ELBOW', json.dumps(rep))
if REPORT:
    json.dump(dict(rep, keys=[dict(t=round(float(t), 3), phi=round(float(p), 1), alpha=round(float(a), 1))
                              for t, p, a in zip(T, PHI_S, ALPHA_S)]), open(REPORT, 'w'), indent=1)
print('WROTE', OUT)
