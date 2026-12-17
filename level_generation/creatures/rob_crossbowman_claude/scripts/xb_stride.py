#!/usr/bin/env python3
"""Crossbowman (lane L6b): stride lengths for the binding (the playbook's rule, as hes_guard_claude/scripts/stride.py
measures it): planted-foot speed times the cycle. Planted = the foot joint within 1 cm of its lowest height in the
clip; speed = the median horizontal speed of those samples (the in-place clip slides the planted foot backwards).
Usage: xb_stride.py <glb> [clip ...]       (default Walking Running)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xb_retarget as xr  # noqa: E402

gp = xr.gp
m = gp.Model(gp.Glb(sys.argv[1]))
on = xr.names(m)
for clip in sys.argv[2:] or ['Walking', 'Running']:
    ts = m.clip_times(clip)
    T = ts[-1] - ts[0]
    t = np.linspace(ts[0], ts[-1], int(T * 240) + 1)
    vs = []
    for s in 'LR':
        j = on.index(f'B_{s}_Foot')
        A = np.array([m.world(m.sample(clip, x))[j][:3, 3] for x in t])
        low = A[:, 1] < A[:, 1].min() + 0.01
        v = np.gradient(A[:, [0, 2]], t, axis=0)
        vs.append(np.median(np.linalg.norm(v[low], axis=1)))
    v = float(np.mean(vs))
    print(f'STRIDE {clip}: cycle {T:.3f} s, planted foot speed {v:.3f} m/s -> stride {v * T:.3f} m')
