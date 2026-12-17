"""Edge stretch of a skinned GLB per clip: edges whose posed length exceeds RATIO x bind (and 2 cm), with the dominant
joints of both ends; max over the clip's keys (every 2nd). Args: <glb> [ratio] [clip,...]"""
import sys
from pathlib import Path
from collections import Counter
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1]))
R = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
clips = sys.argv[3].split(',') if len(sys.argv) > 3 else list(m.clips)
nodes = m.glb.json['nodes']
prim = m.primitives[0]
T = prim['triangles']
E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1), axis=0)
B = prim['positions']
L0 = np.linalg.norm(B[E[:, 0]] - B[E[:, 1]], axis=1)
dom = prim['joints'][np.arange(len(B)), prim['weights'].argmax(1)]
jn = [nodes[j].get('name') for j in m.joints]
for c in clips:
    worst = np.zeros(len(E))
    for t in m.clip_times(c)[::2]:
        P = m.skinned_positions(m.world(m.sample(c, t)))[0][0]
        L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
        worst = np.maximum(worst, np.where(L > 0.02, L / np.maximum(L0, 1e-6), 0))
    bad = np.where(worst > R)[0]
    pairs = Counter(tuple(sorted((jn[dom[E[k, 0]]], jn[dom[E[k, 1]]]))) for k in bad)
    print('STRETCH %-12s edges>%.1f: %4d max %.1f  %s' % (c, R, len(bad), worst.max(), dict(pairs.most_common(6))))
