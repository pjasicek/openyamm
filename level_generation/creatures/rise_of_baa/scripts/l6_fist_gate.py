#!/usr/bin/env python3
"""Lane L6 (servant grip): seat a held shaft on grip_audit_gate.py's palm channel and close the fist round it by the
gate's own measures (l6_audit_measure.py), at one reference frame (Standing 0 s). For a hand whose finger keys are
constant in every clip and whose prop rides rigid on a hand socket, one frame holds for every clip.

1. Seat: the socket's translation (parent = the hand) moves the handle axis across itself toward the gate's channel
   point C, by --seat-fraction of the offset (default 1 = onto C), then back palmar in 1 mm steps until the hand-bone
   skin (palm) within the palm width clears the handle cylinder by --palm-clear cm. Iterated 3 times (C and the
   handle slab move a little with the seat).
2. Fingers, index to little: three turns (knuckle, middle, distal joint) about lines parallel to the handle axis
   through the joints, the two outer ones the same sign (a curl), the tip at most 10 deg past the middle. Feasible:
   the finger's whole skin (samples, not only the gate's band) no deeper in the handle cylinder than --max-sink cm, and
   at least --min-gap cm from the fingers solved before it. Best: the gate's wrap up to --wrap-cap, then the gate's gap
   (skin to the handle surface, in its band), then the least turn. Grid --step deg (knuckle range --mcp-range,
   outer joints 0..--flex-max), then a pattern search down to 1.25 deg.
3. Thumb (--solve-thumb): the same search on its three joints, best = the smallest of its gap to the handle and to
   the index/middle skin, then the least turn, feasible as a finger and clear of the index and middle by --min-gap.
Writes a fix JSON (l6_grip_apply.py): finger rotations, the socket translation (rest included) and their expected
pre-fix values, plus a "report" with the gate row before and after.
Usage: l6_fist_gate.py <body glb> <side> <prop glb> <socket> <out json> [--clip Standing] [--seat-fraction 1]
       [--palm-clear 0.1] [--mcp-range=-30,40] [--flex-max 100] [--step 10] [--max-sink 0.3] [--min-gap 0.1]
       [--wrap-cap 150] [--solve-thumb]"""
import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from l6_audit_measure import AuditMeasure, LONG, brief  # noqa: E402
from glb_pose import matrix_quaternion  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('side')
ap.add_argument('prop')
ap.add_argument('socket')
ap.add_argument('out')
ap.add_argument('--clip', default='Standing')
ap.add_argument('--seat-fraction', type=float, default=1.0)
ap.add_argument('--palm-clear', type=float, default=0.1)
ap.add_argument('--mcp-range', default='-30,40')
ap.add_argument('--flex-max', type=float, default=100.0)
ap.add_argument('--step', type=float, default=10.0)
ap.add_argument('--max-sink', type=float, default=0.3)
ap.add_argument('--min-gap', type=float, default=0.1)
ap.add_argument('--wrap-cap', type=float, default=150.0)
ap.add_argument('--solve-thumb', action='store_true')
a = ap.parse_args()
am = AuditMeasure(a.body, a.side, a.prop, a.socket)
m = am.m
ni, names = am.ni, am.names
sock = ni[a.socket]
hand = am.hand
loc = m.sample(a.clip, 0.0)
st = loc.setdefault(sock, [x.copy() for x in m.rest[sock]])
sock_t0 = np.array(st[0], float).copy()


def world():
    return m.world(loc)


W = world()
r_before = am.frame(W)
print('BEFORE', brief(r_before), flush=True)
report = {'before': {k: v for k, v in r_before.items() if k not in ('Q', 'C', 'u', 'c', 'n', 'h', 'a', 'kn', 'R')}}

