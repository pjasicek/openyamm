"""Bind positions (Blender coords, clean_v1 frame: glTF y minus LIFT) of edges joining vertices dominated by two given
joint-name patterns. Args: <glb> <lift> <pattern a> <pattern b>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); LIFT = float(sys.argv[2]); A, Bp = sys.argv[3], sys.argv[4]
nodes = m.glb.json['nodes']; prim = m.primitives[0]; T = prim['triangles']; P = prim['positions']
dom = prim['joints'][np.arange(len(P)), prim['weights'].argmax(1)]
jn = np.array([nodes[j].get('name') for j in m.joints])[dom]
E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1), axis=0)
sel = [(a, b) for a, b in E if (A in jn[a] and Bp in jn[b]) or (Bp in jn[a] and A in jn[b])]
for a, b in sel:
    pa, pb = P[a], P[b]
    print('EDGE %s (%.3f %.3f %.3f) %s (%.3f %.3f %.3f)' % (jn[a], pa[0], -pa[2], pa[1] - LIFT, jn[b], pb[0], -pb[2], pb[1] - LIFT))
print('EDGES', len(sel))
