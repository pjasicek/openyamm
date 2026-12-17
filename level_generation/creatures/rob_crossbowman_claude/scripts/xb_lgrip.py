#!/usr/bin/env python3
"""Crossbowman (lane L6b): the left support hand's finger pose, fitted to the tiller's real section.

fist_solve_rob.py closed the left fist round a round virtual handle (radius 1.7 cm); on the octagonal tiller
(xb_crossbow.py: 4.0 x 3.2 cm, corners cut) with the palm under it (xb_roll.py), its fingers stood straight up the far
side. Here each finger chain (index..little: B_L_FingerN, N1, N2; thumb: B_L_Finger0, 01, 02) gets per-joint curl
fractions f between its bind pose (0) and the solved fist (1), up to 2.2, chosen (Nelder-Mead) on a solved support
pose (<sup glb> at --at clip:t, where the hand is locked) so that
- no skin of the finger is within MARGIN of the tiller (the octagon, signed distance), heavily,
- the distal pad touches it (its nearest skin CONTACT_TIP from the surface) and the middle phalanx follows it
  (CONTACT_MID), for the four fingers;
- the thumb lies along the near side (-S): its distal pad CONTACT_TIP from the surface, its tip on the near half.
Writes a copy of the fist json with these local rotations (<out fist.json>); support_hand_rob.py run with it locks
the same hand with the new fingers. Usage: xb_lgrip.py <sup glb> <fist.json> <out fist.json> [--at Standing:1.233]"""
import copy
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import xb_retarget as xr  # noqa: E402

gp = xr.gp
MARGIN, CONTACT_TIP, CONTACT_MID = 0.0012, 0.0015, 0.0035
sup_p, fist_p, out_p = sys.argv[1:4]
clip, t = (sys.argv[sys.argv.index('--at') + 1] if '--at' in sys.argv else 'Standing:1.233').split(':')
cb = json.load(open(HERE / 'work' / 'l6b' / 'crossbow.json'))
A, U, S = (np.array(cb[k]) for k in ('tiller_axis', 'up', 'span'))
C0 = np.array(cb['tiller_c0'])
BACK, FRONT, TH, TW = cb['back'], cb['front'], cb['tiller_h'], cb['tiller_w']
fist = json.load(open(fist_p))
m = gp.Model(gp.Glb(sup_p))
on = xr.names(m)
bow = on.index('Bow')
prim = m.primitives[0]
lead = np.asarray(m.joints)[prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]]
base_local = m.sample(clip, float(t))


def sd(Q):
    """Signed distance (m, approximate outside the faces' regions) of tiller-frame points to the octagon; < 0 inside."""
    ta, tu, ts = Q @ A, Q @ U, Q @ S
    f = (ta + BACK) / (BACK + FRONT)
    hh = np.where(ta < 0, TH, TH * (1.0 - 0.2 * f)) / 2
    ww = TW * (1.15 - 0.25 * f) / 2
    d = np.maximum.reduce([np.abs(tu) - hh, np.abs(ts) - ww,
                           (np.abs(tu) / hh + np.abs(ts) / ww - 1.6) / np.hypot(1 / hh, 1 / ww)])
    return np.where((ta > -BACK) & (ta < FRONT), d, 1.0), ts


def qrel_pow(qa, qb, f):
    rel = xr.qmul(qa * [-1, -1, -1, 1], qb)
    return xr.qmul(qa, xr.qpow(rel, f))


def pose_with(locals_):
    loc = {k: list(v) for k, v in base_local.items()}
    for j, q in locals_.items():
        b = loc[j] if j in loc else list(m.rest[j])
        loc[j] = [b[0], q, b[2]]
    return m.world(loc)


def tiller_pts(world, mask):
    P = m.skinned_positions(world)[0][0][mask]
    return (np.c_[P, np.ones(len(P))] @ np.linalg.inv(world[bow]).T)[:, :3] - C0


