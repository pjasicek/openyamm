"""Fang tip sockets for the binding: per fang bone, the bind-pose vertex of its piece farthest from the bone head, in
the bone node's local frame (glTF). Args: <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

m = Model(Glb(sys.argv[1]))
names = [n.get('name') for n in m.glb.json['nodes']]
W = m.world({})
prim = m.primitives[0]
jn = [names[j] for j in m.joints]
dom = prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]
pts = m.skinned_positions(W)[0][0]
for side in 'LR':
    b = f'Fang_{side}'
    node = names.index(b)
    v = pts[dom == jn.index(b)]
    head = W[node][:3, 3]
    tip = v[np.argmax(np.linalg.norm(v - head, axis=1))]
    local = np.linalg.inv(W[node]) @ np.r_[tip, 1.0]
    print(f'SOCKET fang_{side.lower()}: {{node: {b}, offset: [{local[0]:.4f}, {local[1]:.4f}, {local[2]:.4f}]}}  '
          f'tip world {np.round(tip, 3).tolist()}')
