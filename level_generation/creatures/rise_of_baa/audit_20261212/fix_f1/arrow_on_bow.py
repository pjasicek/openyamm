"""Lane F1 (gorgon): per Attack key, the arrow node's position and its x axis in the Bow frame, old body vs new body
(a nocked arrow carried with the canted bow keeps the same place on the bow). Usage: arrow_on_bow.py <old> <new>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

mo, mn = Model(Glb(sys.argv[1])), Model(Glb(sys.argv[2]))
g = Glb(sys.argv[2])
names = [n.get('name') for n in g.json['nodes']]
B, A = names.index('Bow'), names.index('Arrow')
dur = mo.clip_times('Attack')[-1]
worst = 0.0
for t in np.linspace(0, dur, int(round(dur * 48)) + 1):
    rows = []
    for m in (mo, mn):
        W = m.world(m.sample('Attack', float(t)))
        Bi = np.linalg.inv(W[B])
        p = (Bi @ np.r_[W[A][:3, 3], 1])[:3]
        rows.append(p)
    d = float(np.linalg.norm(rows[0] - rows[1]))
    lat = float(np.linalg.norm(rows[0][1:]))
    if lat < 0.01:  # nocked in the old body
        worst = max(worst, d)
print(f'nocked frames: largest change of the arrow origin in the bow frame {worst * 100:.3f} cm (bow units x100)')