# 1. seat
palm_mask = am.grp == 'palm'
for it in range(3):
    W = world()
    r = am.frame(W)
    d = r['C'] - r['c']
    d = d - r['u'] * (d @ r['u'])
    Hr = W[hand][:3, :3]
    target = st[0] + np.linalg.solve(Hr, d * a.seat_fraction)
    n_loc = np.linalg.solve(Hr, r['n'])
    for back in np.arange(0.0, 0.03, 0.001):
        st[0] = target + n_loc * back
        Wt = world()
        rt = am.frame(Wt)
        Xs = am.samples(am.skin(Wt))
        sx = (Xs - rt['c']) @ rt['u']
        rx = np.linalg.norm((Xs - rt['c']) - np.outer(sx, rt['u']), axis=1)
        band = palm_mask & (np.abs(sx - rt['sc']) <= rt['span'] / 2)
        clear = float((rx[band] - rt['R']).min()) * 100 if band.any() else 9.0
        if clear >= a.palm_clear:
            break
    print(f'seat pass {it}: socket shift {((st[0] - sock_t0) * 100).round(2).tolist()} cm (hand-local), palm clear '
          f'{clear:.2f} cm, palmar back-off {back * 100:.1f} cm', flush=True)
W = world()
r = am.frame(W)
print('SEATED', brief(r), flush=True)
c, u, R, Q = r['c'], r['u'], r['R'], r['Q']
qtree = cKDTree(Q)
sc, span = r['sc'], r['span']
n_ = r['n']
e0 = -n_ - u * (-n_ @ u)
e0 /= np.linalg.norm(e0)
e1 = np.cross(u, e0)
W0 = W.copy()
X0 = am.skin(W0)
report['seat'] = {'socket_shift_cm': ((st[0] - sock_t0) * 100).round(3).tolist(), 'palm_clear_cm': round(clear, 2)}


def rotm(axis, deg):
    th = np.radians(deg)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


def subtree(j):
    out, stk = [], [j]
    while stk:
        x = stk.pop()
        out.append(x)
        stk.extend(am.nodes[x].get('children', []))
    return out


solved = {}            # finger -> extra world transforms (4x4 per node in its subtree)


def pose_chain(f, angs, base):
    """World matrices with chain f turned by angs (deg) about lines parallel to u through its joints."""
    Wn = base.copy()
    ch = am.chains[f]
    for k, j in enumerate(ch):
        if abs(angs[k]) < 1e-9:
            continue
        piv = Wn[j][:3, 3].copy()
        T = np.eye(4)
        T[:3, :3] = rotm(u, angs[k])
        T[:3, 3] = piv - T[:3, :3] @ piv
        for x in subtree(j):
            Wn[x] = T @ Wn[x]
    return Wn


def eval_digit(f, angs, base, others):
    Wn = pose_chain(f, angs, base)
    X = am.skin(Wn)
    Xs = am.samples(X)
    k = am.fing[f]
    P = Xs[k]
    sx = (P - c) @ u
    rx = np.linalg.norm((P - c) - np.outer(sx, u), axis=1)
    sink = max(0.0, float((R - rx).max())) * 100
    on = np.abs(sx - sc) <= span / 2 + 0.02
    gap = float(qtree.query(P[on])[0].min()) * 100 if on.any() else 99.0
    sep = 99.0
    if others is not None and len(others):
        sep = float(cKDTree(others).query(P)[0].min()) * 100
    wrap = am.wrap(Wn, f, c, u, e0, e1) if f != 'thumb' else 0
    to_f = 99.0
    if f == 'thumb':
        oth = am.fing['index'] | am.fing['middle']
        to_f = float(cKDTree(Xs[oth]).query(P)[0].min()) * 100
    return {'W': Wn, 'sink': sink, 'gap': gap, 'sep': sep, 'wrap': wrap, 'to_f': to_f, 'P': P}


