#!/usr/bin/env python3
"""Lane L6 grip fixes: re-curl fingers round a held prop's handle, judged by the coordinator's gate itself
(grip_sheet.py's measure, via l6_grip_measure.py) on a review-viewer GLB (the prop merged rigid on its joint).

Each finger's three joints (B_<s>_Finger<i>, <i>1, <i>2) turn by an extra angle about the handle axis (--axis u, the gate's
axis u at the first frame, carried into each joint's local frame, so the turn is a constant local post-rotation and
every clip gets the same pose); positive = round towards the palm side (the sign is tried). Fingers are solved one
after another (--fingers order), each with a grid (step --step deg over --min-angle..--max-angle) then coordinate
refinement (to 1.25 deg). A finger's pose is feasible when, on every --frames frame, none of its skin is inside the
prop deeper than --max-inside mm (nearest prop surface sample's face normal) and it keeps --min-gap mm off its
neighbouring fingers; among feasible poses the solve takes the highest wrap up to --target (per finger: one value, or
"keep" = that finger's wrap before any change, at the same frames), then the smallest total turn.
--socket-shift dx,dy,dz: the socket's translation (hand-local m) moved by this in every frame first (the prop
re-seated); --thumb: also turn the thumb's two outer joints (B_<s>_Finger0.001/.002 or 01/02) the same way, judged by
the inside test only (its wrap is not gated).
The fingers' clip keys must be constant (one pose in every clip), as in the wave-1 bases.

Writes <out json>, a fix for l6_grip_apply.py: "rotations" (absolute, every clip), "expect" (the keys before),
"translations" for a socket shift, plus the angles and the gate rows before and after on the frames.
Usage: l6_curl_solve.py <viewer glb> <hand> <prop> <finger prefix> <out json> [--fingers 4] [--target 125|keep]
       [--frames Standing:0,Cast:0] [--step 10] [--min-angle 0] [--max-angle 80] [--max-inside 0.3]
       [--min-gap 1.0] [--socket-shift dx,dy,dz] [--thumb]"""
import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import matrix_quaternion, quaternion_matrix  # noqa: E402
from l6_grip_measure import GripMeasure, BARY, REACH  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('hand')
ap.add_argument('prop')
ap.add_argument('finger')
ap.add_argument('out')
ap.add_argument('--fingers', default='4')
ap.add_argument('--target', default='125')
ap.add_argument('--frames', default='Standing:0,Cast:0')
ap.add_argument('--step', type=float, default=10.0)
ap.add_argument('--min-angle', type=float, default=0.0)
ap.add_argument('--max-angle', type=float, default=80.0)
ap.add_argument('--max-inside', type=float, default=0.3)
ap.add_argument('--min-gap', type=float, default=1.0)
ap.add_argument('--socket-shift', default='')
ap.add_argument('--thumb', action='store_true')
ap.add_argument('--axis', default='u', choices=['u', 'x', 'y', 'z'], help='turn axis: the handle axis u, or the joints\' own local x/y/z (their natural flex axis)')
ap.add_argument('--probe', default='', help='only evaluate "sign:a,b,c;..." for the first finger and print the gate rows')
ap.add_argument('--thumb-root', action='store_true', help='--thumb turns its root joint (B_<s>_Finger0) too')
ap.add_argument('--thumb-axis', default='', choices=['', 'u', 'x', 'y', 'z'], help='turn axis of the thumb joints (default --axis)')
ap.add_argument('--start', default='', help='fingers already solved, kept: "<finger>:<sign>:a,b,c;..." (their angles are written too)')
a = ap.parse_args()

gm = GripMeasure(a.glb, hand=a.hand, prop=a.prop, finger=a.finger)
m = gm.m
FINGERS = [int(x) for x in a.fingers.split(',') if x]
thumb_names = [f'{a.finger}0.001', f'{a.finger}0.002'] if f'{a.finger}0.001' in gm.ni else [f'{a.finger}01', f'{a.finger}02']
CH = {i: [f'{a.finger}{i}', f'{a.finger}{i}1', f'{a.finger}{i}2'] for i in (1, 2, 3, 4)}
CH[0] = ([f'{a.finger}0'] if a.thumb_root else []) + thumb_names
PRESET = {int(s.split(':')[0]): (int(s.split(':')[1]), np.array([float(x) for x in s.split(':')[2].split(',')]))
          for s in a.start.split(';') if s}
