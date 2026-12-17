"""Lane F1: finger segment lengths and thickness (bind pose) of a rig's hand, plus palm length.
Usage: finger_dims.py <body glb> [--side R]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
side = 'L' if '--side' in sys.argv and sys.argv[sys.argv.index('--side') + 1] == 'L' else 'R'
m = Model(g)
names = [n.get('name', '') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
pfx = next(p for p in (f'Bip01 {side} ', f'B_{side}_', f'Bip02 {side} ') if p + 'Hand' in ni)
Wb = np.zeros((len(names), 4, 4))
Wb[m.joints] = np.linalg.inv(m.inverse_binds)
jk = {j: k for k, j in enumerate(m.joints)}
X, D = [], []
for p in m.primitives:
    if p['skinned']:
        X.append(p['positions'])
        D.append(p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)])
X, D = np.vstack(X), np.concatenate(D)
hand = ni[pfx + 'Hand']
kn = np.mean([Wb[ni[pfx + f'Finger{f}']][:3, 3] for f in (1, 2, 3, 4)], 0)
print(f'palm length wrist->knuckle centroid {np.linalg.norm(kn - Wb[hand][:3, 3]) * 100:.1f} cm')
for f in range(5):
    ch = [ni[pfx + f'Finger{f}']]
    while True:
        kids = [k for k in g.json['nodes'][ch[-1]].get('children', []) if names[k].startswith(pfx + f'Finger{f}')]
        if not kids:
            break
        ch.append(kids[0])
    pts = [Wb[j][:3, 3] for j in ch]
    out = []
    for i, j in enumerate(ch):
        sk = X[D == jk[j]] if j in jk else np.zeros((0, 3))
        a = pts[i]
        if i + 1 < len(pts):
            b = pts[i + 1]
        elif len(sk):
            dirn = (pts[i] - pts[i - 1]) / np.linalg.norm(pts[i] - pts[i - 1])
            b = a + dirn * max(0.005, float(((sk - a) @ dirn).max()))
        else:
            continue
        ab = b - a
        L = np.linalg.norm(ab)
        th = 0.0
        if len(sk):
            t = np.clip(((sk - a) @ ab) / (ab @ ab), 0, 1)
            th = float(np.median(np.linalg.norm(sk - (a + np.outer(t, ab)), axis=1)))
        out.append(f'{names[j][-9:]}: len {L * 100:4.1f} half-thick {th * 100:4.2f}')
    print(f'finger{f}', ' | '.join(out))
