"""Facing of rigged GLBs in glTF space at rest: foot -> toe direction (both feet averaged) and the toe height.
Args: <glb> [...]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
for f in sys.argv[1:]:
    g = Glb(Path(f)); m = Model(g); W = m.world({}); names = [n.get('name') or '' for n in g.json['nodes']]
    ix = {n: i for i, n in enumerate(names)}
    d = np.zeros(3)
    for S in 'LR':
        foot, toe = ix.get(f'Bip01 {S} Foot'), ix.get(f'Bip01 {S} Toe0')
        if foot is None or toe is None: continue
        d += W[toe][:3, 3] - W[foot][:3, 3]
    lx = W[ix['Bip01 L Hand']][:3, 3][0] if 'Bip01 L Hand' in ix else None
    print(Path(f).name, 'foot->toe', np.round(d / max(np.linalg.norm(d), 1e-9), 3), 'L hand x', None if lx is None else round(float(lx), 3))
