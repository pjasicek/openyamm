"""Viewer focus helpers: per clip and time, the posed mesh's bounds centre and the tail tip (the vertex farthest from the
body axis in x/z), in glTF coordinates. Usage: focus_probe.py <glb> <clip>:<t> [...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
for arg in sys.argv[2:]:
    clip, t = arg.split(':')
    V = body.posed(clip, float(t))[0]
    lo, hi = V.min(0), V.max(0)
    tip = V[np.argmax(np.linalg.norm(V[:, [0, 2]], axis=1))]
    print(f'{clip} {t}: centre {((lo + hi) / 2).round(2)} size {(hi - lo).round(2)} tail tip {tip.round(2)}')
