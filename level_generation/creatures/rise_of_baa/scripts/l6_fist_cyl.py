#!/usr/bin/env python3
"""Lane L6 (servant grip): close a fist round a round shaft (a staff), judged against the shaft as a CYLINDER (a
skin vertex is inside when its distance to the shaft's centre line is under the shaft radius: robust where a
nearest-surface-normal test reads a finger pushed right through a thin shaft as outside).

Works on a body GLB whose finger joints lie in the mesh fingers (l6_finger_fit.py) and whose prop hangs rigid on a
socket under the hand. Reference frame: --clip at t 0 (the finger keys are one constant pose relative to the hand and
the prop is rigid on the hand, so one frame serves every clip).
  1. The socket's translation moves by --shift (hand-local m) first; --place then seats the shaft: the offset
     perpendicular to its axis (2 mm grid, +-4 cm) where no hand or thumb skin is inside it (fingers 1-4 are solved
     round it next), with the most
     wrap of fingers 1-4 as they are (sum), then nearest the palm skin (--place-nearest: the clear seat nearest
     the --shift seat).
  2. Shaft: the prop's surface (triangles sampled on a barycentric grid) within --span m of the hand along its
     principal axis; centre line by PCA, radius = the --radius-pct percentile of the samples' distance to it, and a
     radius profile along the axis (2.5 mm slices, the largest radius of a slice and its neighbours: bands and rings
     are thicker) that the inside tests use.
  3. Each finger (index, middle, ring, little in turn): its three joints turn about lines parallel to the shaft axis
     through each joint (cumulative, as a finger flexes round a handle). Grid (--step deg) then refinement (1.25 deg)
     over --flex-range deg per joint. Feasible: no skin of that finger inside the cylinder (deeper than --max-inside
     mm) and none within --min-gap mm of the finger solved before it (its skin vertices). Among feasible poses: the
     highest wrap (as grip_sheet.py: 360 - the largest angular gap round the axis of the finger's skin within 3.5 cm
     of it), then the closest contact (the finger's nearest skin to the surface), then the smallest total turn.
  4. The thumb: if any of its skin is inside, its two outer joints open (same search, smallest turn that clears).
Writes <out json>, a fix for l6_grip_apply.py: the finger joints' local rotations (absolute, every clip, and their
rest), the socket's translation (keys and rest), with the pre-fix values as "expect"; and a report.
Usage: l6_fist_cyl.py <body glb> <prop glb> <side L|R> <socket> <out json> [--shift dx,dy,dz] [--place] [--clip Standing]
       [--span 0.12] [--radius-pct 90] [--step 10] [--flex-range=-40,100] [--max-inside 0.3] [--min-gap 1.0]"""
import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('side')
ap.add_argument('socket')
ap.add_argument('out')
ap.add_argument('--shift', default='0,0,0')
ap.add_argument('--clip', default='Standing')
ap.add_argument('--span', type=float, default=0.12)
ap.add_argument('--radius-pct', type=float, default=90.0)
ap.add_argument('--step', type=float, default=10.0)
ap.add_argument('--flex-range', default='-40,100')
ap.add_argument('--max-inside', type=float, default=0.3)
ap.add_argument('--min-gap', type=float, default=1.0)
ap.add_argument('--place', action='store_true')
ap.add_argument('--place-nearest', action='store_true', help='--place: the clear seat nearest the --shift seat')
ap.add_argument('--place-corner', action='store_true', help='--place: the seat clearing the hand, thumb and proximal phalanges that is nearest both the palm and the proximal phalanges (the corner of a bent hand)')
ap.add_argument('--place-clear-prox', action='store_true', help='--place: the seat must clear the proximal phalanges too')
ap.add_argument('--place-ignore-thumb', action='store_true', help='--place: the seat need not clear the thumb')
ap.add_argument('--solve-thumb', action='store_true', help='the thumb is solved like a finger after them (root range --thumb-range), off the index by --min-gap')
ap.add_argument('--thumb-range', default='-60,60')
ap.add_argument('--curl-sign', action='store_true', help='the two outer joints turn the same way (a curl), the tip at most 10 deg more than the middle')
ap.add_argument('--mcp-range', default='', help='deg lo,hi: the knuckle (first joint) turn range, default --flex-range')
a = ap.parse_args()
s = a.side
g = Glb(a.body)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
hand = f'B_{s}_Hand'
shift = np.array([float(x) for x in a.shift.split(',')])

