"""Lowest point of the posed LOD0 mesh per clip (30 fps), with its time, for floor checks of the fluke and the coils
(the joint-only check misses the fluke's tips). Usage: mesh_lows.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
for clip in body.model.clips:
    best = None
    for t in ecg.frames(body.model, clip, 30):
        y = float(body.posed(clip, t)[0][:, 1].min())
        if best is None or y < best[0]:
            best = (y, t)
    print(f'{clip:10s} mesh low {best[0]:+.3f} at {best[1]:.2f}s')