SOLVE = FINGERS + ([0] if a.thumb else [])
ORDER = [i for i in PRESET if i not in SOLVE] + SOLVE
frames = [(s.split(':')[0], float(s.split(':')[1])) for s in a.frames.split(',')]
loc0 = m.sample(*frames[0])
ALLN = [n for i in ORDER for n in CH[i]]
q0 = {n: np.asarray(loc0.get(gm.ni[n], m.rest[gm.ni[n]])[1], float) for n in ALLN}
for clip in m.clips:
    for t in (0.0, m.clip_times(clip)[-1]):
        lc = m.sample(clip, t)
        for n in ALLN:
            q = np.asarray(lc.get(gm.ni[n], m.rest[gm.ni[n]])[1], float)
            if min(np.abs(q - q0[n]).max(), np.abs(q + q0[n]).max()) > 2e-3:
                raise SystemExit(f'{n} is not one pose in every clip ({clip} {t})')
sock = gm.ni[a.prop]
t_sock = np.asarray(loc0.get(sock, m.rest[sock])[0], float)
shift = np.array([float(x) for x in a.socket_shift.split(',')]) if a.socket_shift else np.zeros(3)
base_over = {sock: {'translation': t_sock + shift}} if a.socket_shift else {}

P, W = gm.posed(*frames[0])
q_all = P[gm.is_prop]
u_w = np.linalg.svd(q_all - q_all.mean(0))[2][0]


def unit_cols(R):
    return R / np.linalg.norm(R, axis=0)


def _axis(n, ax):
    return unit_cols(W[gm.ni[n]][:3, :3]).T @ u_w if ax == 'u' else np.eye(3)['xyz'.index(ax)]


AX = {n: _axis(n, (a.thumb_axis or a.axis) if n in CH[0] else a.axis) for n in ALLN}


