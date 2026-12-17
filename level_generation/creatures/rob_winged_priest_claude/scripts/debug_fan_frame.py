"""Debug: the fan rest frame of fan_clear.py at the rest pose and one clip time. Args: <glb> <clip> <time>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

glb = Glb(Path(sys.argv[1])); model = Model(glb)
names = [n.get('name') for n in glb.json['nodes']]
idx = {n: i for i, n in enumerate(names)}
SB = model.joints.index(idx['Socket_Back'])
for label, local in (('rest', {}), ('clip', model.sample(sys.argv[2], float(sys.argv[3])))):
    w = model.world(local)
    X = model.skinned_positions(w)[0][0]
    M = w[idx['Socket_Back']] @ model.inverse_binds[SB]
    Mi = np.linalg.inv(M)
    R = X @ Mi[:3, :3].T + Mi[:3, 3]
    print(label, 'X min', X.min(0).round(3), 'max', X.max(0).round(3), 'R min', R.min(0).round(3), 'max',
          R.max(0).round(3), 'M diag', np.diag(M).round(3), 'socket', w[idx['Socket_Back']][:3, 3].round(3))
print('n prims', len(model.primitives), [p['positions'].shape for p in model.primitives])