# reference pose with the socket shifted
loc = m.sample(a.clip, 0.0)
sock = ni[a.socket]
t0 = loc.setdefault(sock, [x.copy() for x in m.rest[sock]])
sock_t_before = t0[0].copy()
t0[0] = t0[0] + shift
W = m.world(loc)
skin = m.skinned_positions(W)
pr = next(k for k, p in enumerate(m.primitives) if p['skinned'])
P = skin[pr][0]
J = m.primitives[pr]['joints']
Wt = m.primitives[pr]['weights']
palette = W[m.joints] @ m.inverse_binds

# shaft cylinder
pg = Glb(a.prop)
n8 = 8
bary = np.array([(i / n8, j / n8, 1 - (i + j) / n8) for i in range(n8 + 1) for j in range(n8 + 1 - i)])
samples = []
for prim in pg.json['meshes'][pg.json['nodes'][0].get('mesh', 0)]['primitives']:
    pv = pg.accessor(prim['attributes']['POSITION']).astype(float)
    tri = pg.accessor(prim['indices']).astype(int).reshape(-1, 3)
    samples.append((pv[tri][:, None, :, :] * bary[None, :, :, None]).sum(2).reshape(-1, 3))
Sm = W[sock]
Q = np.concatenate(samples) @ Sm[:3, :3].T + Sm[:3, 3]
fing_ids = {f: [jn.index(n) for n in jn if n.startswith(f'B_{s}_Finger{f}')] for f in range(5)}
hand_ids = [jn.index(hand)] + sum(fing_ids.values(), [])
dom = J[np.arange(len(P)), Wt.argmax(1)]
fist_c = P[np.isin(dom, hand_ids)].mean(0)
u0 = Sm[:3, :3] @ np.array([0, 1.0, 0])
u0 /= np.linalg.norm(u0)
near = Q[np.abs((Q - fist_c) @ u0) < a.span]
cen = near.mean(0)
u = np.linalg.svd(near - cen)[2][0]
rad_all = np.linalg.norm((near - cen) - np.outer((near - cen) @ u, u), axis=1)
R = float(np.percentile(rad_all, a.radius_pct))
# the shaft's radius profile along its axis (2.5 mm slices, the largest sample radius in a slice and its neighbours):
# bands and rings near the hand are thicker than the shaft
_al = (near - cen) @ u
_b0, _bw = _al.min(), 0.0025
_nb = int((_al.max() - _b0) / _bw) + 1
_prof = np.zeros(_nb)
np.maximum.at(_prof, ((_al - _b0) / _bw).astype(int), rad_all)
for _k in range(_nb):
    if _prof[_k] == 0:
        _prof[_k] = R
PROF = np.array([_prof[max(k - 1, 0):k + 2].max() for k in range(_nb)])


def r_at(X):
    """The shaft radius level with each point (its slice of the profile; R beyond the sampled span)."""
    k = np.floor(((X - cen) @ u - _b0) / _bw).astype(int)
    ok = (k >= 0) & (k < _nb)
    out = np.full(len(X), R)
    out[ok] = PROF[k[ok]]
    return out


print(f'radius profile near the hand: {PROF.min() * 100:.2f}..{PROF.max() * 100:.2f} cm', flush=True)
print(f'shaft radius {R * 100:.2f} cm (pct {a.radius_pct}), axis {u.round(3)}; samples near the hand {len(near)}')


