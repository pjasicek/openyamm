#!/usr/bin/env python3
"""Per-frame kink stats of a WHIP_DUMP npz: max bend angle between neighbouring segments and max particle step.
Args: <npz> [t0 t1]"""
import sys
import numpy as np
d = np.load(sys.argv[1]); P, ts = d['P'], d['ts']
t0, t1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (ts[0], ts[-1])
seg = P[:, 1:] - P[:, :-1]; seg /= np.linalg.norm(seg, axis=2, keepdims=True)
bend = np.degrees(np.arccos(np.clip((seg[:, 1:] * seg[:, :-1]).sum(2), -1, 1)))
step = np.r_[0, np.linalg.norm(P[1:] - P[:-1], axis=2).max(1)]
for k in np.nonzero((ts >= t0) & (ts <= t1))[0]:
    print(f'{ts[k]:.3f} maxbend {bend[k].max():5.1f} at {bend[k].argmax()+1:2d}  maxstep {step[k]*100:5.1f} cm  tipy {P[k,-1,1]:.3f}')
