import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]; jn = [names[j] for j in m.joints]
pr = m.primitives[0]; J = pr['joints']; Wt = pr['weights']
g = jn.index('Whip_Grip'); w1 = jn.index('Whip01')
hasg = ((J == g) & (Wt > 0)).any(1); has1 = ((J == w1) & (Wt > 0)).any(1)
print('grip verts', hasg.sum(), 'whip01', has1.sum(), 'both', (hasg & has1).sum())
W0 = m.world({}); ix = {n: i for i, n in enumerate(names)}
G = W0[ix['Whip_Grip']]; print('grip y axis', np.round(G[:3, 1] / np.linalg.norm(G[:3, 1]), 3), 'origin', np.round(G[:3, 3], 3))
ch = [ix[f'Whip{i:02d}'] for i in range(1, 25)]
P = np.array([W0[c][:3, 3] for c in ch]); print('Whip01', np.round(P[0], 3), 'coil centroid rel grip', np.round(P.mean(0) - G[:3, 3], 3), 'coil min y', P[:, 1].min().round(3))
