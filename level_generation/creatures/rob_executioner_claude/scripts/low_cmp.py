"""Lowest LOD0 vertex per 48 Hz frame of a clip in two GLBs. Args: <a.glb> <b.glb> <clip>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
for p in sys.argv[1:3]:
    m = Model(Glb(p)); c = sys.argv[3]; T = max(m.clip_times(c))
    lows = [min(P[0][:, 1].min() for P in m.skinned_positions(m.world(m.sample(c, t)))) for t in np.arange(0, T, 1 / 48)]
    print(Path(p).name, ' '.join('%.1f' % (v * 1000) for v in lows))
