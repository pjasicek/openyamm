import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]; pr = m.primitives[0]
dom = np.array([jn[j] for j in pr['joints'][np.arange(len(pr['joints'])), pr['weights'].argmax(1)]])
W0 = m.world({}); G = W0[ix['Whip_Grip']]; o = G[:3, 3]; y = G[:3, 1] / np.linalg.norm(G[:3, 1])
X = pr['positions'][dom == 'Whip_Grip'] - o; al = X @ y; r = np.linalg.norm(X - np.outer(al, y), axis=1)
for b in np.arange(-0.01, 0.17, 0.01):
    k = (al >= b) & (al < b + 0.01)
    if k.any(): print(f"{b * 100:5.1f} cm  r max {r[k].max() * 100:4.2f}  n {k.sum()}")
mc = {f: (W0[ix['Bip01 R ' + f + '1']][:3, 3] - o) @ y for f in ('Pinky', 'Ring', 'Middle', 'Index')}
print('MCP axial cm', {k: round(v * 100, 1) for k, v in mc.items()})