result = {}
current = {}
for finger in ['1', '2', '3', '4', '0']:
    names = [f'B_L_Finger{finger}', f'B_L_Finger{finger}1', f'B_L_Finger{finger}2']
    if finger == '0':
        names = ['B_L_Finger0', 'B_L_Finger01', 'B_L_Finger02']
    js = [on.index(n) for n in names]
    q_open = [np.asarray(m.rest[j][1], float) for j in js]
    q_fist = [np.asarray(fist['local_rotations'][n], float) for n in names]
    all_m = np.isin(lead, js)
    tip_m = lead[all_m] == js[2]
    mid_m = lead[all_m] == js[1]

    def make(fs):
        d = dict(current)
        for j, qo, qf, f in zip(js, q_open, q_fist, fs[:3]):
            d[j] = qrel_pow(qo, qf, f)
        if len(fs) > 3:   # the index's root also turns freely (spread and roll, degrees)
            d[js[0]] = xr.qmul(d[js[0]], Rotation.from_rotvec(np.radians(fs[3:6])).as_quat())
        return d

    def cost(fs):
        if np.any(np.asarray(fs[:3]) < 0) or np.any(np.asarray(fs[:3]) > 2.2) or np.any(np.abs(fs[3:]) > 30):
            return 1e6
        Q = tiller_pts(pose_with(make(fs)), all_m)
        d, ts = sd(Q)
        c = 1e7 * float(np.clip(MARGIN - d, 0, None).max()) ** 2
        c += 1e5 * (float(d[tip_m].min()) - CONTACT_TIP) ** 2
        if finger != '0':
            c += 3e4 * (float(d[mid_m].min()) - CONTACT_MID) ** 2
        else:
            c += 1e5 * float(np.clip(ts[tip_m].mean() + 0.005, 0, None)) ** 2   # thumb tip on the near side
        return c + 1e-3 * float(np.sum((np.asarray(fs[:3]) - 1.0) ** 2)) + 1e-4 * float(np.sum(np.asarray(fs[3:]) ** 2))

    best = None
    starts = [[1, 1, 1], [1.3, 1.3, 1.3], [0.8, 1.2, 1.2], [1.2, 1.6, 1.4], [0.6, 0.8, 0.8]]
    if finger == '1':
        starts = [s_ + e for s_ in starts[:3] for e in ([0, 0, 0], [0, 0, 12], [0, 0, -12], [12, 0, 0], [-12, 0, 0])]
    for start in starts:
        r = minimize(cost, np.asarray(start, float), method='Nelder-Mead',
                     options={'xatol': 0.01, 'fatol': 1e-6, 'maxiter': 400})
        if best is None or r.fun < best.fun:
            best = r
    current = make(best.x)
    Q = tiller_pts(pose_with(current), all_m)
    d, ts = sd(Q)
    result[finger] = {'f': np.round(best.x, 2).tolist(), 'min_cm': round(float(d.min()) * 100, 2),
                      'tip_min_cm': round(float(d[tip_m].min()) * 100, 2),
                      'mid_min_cm': round(float(d[mid_m].min()) * 100, 2),
                      'tip_ts_cm': round(float(ts[tip_m].mean()) * 100, 2)}
    print('LGRIP finger', finger, result[finger])
pm = lead == on.index('B_L_Hand')
dp, _ = sd(tiller_pts(pose_with(current), pm))
print('LGRIP palm skin nearest to the tiller', round(float(dp.min()) * 100, 2), 'cm')
out = copy.deepcopy(fist)
for j, q in current.items():
    out['local_rotations'][on[j]] = np.round(q, 6).tolist()
out['lgrip'] = {'at': f'{clip}:{t}', 'fingers': result, 'palm_min_cm': round(float(dp.min()) * 100, 2)}
json.dump(out, open(out_p, 'w'), indent=1)
print('LGRIP written', out_p)
