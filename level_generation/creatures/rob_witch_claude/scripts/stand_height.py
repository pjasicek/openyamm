"""Binding numbers from the runtime GLB: the standing height at Standing t=0 (lowest to highest LOD0 vertex of every
skinned primitive, the split-out wand or staff not included) and the foot -> toe facing at rest (glTF).
The scale for actors.yml is MonList height / standing height (the archpriest's rule).
Args: <glb> [MonList height, default 180]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

g = Glb(Path(sys.argv[1])); m = Model(g)
mon = float(sys.argv[2]) if len(sys.argv) > 2 else 180.0
names = [n.get('name') or '' for n in g.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
W = m.world(m.sample('Standing', 0.0))
ys = np.concatenate([p[:, 1] for p, _ in m.skinned_positions(W)])
h = float(ys.max() - ys.min())
R = m.world({})
d = np.zeros(3)
for S in 'LR':
    d += R[ix[f'Bip01 {S} Toe0']][:3, 3] - R[ix[f'Bip01 {S} Foot']][:3, 3]
d[1] = 0; d /= np.linalg.norm(d)
print(f'STAND floor {ys.min():.4f} top {ys.max():.4f} height {h:.4f} scale {mon / h:.1f} | foot->toe {d.round(3)}')
