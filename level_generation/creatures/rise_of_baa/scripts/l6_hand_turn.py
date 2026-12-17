#!/usr/bin/env python3
"""Lane L6 (servant grip): turn a hand onto its held prop with a constant local post-rotation of the hand joint,
the prop's socket counter-rotated so the prop's world pose is unchanged in every frame of every clip.

Hand frame from the (refitted) bind: fwd = hand -> MCP centroid, acr = little -> index MCP (orthogonalised). The prop
axis u is the socket's local --axis (default +Y), constant in the hand (the socket's keys are one constant). The
post-rotation R is the shortest arc taking the grip direction d = cos(a) acr + sin(a) fwd (a = --diagonal deg: a
power grip's handle runs from the heel of the hand on the little-finger side to the index finger's base) onto u as the
hand holds it now; with --fraction f only f of that angle is used. Every rotation key of the hand (every clip) and
its rest become q . R; the socket's rest and its keys become R^-1 . (its pose).
Writes <out json> for l6_grip_apply.py: "keys" {clip: {hand: {"rotation": [...]}}} with "expect_keys", plus the
socket's constant "rotations"/"translations" (+ "rest") and their "expect". Prints the angle and the axis.
Usage: l6_hand_turn.py <body glb> <side L|R> <socket> <out json> [--diagonal 20] [--fraction 1] [--axis 0,1,0]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('side')
ap.add_argument('socket')
ap.add_argument('out')
ap.add_argument('--diagonal', type=float, default=20.0)
ap.add_argument('--fraction', type=float, default=1.0)
ap.add_argument('--axis', default='0,1,0')
a = ap.parse_args()
g = Glb(a.glb)
m = Model(g)
s = a.side
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
bind = np.linalg.inv(m.inverse_binds.astype(float))
head = lambda n: bind[jn.index(n)][:3, 3]  # noqa: E731
hand = f'B_{s}_Hand'
Hb = bind[jn.index(hand)]
mcp = np.array([head(f'B_{s}_Finger{i}') for i in (1, 2, 3, 4)])
kn = mcp.mean(0)
fwd = (kn - Hb[:3, 3]) / np.linalg.norm(kn - Hb[:3, 3])
acr = mcp[0] - mcp[3]
acr -= fwd * (acr @ fwd)
acr /= np.linalg.norm(acr)
Rb = Hb[:3, :3] / np.linalg.norm(Hb[:3, :3], axis=0)
al = np.radians(a.diagonal)
d = Rb.T @ (np.cos(al) * acr + np.sin(al) * fwd)
d /= np.linalg.norm(d)


def const_keys(node, path):
    vals = []
    for an in g.json['animations']:
        for ch in an['channels']:
            if ch['target']['node'] == ni[node] and ch['target']['path'] == path:
                vals.append(g.accessor(an['samplers'][ch['sampler']]['output']).astype(float))
    v = np.concatenate(vals)
    if np.abs(v - v[0]).max() > 1e-5 and not (path == 'rotation' and np.minimum(np.abs(v - v[0]), np.abs(v + v[0])).max() < 1e-5):
        raise SystemExit(f'{node} {path} keys are not one constant')
    return v[0]


sq = const_keys(a.socket, 'rotation')
st = const_keys(a.socket, 'translation')
# the socket's parent must be the hand
if names[m.parent[ni[a.socket]]] != hand:
    raise SystemExit(f'{a.socket} is not a child of {hand}')
S = np.eye(4)
S[:3, :3] = quaternion_matrix(sq)[:3, :3]
S[:3, 3] = st
u = S[:3, :3] @ np.array([float(x) for x in a.axis.split(',')])
u /= np.linalg.norm(u)
if u @ d < 0:
    u = -u
ax = np.cross(d, u)
ang = np.arctan2(np.linalg.norm(ax), d @ u) * a.fraction
ax /= np.linalg.norm(ax)
K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
R = np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K
qR = matrix_quaternion(np.pad(R, ((0, 1), (0, 1))) + np.diag([0, 0, 0, 1.0]))
print(f'post-rotation {np.degrees(ang):.1f} deg about hand-local {ax.round(3).tolist()} (diagonal {a.diagonal} deg, '
      f'fraction {a.fraction}); grip direction to handle before {np.degrees(np.arccos(np.clip(d @ u, -1, 1))):.1f} deg')


def qmul(p, q):
    x1, y1, z1, w1 = p
    x2, y2, z2, w2 = q
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


qRi = qR * np.array([-1, -1, -1, 1.0])
keys, expect = {}, {}
for an in g.json['animations']:
    for ch in an['channels']:
        if ch['target']['node'] == ni[hand] and ch['target']['path'] == 'rotation':
            v = g.accessor(an['samplers'][ch['sampler']]['output']).astype(float)
            v = v / np.linalg.norm(v, axis=1, keepdims=True)
            keys.setdefault(an['name'], {})[hand] = {'rotation': [qmul(q, qR).tolist() for q in v]}
            expect.setdefault(an['name'], {})[hand] = {'rotation': v.tolist()}
rest_q = np.array(g.json['nodes'][ni[hand]].get('rotation', [0, 0, 0, 1.0]))
new_sq = qmul(qRi, sq)
new_st = R.T @ st
fix = {'about': f'hand post-rotation {np.degrees(ang):.2f} deg (l6_hand_turn.py), socket counter-rotated',
       'keys': keys, 'expect_keys': expect,
       'rest_values': {hand: {'rotation': qmul(rest_q, qR).tolist()}},
       'expect_rest_values': {hand: {'rotation': rest_q.tolist()}},
       'rotations': {a.socket: new_sq.tolist()}, 'translations': {a.socket: new_st.tolist()}, 'rest': [a.socket],
       'expect': {'rotations': {a.socket: sq.tolist()}, 'translations': {a.socket: st.tolist()}},
       'post_rotation': qR.tolist()}
Path(a.out).write_text(json.dumps(fix) + '\n')
print('WROTE', a.out)
