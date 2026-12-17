"""Posed-vertex extent of a skinned GLB clip: bbox, and the vertices beyond a radius from the pelvis with their
dominant joints. Args: <glb> <clip> <time> [radius m]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1]))
clip, t = sys.argv[2], float(sys.argv[3])
lim = float(sys.argv[4]) if len(sys.argv) > 4 else 1.5
nodes = m.glb.json['nodes']
W = m.world(m.sample(clip, t) if clip != '-' else {})
pel = W[[i for i, n in enumerate(nodes) if n.get('name') == 'Bip01 Pelvis'][0]][:3, 3]
for prim, (P, tri) in zip(m.primitives, m.skinned_positions(W)):
    print('PRIM', len(P), 'min', P.min(0).round(3), 'max', P.max(0).round(3), 'pelvis', pel.round(3))
    far = np.where(np.linalg.norm(P - pel, axis=1) > lim)[0]
    dom = prim['joints'][np.arange(len(P)), prim['weights'].argmax(1)]
    u, c = np.unique([nodes[m.joints[j]].get('name') for j in dom[far]], return_counts=True)
    print('FAR', len(far), dict(zip(u.tolist(), c.tolist())))
