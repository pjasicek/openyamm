"""Donor wing study: per joint, the vertices it dominates (count, centroid) at a clip pose, and the joint position,
for the wing joints (names starting with X). Args: <glb> <clip> <time>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1]))
nodes = m.glb.json['nodes']
W = m.world(m.sample(sys.argv[2], float(sys.argv[3])))
posed = m.skinned_positions(W)
for (pts, tri), prim in zip(posed, m.primitives):
    if not prim['skinned']:
        continue
    j = prim['joints']; w = prim['weights']
    dom = j[np.arange(len(j)), w.argmax(1)]
    names = sorted({m.joints[d] for d in np.unique(dom)})
    mesh_name = nodes[prim['node']].get('name')
    for jn in np.unique(dom):
        node = m.joints[jn]
        nm = nodes[node].get('name')
        sel = dom == jn
        print('DOM', mesh_name, nm, int(sel.sum()), np.round(pts[sel].mean(0), 1).tolist(),
              'joint', np.round(W[node][:3, 3], 1).tolist(), 'wmax', round(float(w[sel].max()), 2))
