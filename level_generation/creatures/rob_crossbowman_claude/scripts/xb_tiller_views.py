#!/usr/bin/env python3
"""Crossbowman (lane L6b): explicit camera specs for xb_pose_render.py that look at the left support hand in the
crossbow's own frame (A along the tiller to the prod, U up, S the far side), one line per spec on stdout:
  xsec  from the prod end back along the tiller (the wrap round the section),
  below from under the stock (the palm),
  far   from the far side (the fingers),
  near  from the near side (the thumb).
Usage: xb_tiller_views.py <glb> <scale> clip:t [...]"""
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
m = gp.Model(gp.Glb(sys.argv[1]))
scale = float(sys.argv[2])
on = xr.names(m)
bow = on.index('Bow')


def blender(v):
    return np.array([v[0], -v[2], v[1]])


for spec in sys.argv[3:]:
    clip, t = spec.split(':')
    w = m.world(m.sample(clip, float(t)))
    R = w[bow][:3, :3]
    R = R / np.linalg.norm(R, axis=0, keepdims=True)
    hand = w[on.index('B_L_Hand')][:3, 3]
    kn = np.mean([w[on.index(f'B_L_Finger{k}')][:3, 3] for k in '1234'], axis=0)
    target = blender(0.4 * hand + 0.6 * kn)
    for label, d in (('xsec', -(R @ A)), ('below', R @ U), ('far', -(R @ S)), ('near', R @ S)):
        tv, dv = (','.join(f'{x:.5f}' for x in vec) for vec in (target, blender(d)))
        print(f'{clip}:{t}:C|{tv}|{dv}|{scale}|T_{label}')
