#!/usr/bin/env python3
"""Lowest tail vertex (LOD0; vertices whose heaviest joint is a tail bone) per clip: min height, the time, and how
many sampled frames (60 fps) dip under the floor. Also the lowest non-tail vertex, for reference.
Args: <glb> [clips...]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]
tailj = {i for i, j in enumerate(m.joints) if 'tail' in names[j]}
SK = [i for i, p in enumerate(m.primitives) if p['skinned']]
J = np.concatenate([m.primitives[i]['joints'] for i in SK]); Wt = np.concatenate([m.primitives[i]['weights'] for i in SK])
dom = J[np.arange(len(J)), np.argmax(Wt, 1)]
istail = np.array([d in tailj for d in dom])
clips = sys.argv[2:] or list(m.clips)
for c in clips:
    T = max(m.clip_times(c)); ts = np.arange(0, T + 1e-6, 1 / 60)
    low = []; lowb = []
    for t in ts:
        P = m.skinned_positions(m.world(m.sample(c, t))); pos = np.concatenate([P[i][0] for i in SK])
        low.append(pos[istail, 1].min()); lowb.append(pos[~istail, 1].min())
    low = np.array(low); lowb = np.array(lowb)
    print('TAILLOW %-12s tail %7.3f at %5.2f  under0 %3d/%d  body %7.3f' % (c, low.min(), ts[low.argmin()], (low < 0).sum(), len(ts), lowb.min()))
