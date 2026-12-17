#!/usr/bin/env python3
"""Crossbowman (lane L6b): the left (support) index finger out of the tiller.

support_hand_rob.py locks the solved left fist under the tiller in every holding clip; its index, splayed forward,
ran 1.4 cm into the tiller's side (xb_handclear.py; the grip gate's round-shaft model misses it). The hand is locked
to the crossbow, so one constant local offset per index joint fixes every clip: searched here (Nelder-Mead over the
axis-angle offsets of B_L_Finger1 and B_L_Finger11, B_L_Finger12 taking Finger11's) on the frames where xb_handclear
found the deepest point, scoring the deepest left-hand skin point inside the tiller's octagon section grown by MARGIN,
plus a small cost on the offset angles and, for index..ring, a cost below MIN_WRAP deg of wrap round the tiller
(the grip gate's measure: the first fit opened the index to 92 deg). Then every clip's index keys get r * offset.

Usage: xb_indexfix.py <in glb> <out glb> [--finger 1] [--frames Standing:1.233,Attack:0.933,Death:0.033]
(--finger N: the same search for another left finger chain, B_L_FingerN, N1, N2; 4 = the little finger)
Writes work/l6b/indexfix.json (offsets, depth before and after per frame)."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import xb_glbio  # noqa: E402
import xb_retarget as xr  # noqa: E402

gp = xr.gp
MARGIN = 0.002
MIN_WRAP = 108.0   # the grip gate asks 100 deg of wrap for index..ring (grip_audit_gate.py --min-cover)
FINGER = sys.argv[sys.argv.index('--finger') + 1] if '--finger' in sys.argv else '1'
JOINTS = [f'B_L_Finger{FINGER}', f'B_L_Finger{FINGER}1', f'B_L_Finger{FINGER}2']
src, dst = sys.argv[1], sys.argv[2]
frames = [(c, float(t)) for c, t in (f.split(':') for f in (
    sys.argv[sys.argv.index('--frames') + 1] if '--frames' in sys.argv else
    'Standing:1.233,Attack:0.933,Death:0.033,Walking:0.6').split(','))]
cb = json.load(open(HERE / 'work' / 'l6b' / 'crossbow.json'))
A, U, S = (np.array(cb[k]) for k in ('tiller_axis', 'up', 'span'))
C0 = np.array(cb['tiller_c0'])
BACK, FRONT, TH, TW = cb['back'], cb['front'], cb['tiller_h'], cb['tiller_w']

glb = gp.Glb(src)
m = gp.Model(glb)
on = xr.names(m)
bow = on.index('Bow')
jn = [on.index(j) for j in JOINTS]
prim = m.primitives[0]
lead = np.asarray(m.joints)[prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]]
lside = np.isin(lead, [i for i, n in enumerate(on) if n.startswith('B_L_Finger') or n == 'B_L_Hand'])


def depth(world):
    P = m.skinned_positions(world)[0][0][lside]
    Q = (np.c_[P, np.ones(len(P))] @ np.linalg.inv(world[bow]).T)[:, :3] - C0
    ta, tu, ts = Q @ A, Q @ U, Q @ S
    f = (ta + BACK) / (BACK + FRONT)
    hh = np.where(ta < 0, TH, TH * (1.0 - 0.2 * f)) / 2 + MARGIN
    ww = TW * (1.15 - 0.25 * f) / 2 + MARGIN
    au, asp = np.abs(tu) / hh, np.abs(ts) / ww
    # inside the octagon: |u| < hh, |s| < ww, |u|/hh + |s|/ww < 1.6; depth in metres (to the nearest face)
    d = np.minimum.reduce([hh - np.abs(tu), ww - np.abs(ts), (1.6 - au - asp) / np.hypot(1 / hh, 1 / ww)])
    d = np.where((ta > -BACK) & (ta < FRONT), d, -1.0)
    return float(d.max()), float(np.clip(d, 0, None).sum())


def offsets(x):
    q1 = Rotation.from_rotvec(np.radians(x[0:3])).as_quat()
    q2 = Rotation.from_rotvec(np.radians(x[3:6])).as_quat()
    return {jn[0]: q1, jn[1]: q2, jn[2]: q2}


poses = [m.sample(c, t) for c, t in frames]


def posed(local, offs):
    loc = {k: list(v) for k, v in local.items()}
    for j, q in offs.items():
        base = loc[j] if j in loc else list(m.rest[j])
        base = [base[0], xr.qmul(np.asarray(base[1], float), q), base[2]]
        loc[j] = base
    return m.world(loc)


def wrap(world):
    """The grip gate's wrap measure on this chain: the net angle the joints (and the tip, 0.8 x the last bone on)
    turn round the tiller axis, in degrees."""
    inv = np.linalg.inv(world[bow])
    jp = np.array([(inv @ world[j])[:3, 3] for j in jn]) - C0
    jp = np.vstack([jp, jp[-1] + (jp[-1] - jp[-2]) * 0.8])
    seg = np.array([jp[i] + (jp[i + 1] - jp[i]) * f for i in range(len(jp) - 1) for f in np.linspace(0, 1, 7)])
    th = np.arctan2(seg @ S, seg @ U)
    return abs(float(np.degrees(((np.diff(th) + np.pi) % (2 * np.pi) - np.pi).sum())))


def cost(x):
    offs = offsets(x)
    c = 0.0
    for local in poses:
        w = posed(local, offs)
        mx, sm = depth(w)
        c += max(mx, 0) * 1000 + sm * 10 + (0.05 * max(0.0, MIN_WRAP - wrap(w)) if FINGER != '4' else 0.0)
    return c + 1e-4 * float(np.sum(np.asarray(x) ** 2))


before = [depth(m.world(p))[0] for p in poses]
best = None
for start in ([0, 0, 0, 0, 0, 0], [0, 0, -15, 0, 0, -15], [0, 0, 15, 0, 0, 15], [-15, 0, 0, -15, 0, 0],
              [15, 0, 0, 15, 0, 0], [0, -15, 0, 0, -15, 0], [0, 15, 0, 0, 15, 0]):
    r = minimize(cost, np.asarray(start, float), method='Nelder-Mead',
                 options={'xatol': 0.5, 'fatol': 1e-4, 'maxiter': 600, 'initial_simplex': None})
    if best is None or r.fun < best.fun:
        best = r
    print('START', start, '->', np.round(r.x, 1).tolist(), round(r.fun, 4))
x = best.x
offs = offsets(x)
after = [depth(posed(p, offs))[0] for p in poses]
print('WRAP', JOINTS[0], 'before', [round(wrap(m.world(p))) for p in poses], 'after',
      [round(wrap(posed(p, offs))) for p in poses])
print('OFFSETS deg', np.round(x, 1).tolist())
for (c, t), b, a in zip(frames, before, after):
    print(f'FRAME {c} {t}: deepest {b * 100:.2f} -> {a * 100:.2f} cm (margin {MARGIN * 100:.1f} cm included)')

# apply to every clip: the index joints' rotation keys times the offset
doc = glb.json
for anim in doc['animations']:
    for ch in anim['channels']:
        node, path = ch['target']['node'], ch['target']['path']
        if path != 'rotation' or node not in offs:
            continue
        smp = anim['samplers'][ch['sampler']]
        R = np.asarray(glb.accessor(smp['output']), float).reshape(-1, 4)
        R2 = np.array([xr.qmul(q, offs[node]) for q in R])
        smp['output'] = glb.append_accessor(R2.astype(np.float32), 'VEC4')
xb_glbio.compact(glb)
glb.write(dst)
json.dump({'offsets_deg': {JOINTS[0]: np.round(x[0:3], 2).tolist(), JOINTS[1] + '_2': np.round(x[3:6], 2).tolist()},
           'frames': [{'clip': c, 't': t, 'before_cm': round(b * 100, 2), 'after_cm': round(a * 100, 2)}
                      for (c, t), b, a in zip(frames, before, after)], 'margin_cm': MARGIN * 100},
          open(HERE / 'work' / 'l6b' / f'indexfix_{FINGER}.json', 'w'), indent=1)
print('INDEXFIX', dst)