def rot(axis, ang):
    k = axis / np.linalg.norm(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


cur_angles = {i: np.zeros(len(CH[i])) for i in ORDER}
SIGN = {}
for _i, (_s, _ang) in PRESET.items():
    SIGN[_i] = _s
    cur_angles[_i] = _ang


def quats(angles_by_f):
    out = {}
    for i, ang in angles_by_f.items():
        for n, d in zip(CH[i], ang):
            out[n] = matrix_quaternion(quaternion_matrix(q0[n]) @ rot(AX[n], SIGN.get(i, 1) * np.radians(d)))
    return out


def evaluate(angles_by_f, fi):
    over = dict(base_over)
    for n, q in quats(angles_by_f).items():
        over[gm.ni[n]] = {'rotation': q}
    gm.over = over
    rows = []
    f_ids = gm.fing[fi]
    neigh = [k for k in (fi - 1, fi + 1) if 1 <= k <= 4] if fi else [1, 2]
    nb_ids = np.concatenate([gm.fing[k] for k in neigh])
    for clip, t in frames:
        P, W = gm.posed(clip, t)
        r = gm.measure(P, W)
        TRI = gm.PROP_TRI
        pts = (P[TRI][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)
        fist = P[gm.is_hand | gm.is_finger].mean(0)
        keep = np.linalg.norm(pts - fist, axis=1) < REACH * 1.5
        nrm = np.cross(P[TRI[:, 1]] - P[TRI[:, 0]], P[TRI[:, 2]] - P[TRI[:, 0]])
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        nr = np.repeat(nrm, len(BARY), axis=0)[keep]
        pts = pts[keep]
        X = P[f_ids]
        d, k = cKDTree(pts).query(X)
        s = np.einsum('ij,ij->i', X - pts[k], nr[k])
        deep = (s < 0) & (d < 0.015)
        r['inside_mm'] = round(float(d[deep].max() * 1000) if deep.any() else 0.0, 2)
        r['neighbour_gap_mm'] = round(float(cKDTree(P[nb_ids]).query(X)[0].min() * 1000), 2)
        rows.append(r)
    return rows


def judge(rows, fi, tgt):
    ok = all(r['inside_mm'] <= a.max_inside for r in rows)
    if fi:
        ok = ok and all(r['neighbour_gap_mm'] >= a.min_gap for r in rows)
        wrap = min(r['wrap_deg'][fi] for r in rows)
    else:
        wrap = 0
    return ok, min(wrap, tgt)


if a.probe:  # evaluate given angles only: --probe "sign:a,b,c;sign:a,b,c" for the first finger of --fingers
    for item in a.probe.split(';'):
        sg, angs = item.split(':')
        SIGN[ORDER[0]] = int(sg)
        test = {i: np.zeros(len(CH[i])) for i in ORDER}
        test[ORDER[0]] = np.array([float(x) for x in angs.split(',')])
        for r in evaluate(test, ORDER[0]):
            print(f"probe {item}: wrap {r['wrap_deg']} inside {r['inside_mm']} gap {r['neighbour_gap_mm']} "
                  f"back {r['back_excess_mm']}")
    sys.exit(0)
zero = {i: np.zeros(len(CH[i])) for i in ORDER}
gm.over = {}
orig_rows = [gm.row(c, t) for c, t in frames]
before_rows = {i: evaluate(zero, i) for i in ORDER}
report = {'glb': a.glb, 'frames': a.frames, 'socket_shift': shift.tolist(), 'fingers': {}}
for fi in SOLVE:
    tgt = (min(r['wrap_deg'][fi] for r in orig_rows) if a.target == 'keep' else float(a.target)) if fi else 0
    trial = {}
    for s in (1, -1):
        SIGN[fi] = s
        test = dict(cur_angles)
        test[fi] = np.full(len(CH[fi]), 15.0)
        rows = evaluate(test, fi)
        trial[s] = (min(r['wrap_deg'][fi] for r in rows) if fi else 0,
                    -float(np.mean([r['neighbour_gap_mm'] for r in rows])))
    SIGN[fi] = 1 if trial[1] >= trial[-1] else -1
    grid = np.arange(a.min_angle, a.max_angle + 1e-9, a.step)
    best = None
    for ang in itertools.product(*([grid] * len(CH[fi]))):
        test = dict(cur_angles)
        test[fi] = np.array(ang, float)
        ok, w = judge(evaluate(test, fi), fi, tgt)
        if not ok:
            continue
        key = (-w, float(np.abs(ang).sum()))
        if best is None or key < best[0]:
            best = (key, np.array(ang, float))
    if best is None:
        raise SystemExit(f'finger {fi}: no pose keeps it out of the prop and off its neighbours')
    stepv = a.step / 2
    while stepv >= 1.25:
        improved = True
        while improved:
            improved = False
            for j in range(len(CH[fi])):
                for sg in (-1, 1):
                    tr = best[1].copy()
                    tr[j] = np.clip(tr[j] + sg * stepv, a.min_angle, a.max_angle)
                    test = dict(cur_angles)
                    test[fi] = tr
                    ok, w = judge(evaluate(test, fi), fi, tgt)
                    key = (-w, float(np.abs(tr).sum()))
                    if ok and key < best[0]:
                        best, improved = (key, tr), True
        stepv /= 2
    cur_angles[fi] = best[1]
    rows = evaluate(cur_angles, fi)
    report['fingers'][fi] = {'sign': SIGN[fi], 'extra_deg': best[1].tolist(), 'target_wrap': tgt,
                             'before': [{k: r.get(k) for k in ('wrap_deg', 'inside_mm', 'neighbour_gap_mm', 'back_excess_mm')}
                                        for r in before_rows[fi]],
                             'after': [{k: r.get(k) for k in ('wrap_deg', 'inside_mm', 'neighbour_gap_mm', 'back_excess_mm')}
                                       for r in rows]}
    print(f'finger {fi}: sign {SIGN[fi]} extra {best[1]} target {tgt} -> '
          f"{[(r['wrap_deg'].get(fi), r['inside_mm'], r['neighbour_gap_mm'], r['back_excess_mm']) for r in rows]}",
          flush=True)
final = quats(cur_angles)
gm.over = dict(base_over)
for n, q in final.items():
    gm.over[gm.ni[n]] = {'rotation': q}
report['after_frames'] = [gm.row(c, t) for c, t in frames]
report['rotations'] = {n: [float(x) for x in q] for n, q in final.items() if any(np.abs(cur_angles[i]).sum() > 0
                                                                                  for i in ORDER if n in CH[i])}
report['expect'] = {'rotations': {n: [float(x) for x in q0[n]] for n in report['rotations']}}
if a.socket_shift:
    report['translations'] = {a.prop: (t_sock + shift).tolist()}
    report['expect']['translations'] = {a.prop: t_sock.tolist()}
    report['rest'] = [a.prop]
Path(a.out).write_text(json.dumps(report, indent=1))
print('after', [(r['wrap_deg'], r['back_excess_mm'], r['channel_mm']) for r in report['after_frames']])
print('WROTE', a.out)