mlo, mhi = (float(x) for x in a.mcp_range.split(','))
base = W0.copy()
others = []
digits = list(LONG) + (['thumb'] if a.solve_thumb else [])
for f in digits:
    if f not in am.chains:
        continue
    oth = np.vstack(others) if others else None

    def key_of(ev, angs):
        if ev['sink'] > a.max_sink or ev['sep'] < a.min_gap:
            return None
        if f == 'thumb':
            return (-round(min(ev['gap'], ev['to_f']), 2), -sum(abs(x) for x in angs))
        return (min(ev['wrap'], a.wrap_cap) // 5, -round(ev['gap'], 2), -sum(abs(x) for x in angs))

    ev0 = eval_digit(f, [0, 0, 0], base, oth)
    best = None
    k0 = key_of(ev0, [0, 0, 0])
    if k0 is not None:
        best = (k0, [0.0, 0.0, 0.0], ev0)
    mgrid = np.arange(mlo, mhi + 1e-9, a.step / 2)
    for sgn in (1.0, -1.0):
        g2 = np.arange(0.0, a.flex_max + 1e-9, a.step) * sgn
        for angs in itertools.product(mgrid, g2, g2):
            if abs(angs[2]) > abs(angs[1]) + 10:
                continue
            ev = eval_digit(f, list(angs), base, oth)
            kk = key_of(ev, angs)
            if kk is not None and (best is None or kk > best[0]):
                best = (kk, list(angs), ev)
    if best is None:
        print(f'{f}: no feasible pose; left as it is', flush=True)
        others.append(ev0['P'])
        report.setdefault('digits', {})[f] = 'no feasible pose'
        continue
    step = a.step / 2
    while step >= 1.25:
        improved = True
        while improved:
            improved = False
            for k in range(3):
                for dl in (-step, step):
                    angs = list(best[1])
                    angs[k] += dl
                    if k == 0 and not mlo - 10 <= angs[0] <= mhi + 10:
                        continue
                    if angs[1] * angs[2] < 0 or abs(angs[2]) > abs(angs[1]) + 10:
                        continue
                    ev = eval_digit(f, angs, base, oth)
                    kk = key_of(ev, angs)
                    if kk is not None and kk > best[0]:
                        best = (kk, angs, ev)
                        improved = True
        step /= 2
    ev = best[2]
    base = ev['W']
    others.append(ev['P'])
    rep = {'turn_deg': [round(x, 2) for x in best[1]], 'wrap': ev['wrap'], 'gap_cm': round(ev['gap'], 2),
           'sink_cm': round(ev['sink'], 2), 'sep_cm': round(ev['sep'], 2), 'to_fingers_cm': round(ev['to_f'], 2)}
    report.setdefault('digits', {})[f] = rep
    print(f, rep, flush=True)

r_after = am.frame(base)
print('AFTER', brief(r_after), flush=True)
report['after'] = {k: v for k, v in r_after.items() if k not in ('Q', 'C', 'u', 'c', 'n', 'h', 'a', 'kn', 'R')}

# local rotations of the changed joints (each joint's world relative to its parent's world)
fix = {'about': 'l6_fist_gate.py: staff seated on grip_audit_gate.py\'s palm channel, fist closed by its measures',
       'rotations': {}, 'translations': {}, 'rest': [], 'expect': {'rotations': {}, 'translations': {}},
       'report': report}
for f in digits:
    for j in am.chains.get(f, []):
        par = m.parent[j]
        Ml = np.linalg.inv(base[par]) @ base[j]
        Rl = Ml[:3, :3] / np.linalg.norm(Ml[:3, :3], axis=0)
        q = matrix_quaternion(np.pad(Rl, ((0, 1), (0, 1))) + np.diag([0, 0, 0, 1.0]))
        q0 = np.asarray(loc.get(j, m.rest[j])[1], float)
        if q @ q0 < 0:
            q = -q
        if np.abs(q - q0).max() < 1e-6:
            continue
        fix['rotations'][names[j]] = q.tolist()
        fix['expect']['rotations'][names[j]] = q0.tolist()
        fix['rest'].append(names[j])
if np.abs(st[0] - sock_t0).max() > 1e-7:
    fix['translations'][a.socket] = np.asarray(st[0], float).tolist()
    fix['expect']['translations'][a.socket] = sock_t0.tolist()
    fix['rest'].append(a.socket)
Path(a.out).write_text(json.dumps(fix, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)) + '\n')
print('WROTE', a.out)