if a.place:
    # seat the shaft: offsets o perpendicular to the axis (2 mm grid, +-4 cm) where no hand, finger or thumb skin is
    # inside the cylinder (the fingers as they are); the one whose fingers 1-4 wrap the most (sum), then the one
    # nearest the palm skin (--place-nearest: the clear seat nearest the --shift seat, then nearest the palm skin).
    hv = np.flatnonzero(np.isin(dom, hand_ids))
    V = P[hv] - cen
    V = V - np.outer(V @ u, u)
    b1 = np.cross(u, [1.0, 0, 0] if abs(u[0]) < 0.9 else [0, 1.0, 0])
    b1 /= np.linalg.norm(b1)
    b2 = np.cross(u, b1)
    V2 = np.c_[V @ b1, V @ b2]
    RV = r_at(P[hv])                     # the shaft radius level with each skin vertex
    fsel = {f: np.isin(dom[hv], fing_ids[f]) for f in (1, 2, 3, 4)}
    palm_sel = dom[hv] == jn.index(hand)
    # the seat must clear the skin that cannot move out of the way: the hand's and the thumb's (fingers 1-4 are
    # solved round the shaft afterwards, opening where they are in it)
    rigid = ~np.isin(dom[hv], sum([fing_ids[f] for f in (1, 2, 3, 4)], []))
    prox_ids = [jn.index(f'B_{s}_Finger{f}') for f in (1, 2, 3, 4)]
    prox_sel = np.isin(dom[hv], prox_ids)
    if a.place_corner or a.place_clear_prox:
        rigid = rigid | prox_sel     # the corner seat also clears the proximal phalanges (the MCP stays nearly put)
    if a.place_ignore_thumb:
        rigid = rigid & ~np.isin(dom[hv], fing_ids[0])     # the thumb is solved round the shaft too (--solve-thumb)
    best = None
    for ox in np.arange(-0.04, 0.0401, 0.002):
        for oy in np.arange(-0.04, 0.0401, 0.002):
            d2 = V2 - [ox, oy]
            r = np.linalg.norm(d2, axis=1)
            if (RV[rigid] - r[rigid]).max() * 1000 > a.max_inside:
                continue
            tot = 0
            for f in (1, 2, 3, 4):
                sel = fsel[f] & (r < 0.035)
                if sel.any():
                    ang = np.sort(np.degrees(np.arctan2(d2[sel, 1], d2[sel, 0])) % 360)
                    tot += 360 - np.diff(np.r_[ang, ang[0] + 360]).max()
            pc = float((r - RV)[palm_sel].min()) if palm_sel.any() else 1.0
            if a.place_corner:
                xc = float((r - RV)[prox_sel].min())
                key = (-round((pc + xc) * 1000, 1), -round(float(np.hypot(ox, oy)) * 1000))
            elif a.place_nearest:
                key = (-round(float(np.hypot(ox, oy)) * 1000), -round(pc * 1000, 1))
            else:
                key = (round(tot), -round(pc * 1000, 1))
            if best is None or key > best[0]:
                best = (key, np.array([ox, oy]))
    if best is None:
        raise SystemExit('no seat clears the skin')
    o = best[1][0] * b1 + best[1][1] * b2
    Hr = W[ni[hand]][:3, :3]
    add = np.linalg.inv(Hr) @ o
    shift = shift + add
    cen = cen + o
    report_place = {'offset_world_cm': (o * 100).round(2).tolist(), 'wrap_sum_at_rest': best[0][0],
                    'palm_clearance_mm': -best[0][1], 'shift_hand_local_m': shift.tolist()}
    print('PLACE', report_place, flush=True)
else:
    report_place = None


def radial(X):
    v = X - cen
    return np.linalg.norm(v - np.outer(v @ u, u), axis=1)


def rotm(axis, deg):
    th = np.radians(deg)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


e1 = np.cross(u, np.array([1.0, 0, 0]) if abs(u[0]) < 0.9 else np.array([0, 1.0, 0]))
e1 /= np.linalg.norm(e1)
e2 = np.cross(u, e1)


def wrap(X):
    v = X - cen
    v = v - np.outer(v @ u, u)
    r = np.linalg.norm(v, axis=1)
    v = v[r < 0.035]
    if len(v) == 0:
        return 0
    ang = np.sort(np.degrees(np.arctan2(v @ e2, v @ e1)) % 360)
    gaps = np.diff(np.r_[ang, ang[0] + 360])
    return int(round(360 - gaps.max()))


