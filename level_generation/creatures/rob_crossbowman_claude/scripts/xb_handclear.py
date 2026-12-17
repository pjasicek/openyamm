#!/usr/bin/env python3
"""Crossbowman (lane L6b): do the hands (and forearms) go into the crossbow's tiller? Per clip at 30 fps, the LOD0
skin led by each side's hand, finger and forearm joints is posed and taken into the Bow joint's space, where the
tiller is xb_crossbow.py's swept octagon (centre line C0 + A t, height h(t) along U, width w(t) along S, corners
cut at |u|/h + |s|/w = 0.8). Reports the
deepest skin point inside the tiller per side and clip (cm, 0 = none) and where (t along the tiller).
Usage: xb_handclear.py <body glb> [--clips A,B]"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import xb_retarget as xr  # noqa: E402

gp = xr.gp
cb = json.load(open(HERE / 'work' / 'l6b' / 'crossbow.json'))
A, U, S = (np.array(cb[k]) for k in ('tiller_axis', 'up', 'span'))
C0 = np.array(cb['tiller_c0'])
BACK, FRONT, TH, TW = cb['back'], cb['front'], cb.get('tiller_h', 0.040), cb.get('tiller_w', 0.032)


def hw(t):
    f = (t + BACK) / (BACK + FRONT)
    h = np.where(t < 0, TH, TH * (1.0 - 0.2 * f))
    return h / 2, TW * (1.15 - 0.25 * f) / 2


m = gp.Model(gp.Glb(sys.argv[1]))
on = xr.names(m)
bow = on.index('Bow')
clips = sys.argv[sys.argv.index('--clips') + 1].split(',') if '--clips' in sys.argv else \
    ['Standing', 'Walking', 'Running', 'Attack', 'Hit', 'Death', 'Fidget']
prim = m.primitives[0]
lead = np.asarray(m.joints)[prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]]
sel = {}
for side in 'LR':
    js = [i for i, n in enumerate(on) if n and (n.startswith(f'B_{side}_Finger') or n in (
        f'B_{side}_Hand', f'B_{side}_Forearm', f'B_{side}_ForearmTwist'))]
    sel[side] = np.isin(lead, js)
worst_all = 0.0
for clip in clips:
    ts = m.clip_times(clip)
    out = {}
    for side in 'LR':
        best = (0.0, None, None, None)
        for t in np.arange(ts[0], ts[-1] + 1e-6, 1 / 30):
            w = m.world(m.sample(clip, t))
            P = m.skinned_positions(w)[0][0][sel[side]]
            inv = np.linalg.inv(w[bow])
            Q = (np.c_[P, np.ones(len(P))] @ inv.T)[:, :3] - C0
            ta, tu, tsp = Q @ A, Q @ U, Q @ S
            hh, ww = hw(ta)
            # the section is xb_crossbow.py's octagon: inside the box and |u|/hh + |s|/ww < 1.6
            corner = (1.6 - np.abs(tu) / hh - np.abs(tsp) / ww) / np.hypot(1 / hh, 1 / ww)
            inside = (ta > -BACK) & (ta < FRONT) & (np.abs(tu) < hh) & (np.abs(tsp) < ww) & (corner > 0)
            if inside.any():
                depth = np.minimum.reduce([hh - np.abs(tu), ww - np.abs(tsp), corner, ta + BACK, FRONT - ta])[inside]
                k = int(np.argmax(depth))
                if depth[k] > best[0]:
                    best = (float(depth[k]), float(t), float(ta[inside][k]),
                            on[lead[np.flatnonzero(sel[side])[np.flatnonzero(inside)[k]]]])
        out[side] = best
        worst_all = max(worst_all, best[0])
    print(f'{clip:9s}', ' '.join(f'{s}: {d * 100:5.2f} cm at {t if t is None else round(t, 3)} s, tiller t '
                                 f'{a if a is None else round(a, 3)} {j or ""}' for s, (d, t, a, j) in out.items()))
print('HANDCLEAR worst', round(worst_all * 100, 2), 'cm')
