#!/usr/bin/env python3
"""For the wing faces a hand is inside (clip, side, time), the skin weights of their vertices: the share on that
side's arm bones and the top joints. Args: <glb> <clip> <L|R> <time>"""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
GLB, CLIP, S, T = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
model = Model(Glb(Path(GLB)))
names = [n.get('name') for n in model.glb.json['nodes']]; jn = [names[j] for j in model.joints]
pr = model.primitives[0]
w = model.world(model.sample(CLIP, T)); X = model.skinned_positions(w)[0][0]
J, W = np.asarray(pr['joints']), np.asarray(pr['weights'])
dom = np.array([jn[J[v][np.argmax(W[v])]] for v in range(len(X))])
tok = ' %s ' % S
hand = np.where([tok in d and ('Hand' in d or 'Finger' in d) for d in dom])[0]
wing = np.where([d.startswith('X') for d in dom])[0]
d, i = cKDTree(X[wing]).query(X[hand])
close = wing[i[d < 0.03]]
arm_share = np.array([sum(W[v][k] for k in range(4) if tok in jn[J[v][k]] and any(
    a in jn[J[v][k]] for a in ('UpperArm', 'Forearm', 'Hand', 'Clavicle'))) for v in close])
print('wing verts within 3 cm of the hand:', len(close), 'arm share p50 %.2f max %.2f' % (
    np.median(arm_share) if len(close) else 0, arm_share.max() if len(close) else 0))
c = Counter()
for v in close:
    for k in range(4):
        if W[v][k] > 0.05: c[jn[J[v][k]]] += 1
print(dict(c.most_common(8)))
