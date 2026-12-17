"""Wing motion for the Archpriest's own wing chains (Wing_{L,R}{1,2,3}, children of Bip01 Spine3), layered on every clip.
MM9's EBORA wings are bat wings that fold upright in its stand; Maestro's Archpriest keeps her feathered wings spread, breathes
them slowly, and in her attack (xm1003a) lifts them wide, then sweeps them up and forward round her and back.
Per clip a profile of angles (degrees) over normalised time u: W1 raise (tips up), W1 sweep (tips forward), W2 and W3 raise
(outer bends, lagging for follow-through). Rotations are about the donor's rest axes in the Spine3 frame (raise about the
body's front-back axis, sweep about the vertical), mirrored for the R wing; q = q_rest * q(axis in bone frame, angle).
Death: the corpse lies on its back on the wings; the final wing pose is solved on the posed mesh (grid over W1 raise/sweep/
twist and W2 bend) so no wing point is below the floor and the wings lie as flat as possible, then eased in over the fall.
Args: <in glb> <out glb> <report json>"""
import os, sys, json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix
IN, OUT, REP = sys.argv[1:4]
g = Glb(Path(IN)); m = Model(g); doc = g.json
names = [n.get('name') for n in doc['nodes']]; ix = {n: i for i, n in enumerate(names)}
W0 = m.world({})
B2G = lambda v: np.array([v[0], v[2], -v[1]])          # Blender frame -> glTF


def qaxis(axis, deg):
    a = np.radians(deg) / 2; axis = axis / np.linalg.norm(axis)
    return np.array([*(axis * np.sin(a)), np.cos(a)])


def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


AX = {}
for S, sg in (('L', 1), ('R', -1)):
    for k in (1, 2, 3):
        Rw = W0[ix[f'Wing_{S}{k}']][:3, :3]; Rw = Rw / np.linalg.norm(Rw, axis=0)
        raise_b = np.array([0, sg * 1.0, 0]); sweep_b = np.array([0, 0, sg * 1.0]); twist_b = np.array([sg * 1.0, 0, 0])
        AX[(S, k)] = {n: Rw.T @ B2G(v) for n, v in (('raise', raise_b), ('sweep', sweep_b), ('twist', twist_b))}
REST = {n: np.array(doc['nodes'][ix[n]].get('rotation', [0, 0, 0, 1]), float) for n in ix if n and n.startswith('Wing_')}


def local_q(S, k, raise_, sweep=0.0, twist=0.0):
    q = REST[f'Wing_{S}{k}']
    for n, a in (('sweep', sweep), ('raise', raise_), ('twist', twist)):
        if a: q = qmul(q, qaxis(AX[(S, k)][n], a))
    return q / np.linalg.norm(q)


# profiles: list of (u, W1 raise, W1 sweep, W2 raise, W3 raise); loops are sampled as functions of u
def breathe(u, amp, cycles=1, lag=0.12):
    s = lambda p: np.sin(2 * np.pi * (cycles * u - p))
    return np.stack([amp * s(0), 0.4 * amp * s(0.15), 0.8 * amp * s(lag), 1.1 * amp * s(2 * lag)], 1)


KEYED = {
    'AttackRanged': [(0, 0, 0, 0, 0), (0.12, 4, -4, 3, 3), (0.32, 20, -14, 9, 7), (0.45, 16, 8, 0, -4), (0.6, 8, 30, -8, -12),
                     (0.72, 6, 26, -5, -8), (0.9, 2, 8, -1, -2), (1.0, 0, 0, 0, 0)],
    'AttackMelee': [(0, 0, 0, 0, 0), (0.12, 4, -4, 3, 3), (0.32, 20, -14, 9, 7), (0.45, 16, 8, 0, -4), (0.6, 8, 30, -8, -12),
                    (0.72, 6, 26, -5, -8), (0.9, 2, 8, -1, -2), (1.0, 0, 0, 0, 0)],
    'Hit': [(0, 0, 0, 0, 0), (0.08, 9, -6, 6, 10), (0.2, 4, -3, -2, -3), (0.4, -2, 1, -1, 1), (0.65, 0.5, 0, 0, 0), (1.0, 0, 0, 0, 0)],
    'Fidget': [(0, 0, 0, 0, 0), (0.15, 6, -3, 3, 4), (0.35, 14, -9, 6, 8), (0.5, 12, -8, 4, 5), (0.65, 3, 2, -2, -3),
               (0.8, 1, 1, 0, 0), (1.0, 0, 0, 0, 0)],
}
LOOPS = {'Standing': (3.0, 1), 'Walking': (2.5, 2), 'Running': (5.0, 2)}
rep = {}
new = {}
for an in doc['animations']:
    clip = an['name']
    T = np.array(sorted(m.clip_times(clip))); dur = max(T[-1], 1e-6); u = T / dur
    if clip in LOOPS:
        amp, cyc = LOOPS[clip]; P = breathe(u, amp, cyc)
    elif clip in KEYED:
        K = np.array(KEYED[clip], float)
        P = PchipInterpolator(K[:, 0], K[:, 1:], axis=0)(u)
    else:
        P = np.zeros((len(T), 4))
    new[clip] = (T, P, np.zeros(len(T)))
    rep[clip] = {'max_raise': round(float(P[:, 0].max()), 1), 'max_sweep': round(float(P[:, 1].max()), 1)}


# ---- death: the final wing pose on the floor
def set_wings(local, raise_, sweep, twist, bend):
    for S in ('L', 'R'):
        for k, (r, s, t) in ((1, (raise_, sweep, twist)), (2, (bend, 0, 0)), (3, (bend * 0.6, 0, 0))):
            node = ix[f'Wing_{S}{k}']
            tr = local.get(node, [p.copy() for p in m.rest[node]])
            tr[1] = local_q(S, k, r, s, t); local[node] = tr
    return local


