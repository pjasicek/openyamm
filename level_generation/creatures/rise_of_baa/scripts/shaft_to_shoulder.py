#!/usr/bin/env python3
"""Bring a two-handed shaft within the support arm's reach (lane F1, 2026-12-12: the soldier's spear thrust, whose
right hand pushed straight forward while the spear points 30 deg across the body, so the shaft slid sideways 30 cm
away from the left shoulder at the blow and the left hand could not stay on it).

Per frame of <clip> (60 fps grid plus the clip's keys): the prop's shaft line (principal axis of its LOD0 vertices on
the socket) and the support shoulder (Bip01 <side> UpperArm). Where the shoulder lies farther from the line than
--target x the support arm's length (upper arm + forearm), the main hand's wrist is moved by the shortfall straight
towards the shoulder (perpendicular to the shaft, so the shaft keeps its direction and only slides sideways),
the moves smoothed over +-(--smooth) s and never larger than needed. The main arm is re-solved by two-bone IK in its
own bend plane and the main hand keeps its world rotation (reach_forward.py's method, rob_soldier_claude). Only the
main arm's UpperArm, Forearm and Hand rotation keys of that clip change; run helper_keys.py after (the half-joint
helpers), then support_hand_rob.py for the support hand.
Usage: shaft_to_shoulder.py <in glb> <prop glb> <out glb> --clip AttackThrust --socket Xbase [--main R] [--target 0.92]
       [--smooth 0.06] [--window t0,t1]"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('out')
ap.add_argument('--clip', required=True)
ap.add_argument('--socket', required=True)
ap.add_argument('--main', default='R', choices=['L', 'R'])
ap.add_argument('--target', type=float, default=0.92)
ap.add_argument('--smooth', type=float, default=0.06)
ap.add_argument('--window', default='', help='t0,t1: only frames in this stretch are moved (eased by --smooth)')
args = ap.parse_args()
sup = 'L' if args.main == 'R' else 'R'

g = Glb(args.body)
doc = g.json
m = Model(g)
names = [n.get('name') for n in doc['nodes']]
N = {n: i for i, n in enumerate(names)}
UA, FA, HD = (N[f'Bip01 {args.main} {k}'] for k in ('UpperArm', 'Forearm', 'Hand'))
SUA, SFA, SHD = (N[f'Bip01 {sup} {k}'] for k in ('UpperArm', 'Forearm', 'Hand'))
SOCK = N[args.socket]
pg = Glb(args.prop)
V = pg.accessor(pg.json['meshes'][0]['primitives'][0]['attributes']['POSITION'])[:, :3].astype(float)
c0 = V.mean(0)
u0 = np.linalg.svd(V - c0)[2][0]


def unit(v):
    return v / max(np.linalg.norm(v), 1e-12)


def rot_between(a, b):
    a, b = unit(a), unit(b)
    v = np.cross(a, b)
    c = float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K * (1 / (1 + c))


def smooth01(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def local_of(w, node, Mw):
    Lm = np.linalg.inv(w[m.parent[node]]) @ Mw
    return [Lm[:3, 3].copy(), matrix_quaternion(Lm[:3, :3]), np.ones(3)]


L = float(m.clip_times(args.clip)[-1])
# Grid points can round to an existing clip key when stored as glTF FLOAT.
# Merge at the precision of the exported accessor before solving.
grid = np.linspace(0.0, L, int(round(L * 60)) + 1, dtype=np.float32)
T = np.union1d(grid, np.asarray(m.clip_times(args.clip), np.float32)).astype(float)
need = np.zeros((len(T), 3))
for k, t in enumerate(T):
    w = m.world(m.sample(args.clip, float(t)))
    S = w[SOCK]
    cw = S[:3, :3] @ c0 + S[:3, 3]
    uw = unit(S[:3, :3] @ u0)
    sh = w[SUA][:3, 3]
    arm = np.linalg.norm(w[SFA][:3, 3] - sh) + np.linalg.norm(w[SHD][:3, 3] - w[SFA][:3, 3])
    d = sh - cw
    perp = d - uw * (uw @ d)
    short = np.linalg.norm(perp) - args.target * arm
    if short > 0:
        need[k] = unit(perp) * short
if args.window:
    w0, w1 = (float(x) for x in args.window.split(','))
    need[(T < w0) | (T > w1)] = 0.0
# smooth: a moving max of the shortfall's size over +-smooth (so the smoothed move never falls short), then a
# Gaussian of the same width over the vectors scaled to that size
mag = np.linalg.norm(need, axis=1)
big = np.array([mag[np.abs(T - t) <= args.smooth].max() for t in T])
dirs = np.array([unit(v) if np.linalg.norm(v) > 0 else np.zeros(3) for v in need])
for k in np.where(mag == 0)[0]:  # direction where no move is needed: the nearest frame's that needs one
    nz = np.where(mag > 0)[0]
    if len(nz):
        dirs[k] = dirs[nz[np.argmin(np.abs(T[nz] - T[k]))]]
OFF = dirs * big[:, None]
sig = args.smooth / 2
OFF = np.array([(np.exp(-0.5 * ((T - t) / sig) ** 2)[:, None] * OFF).sum(0)
                / np.exp(-0.5 * ((T - t) / sig) ** 2).sum() for t in T])
if args.window:  # nothing moves outside the window and its eases: the clip's ends stay as they were
    s = args.smooth
    OFF *= np.minimum(smooth01((T - (w0 - 2 * s)) / s), smooth01(((w1 + 2 * s) - T) / s))[:, None]

Q = {n: [] for n in (UA, FA, HD)}
miss = 0.0
for k, t in enumerate(T):
    loc = m.sample(args.clip, float(t))
    w = m.world(loc)
    out = dict(loc)
    if np.linalg.norm(OFF[k]) > 1e-6:
        S, E, W = w[UA][:3, 3], w[FA][:3, 3], w[HD][:3, 3]
        a, b = np.linalg.norm(E - S), np.linalg.norm(W - E)
        Wt = W + OFF[k]
        dv = Wt - S
        d = min(np.linalg.norm(dv), a + b - 1e-4)
        u = unit(dv)
        perp = unit((E - S) - ((E - S) @ u) * u)
        cA = np.clip((a * a + d * d - b * b) / (2 * a * d), -1, 1)
        E2 = S + a * (cA * u + np.sqrt(1 - cA * cA) * perp)
        W2 = S + d * u
        miss = max(miss, float(np.linalg.norm(W2 - Wt)))
        Mu = w[UA].copy()
        Mu[:3, :3] = rot_between(E - S, E2 - S) @ w[UA][:3, :3]
        out[UA] = local_of(w, UA, Mu)
        w1 = m.world(out)
        Mf = w1[FA].copy()
        Mf[:3, :3] = rot_between(w1[HD][:3, 3] - w1[FA][:3, 3], W2 - E2) @ w1[FA][:3, :3]
        out[FA] = local_of(w1, FA, Mf)
        w2 = m.world(out)
        Mh = w[HD].copy()
        Mh[:3, 3] = w2[HD][:3, 3]
        out[HD] = local_of(w2, HD, Mh)
    for n in Q:
        Q[n].append(np.asarray(out.get(n, m.rest[n])[1], float))
an = next(a for a in doc['animations'] if a['name'] == args.clip)
tacc = g.append_accessor(T.astype(np.float32).reshape(-1, 1), 'SCALAR')
for n in Q:
    q = np.array(Q[n])
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    for j in range(1, len(q)):
        if q[j] @ q[j - 1] < 0:
            q[j] = -q[j]
    an['channels'] = [c for c in an['channels'] if not (c['target']['node'] == n and c['target']['path'] == 'rotation')]
    an['samplers'].append({'input': tacc, 'output': g.append_accessor(q.astype(np.float32), 'VEC4'),
                           'interpolation': 'LINEAR'})
    an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': n, 'path': 'rotation'}})
g.write(args.out)
om = np.linalg.norm(OFF, axis=1)
moved = T[om > 1e-3]
print(f'{args.clip}: shortfall max {mag.max() * 100:.1f} cm at {T[np.argmax(mag)]:.3f} s, move max {om.max() * 100:.1f} cm, '
      f'moved {moved.min() if len(moved) else 0:.3f}-{moved.max() if len(moved) else 0:.3f} s, '
      f'wrist target missed by at most {miss * 1000:.1f} mm')