thumb = [f'B_{s}_Finger0'] + [n for n in (f'B_{s}_Finger01', f'B_{s}_Finger0.001') if n in ni][:1] + \
    [n for n in (f'B_{s}_Finger02', f'B_{s}_Finger0.002') if n in ni][:1]
chains = {0: thumb}
for f in (1, 2, 3, 4):
    chains[f] = [f'B_{s}_Finger{f}', f'B_{s}_Finger{f}1', f'B_{s}_Finger{f}2']


def chain_verts(f):
    ids = [jn.index(n) for n in chains[f]]
    return np.flatnonzero(np.isin(J, ids).any(1) & (np.where(np.isin(J, ids), Wt, 0).sum(1) > 0.05))


def pose(f, angles, first=0):
    """Posed positions of chain f's vertices and its new joint world matrices for extra turns `angles` (deg) on the
    chain joints from index `first` on."""
    names_ = chains[f]
    newW = {}
    acc = np.eye(4)
    for k, n in enumerate(names_):
        j = ni[n]
        Mold = W[j]
        piv = (acc @ np.r_[Mold[:3, 3], 1])[:3]
        if k >= first:
            Rt = rotm(u, angles[k - first])
            T = np.eye(4)
            T[:3, :3] = Rt
            T[:3, 3] = piv - Rt @ piv
            acc = T @ acc
        newW[n] = acc @ Mold
    vid = chain_verts(f)
    delta = {jn.index(n): newW[n] @ np.linalg.inv(W[ni[n]]) for n in names_}
    X = np.zeros((len(vid), 3))
    for k, v in enumerate(vid):
        Mv = np.zeros((4, 4))
        for jj, ww in zip(J[v], Wt[v]):
            if ww > 0:
                Mv += ww * (delta[jj] @ palette[jj] if jj in delta else palette[jj])
        X[k] = (Mv @ np.r_[m.primitives[pr]['positions'][v], 1])[:3]
    return X, newW, vid


lo, hi = (float(x) for x in a.flex_range.split(","))
mlo, mhi = (float(x) for x in a.mcp_range.split(",")) if a.mcp_range else (lo, hi)
report = {'radius_cm': round(R * 100, 2), 'shift_hand_local_m': shift.tolist(), 'place': report_place, 'fingers': {}}
solved_X = {}
newWorld = {}
for f in (1, 2, 3, 4) + ((0,) if a.solve_thumb else ()):
    X0, _, vid = pose(f, [0, 0, 0])
    prev = solved_X.get(f - 1) if f else solved_X.get(1)       # the thumb keeps off the index
    flo, fhi = (float(x) for x in a.thumb_range.split(',')) if f == 0 else (mlo, mhi)

    def score(ang):
        X, nw, _ = pose(f, ang)
        r = radial(X)
        Rx = r_at(X)
        inside = max(0.0, float((Rx - r).max()))
        gapn = 1e9 if prev is None else float(np.min(np.linalg.norm(X[:, None] - prev[None], axis=2)))
        feas = inside * 1000 <= a.max_inside and gapn * 1000 >= a.min_gap
        contact = float(np.sort(r - Rx)[:6].mean())
        return feas, wrap(X), contact, sum(abs(x) for x in ang), inside, gapn

    best = None
    grid = np.arange(lo, hi + 1e-9, a.step)
    mgrid = np.arange(flo, fhi + 1e-9, a.step / 2)
    if a.curl_sign:
        # the two outer joints curl one way (the finger's own curl sign), up to --flex-range's hi; tip <= middle + 10
        cands = []
        for sg in (-1.0, 1.0):
            g2 = np.arange(0.0, hi + 1e-9, a.step) * sg
            cands += [c for c in itertools.product(mgrid, g2, g2) if abs(c[2]) <= abs(c[1]) + 10]
    else:
        cands = list(itertools.product(mgrid, grid, grid))
    for ang in cands:
        sc = score(list(ang))
        if not sc[0]:
            continue
        key = (sc[1], -round(sc[2] * 1000, 1), -sc[3])
        if best is None or key > best[0]:
            best = (key, list(ang), sc)
    if best is None:
        print(f'finger {f}: no feasible pose; kept as it is')
        report['fingers'][f] = 'no feasible pose'
        solved_X[f] = X0
        continue
    step = a.step / 2
    while step >= 1.25:
        improved = True
        while improved:
            improved = False
            for k in range(3):
                for dlt in (-step, step):
                    ang = list(best[1])
                    ang[k] += dlt
                    if not ((flo <= ang[k] <= fhi) if k == 0 else (lo - 20 <= ang[k] <= hi + 20)):
                        continue
                    if a.curl_sign and (ang[1] * ang[2] < 0 or abs(ang[2]) > abs(ang[1]) + 10):
                        continue
                    sc = score(ang)
                    if not sc[0]:
                        continue
                    key = (sc[1], -round(sc[2] * 1000, 1), -sc[3])
                    if key > best[0]:
                        best = (key, ang, sc)
                        improved = True
        step /= 2
    X, nw, _ = pose(f, best[1])
    solved_X[f] = X
    newWorld.update(nw)
    w0 = wrap(X0)
    report['fingers'][f] = {'turn_deg': [round(x, 2) for x in best[1]], 'wrap_before': w0, 'wrap': best[2][1],
                            'contact_mm': round(best[2][2] * 1000, 2), 'inside_mm': round(best[2][4] * 1000, 2),
                            'gap_to_previous_mm': None if best[2][5] > 1e8 else round(best[2][5] * 1000, 2)}
    print('finger', f, report['fingers'][f], flush=True)

