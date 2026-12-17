#!/usr/bin/env python3
"""Lane L6: the largest posed LOD0 vertex difference between two builds of a body, per clip at its key times (a rig
refit with the same pose must give ~0). --only-joint: only the vertices that weight that joint (by name) in b, on
every skinned primitive (LODs and shadows too).
Usage: l6_pose_compare.py <a glb> <b glb> [--every 4] [--only-joint NAME]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

gb = Glb(sys.argv[2])
ma, mb = Model(Glb(sys.argv[1])), Model(gb)
masks = None
if '--only-joint' in sys.argv:
    jname = sys.argv[sys.argv.index('--only-joint') + 1]
    jk = [gb.json['nodes'][j].get('name') for j in mb.joints].index(jname)
    masks = [((p['joints'] == jk) & (p['weights'] > 0)).any(1) for p in mb.primitives if p['skinned']]
    print(jname, 'vertices per primitive', [int(k.sum()) for k in masks])
every = int(sys.argv[sys.argv.index('--every') + 1]) if '--every' in sys.argv else 4
for clip in ma.clips:
    worst = (0.0, 0.0)
    for t in ma.clip_times(clip)[::every]:
        pa = ma.skinned_positions(ma.world(ma.sample(clip, t)))
        pb = mb.skinned_positions(mb.world(mb.sample(clip, t)))
        if masks is None:
            d = max(float(np.abs(x[0] - y[0]).max()) for x, y in zip(pa, pb))
        else:
            d = max([float(np.abs(x[0][k] - y[0][k]).max()) for x, y, k in zip(pa, pb, masks) if k.any()])
        worst = max(worst, (d, t))
    print(f'{clip:10s} max vertex difference {worst[0] * 1000:.3f} mm at t {worst[1]:.3f}')
