#!/usr/bin/env python3
"""Extent of a clip's first frame in the check GLB (glTF axes: x side, y up, z forward), model units.
Usage: pose_dims.py <glb> [clip ...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

m = Model(Glb(sys.argv[1]))
for clip in sys.argv[2:] or ['Standing']:
    P = np.concatenate([p for p, _ in m.skinned_positions(m.world(m.sample(clip, 0.0)))])
    lo, hi = P.min(0), P.max(0)
    print(f'{clip}: length (z) {hi[2] - lo[2]:.3f} width (x) {hi[0] - lo[0]:.3f} height (y) {hi[1] - lo[1]:.3f} '
          f'lowest {lo[1]:+.4f} highest {hi[1]:+.4f}')
