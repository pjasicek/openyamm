"""Lowest visible point per clip (30 fps) of a GLB's LOD0, and which joint dominates the lowest vertex.
Usage: base_lows.py <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
m = body.model
p = m.primitives[0]
w = np.zeros((len(p['positions']), len(m.joints)))
np.add.at(w, (np.repeat(np.arange(len(w)), 4), p['joints'].reshape(-1)), p['weights'].reshape(-1))
dom = np.array(m.joints)[w.argmax(1)]
for a in m.glb.json['animations']:
    low, at, who = 9.0, 0.0, ''
    for t in ecg.frames(m, a['name'], 30):
        V = body.posed(a['name'], t)[0][:len(w)]
        i = int(V[:, 1].argmin())
        if V[i, 1] < low:
            low, at, who = float(V[i, 1]), float(t), body.names[dom[i]]
    print(f"{a['name']:10s} low {low:+.3f} at {at:.2f}s joint {who}")