PRS = [q for q in m.primitives if q['skinned']]
J = np.concatenate([q['joints'] for q in PRS]); Wt = np.concatenate([q['weights'] for q in PRS])
POS = np.concatenate([q['positions'] for q in PRS])
wing_j = [i for i, j in enumerate(m.joints) if (names[j] or '').startswith('Wing_')]
wv = np.where((np.isin(J, wing_j) * Wt).sum(1) > 0.5)[0]
Td = np.array(sorted(m.clip_times('Death'))); tend = Td[-1]
base = m.sample('Death', tend)


def wing_points(params):
    loc = set_wings({k: [p.copy() for p in v] for k, v in base.items()}, *params)
    Wd = m.world(loc)
    pal = Wd[m.joints] @ m.inverse_binds
    pos = POS[wv]; h = np.c_[pos, np.ones(len(pos))]
    bl = np.einsum('vk,vkij->vij', Wt[wv], pal[J[wv]])
    return np.einsum('vij,vj->vi', bl, h)[:, :3]


best = None
body_low = None
Wd0 = m.world(base); allp = np.concatenate([p for p, _ in m.skinned_positions(Wd0)])
nonw = np.setdiff1d(np.arange(len(allp)), wv)
body_low = float(allp[nonw, 1].min())
floor = body_low                                # the corpse's own lowest point is its floor (floor_fix grounds it later)
for r in (range(-40, 91, 10) if not os.environ.get("WING_DEATH") else []):
    for s in range(-50, 51, 10):
        for tw in range(-40, 41, 20):
            for bd in (-30, -20, -10, 0, 10, 20):
                p = wing_points((r, s, tw, bd))
                y = p[:, 1] - floor
                cost = 50 * np.clip(-y, 0, None).sum() / len(y) + 4 * max(0.0, -float(y.min())) + np.mean(np.abs(y))
                if best is None or cost < best[0]: best = (cost, (r, s, tw, bd), float(y.min()), float(y.mean()))
# WING_DEATH=r,s,tw,bd pins the solve (2026-12-12 neck fix: the raised head moved the corpse's lowest point, the solve
# then laid the left wing over the left hand in Dead; v12's solve 18,30,5,-6 keeps the hand clear)
pin = os.environ.get('WING_DEATH')
if pin:
    pp = tuple(float(v) for v in pin.split(','))
    y = wing_points(pp)[:, 1] - floor
    best = (0.0, pp, float(y.min()), float(y.mean()))
c0 = best[1]
for r in (np.arange(c0[0] - 8, c0[0] + 9, 4) if not pin else []):
    for s in np.arange(c0[1] - 8, c0[1] + 9, 4):
        for tw in np.arange(c0[2] - 15, c0[2] + 16, 5):
            for bd in np.arange(c0[3] - 6, c0[3] + 7, 3):
                p = wing_points((r, s, tw, bd)); y = p[:, 1] - floor
                cost = 50 * np.clip(-y, 0, None).sum() / len(y) + 4 * max(0.0, -float(y.min())) + np.mean(np.abs(y))
                if cost < best[0]: best = (cost, (float(r), float(s), float(tw), float(bd)), float(y.min()), float(y.mean()))
p0 = wing_points((0, 0, 0, 0)); y0 = p0[:, 1] - floor
rep['death_solve'] = dict(params_raise_sweep_twist_bend=best[1], wing_min_above_floor=round(best[2], 4), wing_mean=round(best[3], 4),
                          before_min=round(float(y0.min()), 4), before_mean=round(float(y0.mean()), 4), body_low=round(body_low, 4))
print('DEATH', rep['death_solve'])
r, s, tw, bd = best[1]
u = Td / tend; e = np.clip((u - 0.25) / 0.6, 0, 1); e = e * e * (3 - 2 * e)
P = np.stack([r * e, s * e, bd * e, bd * 0.6 * e], 1)
new['Death'] = (Td, P, tw * e)
Tdead = np.array(sorted(m.clip_times('Dead')))
new['Dead'] = (Tdead, np.tile(P[-1], (len(Tdead), 1)), np.full(len(Tdead), tw))
for an in doc['animations']:
    clip = an['name']
    T, P, TW = new[clip]
    tacc = None
    for S in ('L', 'R'):
        for k in (1, 2, 3):
            node = ix[f'Wing_{S}{k}']
            if k == 1: Q = [local_q(S, 1, P[i, 0], P[i, 1], TW[i]) for i in range(len(T))]
            else: Q = [local_q(S, k, P[i, k], 0, 0) for i in range(len(T))]
            Q = np.array(Q, np.float32)
            ch = [c for c in an['channels'] if c['target']['node'] == node and c['target']['path'] == 'rotation']
            if ch:
                smp = an['samplers'][ch[0]['sampler']]
                tin = g.accessor(smp['input'])[:, 0]
                if len(tin) == len(T) and np.allclose(tin, T):
                    smp['output'] = g.append_accessor(Q, 'VEC4'); continue
                an['channels'] = [c for c in an['channels'] if c is not ch[0]]
            if tacc is None:
                tacc = g.append_accessor(T.astype(np.float32)[:, None], 'SCALAR')
                doc['accessors'][tacc]['min'] = [float(T.min())]; doc['accessors'][tacc]['max'] = [float(T.max())]
            an['samplers'].append(dict(input=tacc, output=g.append_accessor(Q, 'VEC4'), interpolation='LINEAR'))
            an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=node, path='rotation')))
g.write(Path(OUT))
json.dump(rep, open(REP, 'w'), indent=1)
print('WINGS', json.dumps({k: v for k, v in rep.items() if k != 'death_solve'}))
