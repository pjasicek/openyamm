#!/usr/bin/env python3
"""Lane L6 grip fixes: try socket translation offsets (hand-local metres, the socket being a child of the hand) on a
review-viewer GLB and report grip_sheet's measure (l6_grip_measure.py) on a frame set, plus how deep finger/thumb skin
enters the prop (inside test against the prop's sampled surface and normals, the prop rigid on its socket).
Optional 4th and 5th values: a tilt (deg) about e through a pivot on the handle axis (mm towards the little finger from
the hand centroid's foot point), positive = the index-finger end towards the palm side.
Directions: p = the gate's palm normal (hand-local), u = the prop's long axis (hand-local, towards the prop's far end
along +u of the socket), e = u x p. Offsets are given as "p,u,e" in mm.
Usage: l6_socket_sweep.py <viewer glb> <hand> <prop> <finger> <step s> "<p,u,e mm>" ["<p,u,e>" ...]"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import matrix_quaternion, quaternion_matrix  # noqa: E402
from l6_grip_measure import GripMeasure, BARY  # noqa: E402

glb, hand, prop, finger, step = sys.argv[1:6]
offsets = [np.array([float(x) for x in s.split(',')]) / 1000 for s in sys.argv[6:]]
gm = GripMeasure(glb, hand=hand, prop=prop, finger=finger)
doc = gm.g.json
sock = doc['nodes'][gm.ni[prop]]
t0 = np.array(sock.get('translation', [0, 0, 0]), float)
Rs = quaternion_matrix(np.array(sock.get('rotation', [0, 0, 0, 1]), float))
# prop long axis in socket space = PCA of the prop's bind-pose vertices taken back into socket space is the same as
# PCA of the posed prop at rest; use the posed Standing 0 prop and the hand frame
P, W = gm.posed('Standing', 0.0)
H = W[gm.m.joints[gm.hand_j]]
Hinv = np.linalg.inv(H)
q = P[gm.is_prop]
u_w = np.linalg.svd(q - q.mean(0))[2][0]
u_l = Hinv[:3, :3] @ u_w
u_l /= np.linalg.norm(u_l)
p_l = gm.p_local - u_l * (gm.p_local @ u_l)
p_l /= np.linalg.norm(p_l)
e_l = np.cross(u_l, p_l)
print('hand-local p', p_l.round(3), 'u', u_l.round(3), 'e', e_l.round(3), 'socket t0', t0.round(4))
# optional tilt (4th value, deg) about e through a pivot on the handle axis (5th value, mm from the hand centroid's
# foot point towards the little finger): positive tilts the index-finger end of the handle towards the palm side
hc_w = P[gm.is_hand].mean(0)
qc_w = q.mean(0)
foot_l = (Hinv @ np.r_[qc_w + u_w * (hc_w - qc_w).dot(u_w), 1])[:3]
idx_l = (Hinv @ np.r_[W[gm.ni[finger + '1']][:3, 3], 1])[:3]
u_top = u_l if (idx_l - foot_l) @ u_l > 0 else -u_l


def rotm(axis, ang):
    k = axis / np.linalg.norm(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


tilt_sign = 1.0 if (rotm(e_l, 0.1) @ u_top) @ p_l > 0 else -1.0


def socket_pose(off):
    """hand-local socket translation and rotation (quaternion) for an offset p,u,e (m) [, tilt deg, pivot mm]."""
    d_l = off[0] * p_l + off[1] * u_l + off[2] * e_l
    if len(off) < 4:
        return t0 + d_l, None
    R = rotm(e_l, tilt_sign * np.radians(off[3] * 1000))
    pivot = foot_l - u_top * (off[4] if len(off) > 4 else 0.0)
    return pivot + R @ (t0 - pivot) + d_l, matrix_quaternion(R @ Rs)
clips = list(gm.m.clips)
frames = []
for c in clips:
    dur = gm.m.clip_times(c)[-1]
    frames += [(c, float(t)) for t in np.arange(0, dur + 1e-9, float(step))]
# prop surface samples with normals in socket-relative world (per pose: rigid on the socket)
TRI = gm.PROP_TRI
fing_ids = np.concatenate([gm.fing[f] for f in range(5)])


def inside_depth(P):
    pts = (P[TRI][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)
    n = np.cross(P[TRI[:, 1]] - P[TRI[:, 0]], P[TRI[:, 2]] - P[TRI[:, 0]])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    nr = np.repeat(n, len(BARY), axis=0)
    d, k = cKDTree(pts).query(P[fing_ids])
    s = np.einsum('ij,ij->i', P[fing_ids] - pts[k], nr[k])
    deep = (s < 0) & (d < 0.015)
    return float(d[deep].max() * 1000) if deep.any() else 0.0


for off in offsets:
    t_new, q_new = socket_pose(off)
    gm.over = {gm.ni[prop]: {'translation': t_new, **({'rotation': q_new} if q_new is not None else {})}}
    worst = {}
    for c, t in frames:
        P, W = gm.posed(c, t)
        r = gm.measure(P, W)
        if 'error' in r:
            continue
        r['inside_mm'] = inside_depth(P)
        w = worst.setdefault(c, {'back': 0, 'at': 0, 'ch': 1e9, 'wrap': {f: 999 for f in range(5)}, 'inside': 0})
        if r['back_excess_mm'] >= w['back']:
            w['back'], w['at'] = r['back_excess_mm'], t
        w['ch'] = min(w['ch'], r['channel_mm'])
        w['inside'] = max(w['inside'], r['inside_mm'])
        for f in range(5):
            w['wrap'][f] = min(w['wrap'][f], r['wrap_deg'][f])
    print(f'offset p,u,e mm, tilt deg, pivot mm {np.round(off * 1000, 1)} socket {np.round(t_new, 4)} {q_new}')
    for c, w in worst.items():
        print(f"   {c:9s} back {w['back']:5.1f} @{w['at']:.3f} channel min {w['ch']:5.1f} wrap min {w['wrap']} "
              f"finger skin inside prop max {w['inside']:.1f} mm")
