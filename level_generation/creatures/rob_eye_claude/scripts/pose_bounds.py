"""Bounds (min/max per axis) of a GLB's LOD0 skinned in a clip at a time. Usage: pose_bounds.py <glb> <clip> <t> ..."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

for path in sys.argv[1::3]:
    i = sys.argv.index(path)
    clip, t = sys.argv[i + 1], float(sys.argv[i + 2])
    body = ecg.Body(path)
    V = body.posed(clip, t)[0]
    print(Path(path).name, clip, t, 'min', np.round(V.min(0), 3), 'max', np.round(V.max(0), 3))
