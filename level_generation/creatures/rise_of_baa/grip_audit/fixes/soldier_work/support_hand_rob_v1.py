#!/usr/bin/env python3
"""Close a support hand round a shaft the other hand holds (a two-handed thrust), only where it meets it, as clip keys.

The shaft: the principal axis of a prop GLB's mesh on its socket node (the main hand's attachment); with several props
(the soldier's spear and glaive on the same socket) the average of their axes. The fist: fist_solve_rob.py --virtual
--place on this hand and the shaft's radius, whose .fist.json gives the fingers' local rotations and the handle line
in the hand's local frame (handle_hand_local).

Per clip in --clips, on a time grid (every original key of the arm chain plus --fps samples):
1. reach: distance from the original hand's handle line centre to the shaft axis (the closest point within the
   shaft). Lock windows: runs of frames closer than --on m, merged across gaps shorter than --merge s; weight w = 1
   inside, a smoothstep ramp over --ramp s before and after (inside the clip).
2. target hand: the original hand turned by the smallest rotation that lays its handle line along the shaft, then
   moved so the line's centre sits on the shaft axis at its closest point (the hand slides along the shaft as it
   did). Blend: rotation slerp and position lerp by w, plus a lift of --lift m * 4w(1-w) towards the hand's back
   (the open hand comes in palm first, not through the shaft).
3. arm: two-bone IK (upper arm, forearm) to the blended wrist, the elbow kept in the plane of the original elbow and
   the forearm turning about its hinge; the hand's local rotation takes the blended orientation. Helper bones
   (<upper>_H under the clavicle, <forearm>_H under the upper arm: half-rotation joints of this rig) take half of
   their joint's change.
4. fingers: slerp from the clip's keys to the fist by wf = smoothstep of w over [--close-from, 1] (they close as the
   hand arrives).
Rotation channels of these joints in those clips get new keys on the grid (outside the windows the original values);
translation keys are not touched. Writes <out glb> and <out glb>.support.json (windows, max hand shift, IK reach).

Usage: support_hand_rob.py <body glb> <out glb> --props a.glb[,b.glb] --socket Xbase --side L --fist <fist.json>
       [--clips Attack,AttackThrust,Attack2] [--on 0.12] [--ramp 0.12] [--merge 0.1] [--lift 0.04] [--fps 60]
       [--close-from 0.6]"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('out')
ap.add_argument('--props', required=True)
ap.add_argument('--socket', required=True)
ap.add_argument('--side', default='L', choices=['L', 'R'])
ap.add_argument('--fist', required=True)
ap.add_argument('--clips', default='Attack,AttackThrust,Attack2')
ap.add_argument('--on', type=float, default=0.12)
ap.add_argument('--ramp', type=float, default=0.12)
ap.add_argument('--merge', type=float, default=0.1)
ap.add_argument('--lift', type=float, default=0.04)
ap.add_argument('--fps', type=float, default=60.0)
ap.add_argument('--close-from', type=float, default=0.6)
args = ap.parse_args()

g = Glb(args.body)
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
ni = {n: i for i, n in enumerate(names)}
fist = json.loads(Path(args.fist).read_text())
FIST = {n: np.asarray(q, float) for n, q in fist['local_rotations'].items()}
Ch = np.asarray(fist['handle_hand_local']['C'], float)
Ah = np.asarray(fist['handle_hand_local']['A'], float)
HAND = next(names[m.parent[ni[n]]] for n in FIST if 'hand' in names[m.parent[ni[n]]].lower())
ROOTS = [n for n in FIST if names[m.parent[ni[n]]] == HAND]


def finger_of(name):  # fist_solve_rob.py's rule: 0 thumb, 1 index, 2 middle, 3 ring, 4 little
    low = name.lower()
    for k, word in ((0, 'thumb'), (1, 'index'), (2, 'middle')):
        if word in low:
            return k
    if re.search(r'(^|[\s_.]|hand)ring', low):
        return 3
    if re.search(r'pinky|little', low):
        return 4
    found = re.search(r'finger(\d)', low)
    return int(found.group(1)) if found and int(found.group(1)) <= 4 else None


FR = {finger_of(n): n for n in ROOTS}
LONG = [FR[k] for k in (1, 2, 3, 4) if k in FR]
NSIGN = 1.0 if args.side == 'R' else -1.0
FORE = names[m.parent[ni[HAND]]]
UPPER = names[m.parent[ni[FORE]]]
HELP = {UPPER: UPPER + '_H' if UPPER + '_H' in ni else None, FORE: FORE + '_H' if FORE + '_H' in ni else None}
print('ARM', UPPER, FORE, HAND, '| helpers', HELP, '| fist joints', len(FIST), flush=True)


def unit(v):
    return v / np.linalg.norm(v)


def rot_between(a, b):
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), float(a @ b)
    if c < -0.999999:
        p = unit(np.cross(a, [1.0, 0, 0] if abs(a[0]) < 0.9 else [0, 1.0, 0]))
        return 2 * np.outer(p, p) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def rot_axis(axis, ang):
    a = unit(axis)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def nrot(M):
    return M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0, keepdims=True)


def slerp_q(q0, q1, t):
    q0, q1 = np.asarray(q0, float), np.asarray(q1, float)
    if q0 @ q1 < 0:
        q1 = -q1
    d = float(np.clip(q0 @ q1, -1, 1))
    if d > 0.9995:
        q = q0 + t * (q1 - q0)
        return q / np.linalg.norm(q)
    th = np.arccos(d)
    return (np.sin((1 - t) * th) * q0 + np.sin(t * th) * q1) / np.sin(th)


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


# the shaft in socket space
axes = []
for p in args.props.split(','):
    pg = Glb(p)
    P = pg.accessor(pg.json['meshes'][pg.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION'])
    P = P.astype(float)
    c = P.mean(0)
    u = np.linalg.eigh(np.cov((P - c).T))[1][:, -1]
    if u[np.argmax(np.abs(u))] < 0:
        u = -u
    s = (P - c) @ u
    axes.append((c, u, float(s.min()), float(s.max())))
c_s = np.mean([a[0] for a in axes], 0)
u_s = unit(np.mean([a[1] for a in axes], 0))
s_lo = max(min((a[0] - c_s) @ u_s + a[2] for a in axes), -10)
s_hi = min(max((a[0] - c_s) @ u_s + a[3] for a in axes), 10)
sock = ni[args.socket]

ARM = [UPPER, FORE, HAND] + [h for h in HELP.values() if h]
JOINTS = ARM + list(FIST)
report = {'body': args.body, 'props': args.props, 'fist': args.fist, 'clips': {}}
new_keys = {}  # clip -> {joint: (times, quats)}
for clip in args.clips.split(','):
    an = next(a for a in doc['animations'] if a['name'] == clip)
    tmax = max(float(doc['accessors'][s_['input']]['max'][0]) for s_ in an['samplers'])
    grid = set(np.round(np.arange(0, tmax + 1e-6, 1.0 / args.fps), 6))
    for ch in an['channels']:
        if names[ch['target']['node']] in (UPPER, FORE, HAND) and ch['target']['path'] == 'rotation':
            grid |= set(np.round(g.accessor(an['samplers'][ch['sampler']]['input']).astype(float).ravel(), 6))
    T = np.array(sorted(x for x in grid if x <= tmax + 1e-6))
    poses = [m.sample(clip, float(t)) for t in T]
    Ws = [m.world(p) for p in poses]
    dist = []
    for W in Ws:
        S = W[sock]
        cw, uw = S[:3, :3] @ c_s + S[:3, 3], unit(S[:3, :3] @ u_s)
        H = W[ni[HAND]]
        cp = H[:3, :3] @ Ch + H[:3, 3]
        sv = float(np.clip((cp - cw) @ uw, s_lo, s_hi))
        dist.append(float(np.linalg.norm(cp - (cw + uw * sv))))
    dist = np.array(dist)
    near = dist < args.on
    runs, k = [], 0
    while k < len(T):
        if near[k]:
            j = k
            while j + 1 < len(T) and near[j + 1]:
                j += 1
            runs.append([T[k], T[j]])
            k = j + 1
        else:
            k += 1
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < args.merge:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    w = np.zeros(len(T))
    for a, b in merged:
        w = np.maximum(w, np.where((T >= a) & (T <= b), 1.0, np.where(T < a, smooth(1 - (a - T) / args.ramp),
                                                                       smooth(1 - (T - b) / args.ramp))))
    wf = smooth((w - args.close_from) / (1 - args.close_from))
    info = {'windows_s': [[round(a, 3), round(b, 3)] for a, b in merged], 'hand_shift_max_cm': 0.0,
            'reach_clamped_frames': 0, 'min_dist_cm': round(float(dist.min()) * 100, 1)}
    keys = {n: [] for n in JOINTS}
    for k, (t, pose, W) in enumerate(zip(T, poses, Ws)):
        loc = {n: np.asarray(pose.get(ni[n], m.rest[ni[n]])[1], float) for n in JOINTS}
        if w[k] <= 0:
            for n in JOINTS:
                keys[n].append(loc[n])
            continue
        S = W[sock]
        cw, uw = S[:3, :3] @ c_s + S[:3, 3], unit(S[:3, :3] @ u_s)
        H = W[ni[HAND]]
        Rh = nrot(H)
        sc = np.linalg.norm(H[:3, :3], axis=0)
        a_w = unit(H[:3, :3] @ Ah)
        Ral = rot_between(a_w, uw if a_w @ uw >= 0 else -uw)
        Rt = Ral @ Rh
        cp = H[:3, :3] @ Ch + H[:3, 3]
        sv = float(np.clip((cp - cw) @ uw, s_lo, s_hi))
        q = cw + uw * sv
        pt = q - (Rt * sc[None, :]) @ Ch
        qh0, qht = matrix_quaternion(Rh), matrix_quaternion(Rt)
        Rb = quaternion_matrix(slerp_q(qh0, qht, w[k]))
        kn = np.mean([W[ni[n]][:3, 3] for n in LONG], 0)
        fwd = unit(kn - H[:3, 3])
        acr = W[ni[LONG[0]]][:3, 3] - W[ni[LONG[-1]]][:3, 3]
        acr = unit(acr - fwd * (acr @ fwd))
        n_t = Rt @ Rh.T @ (NSIGN * np.cross(acr, fwd))  # the target hand's palmar normal
        pb = (1 - w[k]) * H[:3, 3] + w[k] * pt
        pb = pb - n_t * args.lift * 4 * w[k] * (1 - w[k])  # lifted to the back: the open palm comes onto the shaft
        info['hand_shift_max_cm'] = max(info['hand_shift_max_cm'], round(float(np.linalg.norm(pb - H[:3, 3])) * 100, 2))
        # two-bone IK
        s_ = W[ni[UPPER]][:3, 3]
        e_ = W[ni[FORE]][:3, 3]
        h_ = H[:3, 3]
        L1, L2 = np.linalg.norm(e_ - s_), np.linalg.norm(h_ - e_)
        d_ = pb - s_
        dl = float(np.linalg.norm(d_))
        lo_, hi_ = abs(L1 - L2) + 1e-4, L1 + L2 - 1e-4
        if dl > hi_ or dl < lo_:
            info['reach_clamped_frames'] += 1
            dl = float(np.clip(dl, lo_, hi_))
        uh = unit(d_)
        pole = (e_ - s_) - uh * ((e_ - s_) @ uh)
        if np.linalg.norm(pole) < 1e-6:
            pole = np.cross(uh, np.cross(e_ - s_, h_ - e_))
        pole = unit(pole)
        ca = (L1 * L1 + dl * dl - L2 * L2) / (2 * L1 * dl)
        sa = np.sqrt(max(0.0, 1 - ca * ca))
        e2 = s_ + uh * L1 * ca + pole * L1 * sa
        h2 = s_ + uh * dl
        # upper arm: the frame (bone direction, elbow plane normal) mapped onto the new one
        n1 = unit(np.cross(e_ - s_, h_ - e_))
        n2 = unit(np.cross(e2 - s_, h2 - e2))
        F1 = np.column_stack([unit(e_ - s_), n1, np.cross(unit(e_ - s_), n1)])
        F2 = np.column_stack([unit(e2 - s_), n2, np.cross(unit(e2 - s_), n2)])
        Rsw = F2 @ F1.T
        RU = Rsw @ nrot(W[ni[UPPER]])
        # forearm: the swung forearm turned about the hinge (n2) onto the new forearm direction
        f_sw = Rsw @ unit(h_ - e_)
        ang = np.arctan2(np.cross(f_sw, unit(h2 - e2)) @ n2, f_sw @ unit(h2 - e2))
        RF = rot_axis(n2, ang) @ Rsw @ nrot(W[ni[FORE]])
        RP = nrot(W[m.parent[ni[UPPER]]])
        newloc = {UPPER: matrix_quaternion(RP.T @ RU), FORE: matrix_quaternion(RU.T @ RF),
                  HAND: matrix_quaternion(RF.T @ Rb)}
        for main, helper in HELP.items():
            if helper:
                d_q = quaternion_matrix(newloc[main]) @ quaternion_matrix(loc[main]).T
                half = slerp_q(np.array([0, 0, 0, 1.0]), matrix_quaternion(d_q), 0.5)
                newloc[helper] = matrix_quaternion(quaternion_matrix(half) @ quaternion_matrix(loc[helper]))
        for n in FIST:
            newloc[n] = slerp_q(loc[n], FIST[n], wf[k])
        for n in JOINTS:
            q_ = np.asarray(newloc.get(n, loc[n]), float)
            keys[n].append(q_ / np.linalg.norm(q_))
    for n in JOINTS:  # one hemisphere along time
        Q = np.array(keys[n])
        for k in range(1, len(Q)):
            if Q[k] @ Q[k - 1] < 0:
                Q[k] = -Q[k]
        keys[n] = Q
    new_keys[clip] = (T, keys)
    report['clips'][clip] = info
    print(clip, info, flush=True)

# write: every rotation channel of these joints in these clips gets the grid keys (a channel added where missing)
for clip, (T, keys) in new_keys.items():
    an = next(a for a in doc['animations'] if a['name'] == clip)
    t_acc = g.append_accessor(T.astype(np.float32).reshape(-1, 1), 'SCALAR')
    have = {}
    for ch in an['channels']:
        if ch['target']['path'] == 'rotation':
            have[names[ch['target']['node']]] = ch
    for n in JOINTS:
        o_acc = g.append_accessor(np.asarray(keys[n], np.float32), 'VEC4')
        an['samplers'].append({'input': t_acc, 'output': o_acc, 'interpolation': 'LINEAR'})
        if n in have:
            have[n]['sampler'] = len(an['samplers']) - 1
        else:
            an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': ni[n], 'path': 'rotation'}})
g.write(args.out)
Path(args.out + '.support.json').write_text(json.dumps(report, indent=1))
print('WROTE', args.out)
