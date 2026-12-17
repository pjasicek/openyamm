"""Is the left hand on the spear during the thrust? Per 1/48 s: the distance from the left palm (mean of the four finger
roots) to the spear's shaft axis (the halberd frame's, Xbase space: the props share it), and where along the shaft
(m from the butt). Usage: left_grip_probe.py <glb> [clip] (several glbs: comma-separated)"""
import sys

import numpy as np

sys.path.insert(0, __import__('os').path.dirname(__file__))
from glbtool import Glb, Model  # noqa: E402

BUTT = np.array([0.12264905730864514, 0.006950536063113087, -0.11251127348245005])   # props/fit_spear_v1.json
AX = np.array([-0.14335507610293163, -0.00664183411843422, 0.9896490328369272])
CLIP = sys.argv[2] if len(sys.argv) > 2 else 'AttackThrust'
runs = []
for path in sys.argv[1].split(','):
    g = Glb(path); m = Model(g); n = [x.get('name') for x in g.json['nodes']]
    roots = [n.index(f'Bip01 L {k}1') for k in ('Index', 'Middle', 'Ring', 'Pinky')]
    out = []
    for t in np.arange(0, float(m.clip_times(CLIP)[-1]) + 1e-6, 1 / 48):
        w = m.world(m.sample(CLIP, float(t)))
        inv = np.linalg.inv(w[n.index('Xbase')])
        p = np.mean([(inv @ w[r][:, 3])[:3] for r in roots], 0)
        d = p - BUTT; s = d @ AX
        out.append((t, np.linalg.norm(d - s * AX), s))
    runs.append(out)
names = [p.split('/')[-1] for p in sys.argv[1].split(',')]
print('t      ' + '  '.join(f'{x[:22]:>24s}' for x in names))
for k in range(len(runs[0])):
    print(f'{runs[0][k][0]:.3f} ' + '  '.join(f'{100 * r[k][1]:7.1f} cm @ {r[k][2]:5.2f} m   ' for r in runs))
