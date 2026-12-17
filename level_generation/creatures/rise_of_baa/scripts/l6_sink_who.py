#!/usr/bin/env python3
"""Lane L6: the skin vertices of one digit that sink into the handle cylinder (grip_audit_gate's sink, vertices only)
at a clip time, with their joint weights. Usage: l6_sink_who.py <body> <side> <prop> <node> <clip> <t> <finger>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l6_audit_measure import AuditMeasure  # noqa: E402

body, side, prop, node, clip, t, fing = sys.argv[1:8]
am = AuditMeasure(body, side, prop, node)
W = am.world(clip, float(t))
r = am.frame(W)
X = am.skin(W)
c, u, R = r['c'], r['u'], r['R']
sx = (X - c) @ u
rx = np.linalg.norm((X - c) - np.outer(sx, u), axis=1)
k = np.flatnonzero(np.char.startswith(am.vgrp, fing))
d = R - rx[k]
order = k[np.argsort(-d)][:8]
names = [am.names[j] for j in am.m.joints]
print('sink by', r['sink_by'])
for v in order:
    w = {names[j]: round(float(x), 3) for j, x in zip(am.joi[v], am.wei[v]) if x > 0}
    print(f'vertex {v}: {((R - rx[v]) * 100):5.2f} cm inside, group {am.vgrp[v]}, weights {w}')
