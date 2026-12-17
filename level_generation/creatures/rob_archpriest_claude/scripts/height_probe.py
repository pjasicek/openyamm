"""Top of the head-weighted vertices per z band (behind the head centre: halo vs skull) at Standing t=0. Args: <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
g = Glb(Path(sys.argv[1])); m = Model(g); names = [n.get('name') or '' for n in g.json['nodes']]
W = m.world(m.sample('Standing', 0.0)); pr = m.primitives[0]; pos = m.skinned_positions(W)[0][0]
dom = np.array([names[m.joints[j]] for j in pr['joints'][np.arange(len(pr['joints'])), pr['weights'].argmax(1)]])
hc = W[names.index('Bip01 Head')][:3, 3]; print('head joint', np.round(hc, 3))
h = pos[dom == 'Bip01 Head']
for z0 in np.arange(-0.4, 0.2, 0.04):
    s = h[(h[:, 2] >= z0) & (h[:, 2] < z0 + 0.04)]
    if len(s): print(f'z {z0:+.2f} n {len(s):5d} top {s[:, 1].max():.3f}')
