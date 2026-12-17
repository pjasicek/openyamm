#!/usr/bin/env python3
"""Lowest whip vertex (Whip* weight > 0.5, first skinned primitive = LOD0) of clips at a fine step.
Args: <glb> <step> <clip> ...   Prints clip, lowest y, time."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]; step = float(sys.argv[2])
whip = {k for k, j in enumerate(m.joints) if (names[j] or '').startswith('Whip')}
prim = next(p for p in m.primitives if p['skinned'])
sel = np.array([sum(w for a, w in zip(J, Wt) if a in whip) > 0.5 for J, Wt in zip(prim['joints'], prim['weights'])])
for clip in sys.argv[3:]:
    T = m.clip_times(clip)[-1]; best = (9, 0)
    for t in np.arange(0, T + 1e-6, step):
        pos, _ = m.skinned_positions(m.world(m.sample(clip, float(t))))[0]
        y = float(pos[sel, 1].min()); best = min(best, (y, float(t)))
    print(f'{clip} {best[0]:+.4f} at {best[1]:.3f}')