# thumb: open its outer joints if inside
Xt, _, _ = pose(0, [0, 0, 0])
ins_t = float((r_at(Xt) - radial(Xt)).max())
report['thumb_inside_before_mm'] = round(max(ins_t, 0) * 1000, 2)
if ins_t * 1000 > a.max_inside and not a.solve_thumb:
    best = None
    for a1, a2 in itertools.product(np.arange(-60, 61, 5.0), repeat=2):
        X, nw, _ = pose(0, [a1, a2], first=1)
        if float((r_at(X) - radial(X)).max()) * 1000 <= a.max_inside:
            c = abs(a1) + abs(a2)
            if best is None or c < best[0]:
                best = (c, [a1, a2], nw)
    if best:
        newWorld.update({k: v for k, v in best[2].items() if k != thumb[0]})
        report['thumb_turn_deg'] = best[1]
    else:
        report['thumb_turn_deg'] = 'no clearing pose'
print('thumb', report['thumb_inside_before_mm'], report.get('thumb_turn_deg'))

# local rotations of the changed joints
fix = {'about': 'l6_fist_cyl.py: fingers closed round the staff (cylinder test) and the staff seated in the palm',
       'rotations': {}, 'translations': {}, 'rest': [], 'expect': {'rotations': {}, 'translations': {}},
       'report': report}
for n, Mw in newWorld.items():
    par = m.parent[ni[n]]
    Pw = newWorld.get(names[par], W[par])
    Ml = np.linalg.inv(Pw) @ Mw
    Rl = Ml[:3, :3] / np.linalg.norm(Ml[:3, :3], axis=0)
    q = matrix_quaternion(np.pad(Rl, ((0, 1), (0, 1))) + np.diag([0, 0, 0, 1.0]))
    q0 = loc.get(ni[n], m.rest[ni[n]])[1]
    if q @ q0 < 0:
        q = -q
    if np.abs(q - q0).max() < 1e-6:
        continue
    fix['rotations'][n] = q.tolist()
    fix['expect']['rotations'][n] = q0.tolist()
    fix['rest'].append(n)
if np.abs(shift).max() > 0:
    fix['translations'][a.socket] = (sock_t_before + shift).tolist()
    fix['expect']['translations'][a.socket] = sock_t_before.tolist()
    fix['rest'].append(a.socket)
Path(a.out).write_text(json.dumps(fix, indent=1) + '\n')
print('WROTE', a.out)
