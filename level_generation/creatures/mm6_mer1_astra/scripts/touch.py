"""touch.py <clip> [every]: on every frame, how deep the club and each arm lie in the trunk, skirt or head (mm, signed distance to the skinned mesh), and the club in the legs. 0 = clear."""
import sys; AR = sys.argv[1:]; sys.argv = sys.argv[:1]
from play import *
from near import Tree
import os
role = AR[0]; M = np.load(AR[1]) if len(AR) > 1 else matrices(role); LB = lab.copy(); parts_ = {'trunk': ['Doublet', 'Belt', 'Robe'], 'head': ['Face', 'Cap', 'Crop']}
n = len(v); worst = {}; rows = []
for i, m in enumerate(M):
    w = scene(m) * .001; row = [i]
    for tn, tl in parts_.items():
        f = F[np.isin(LB[F[:, 0]], tl)]; tr = Tree(w[:n], f); q = {'club': w[n:]}
        for b in ('R', 'L'): q[b + ' forearm+hand'] = w[:n][(LB == b + '_Palm') | ((LB == b + '_Sleeve') & (J[np.arange(n), W.argmax(1)] >= 0) & np.isin(np.array(names)[J[np.arange(n), W.argmax(1)]], [b + '_' + k for k in ('Forearm', 'ForearmRoll', 'ForearmMid', 'ForearmTwist', 'Hand')]))]
        for k, x in q.items():
            if k == 'club' and tn == 'trunk' and joint(m, 'Club')[2] < 940 and np.linalg.norm(joint(m, 'Club') - joint(m, 'R_Hand')) > 85: pass
            d = tr.signed(x) * 1000; far = d < -5; d[far] = np.where(tr.inside(x[far]), d[far], 0) if far.any() else 0;      # a sign from the nearest edge of an open mesh can be wrong, also near by (Attack 22: 43 mm 'inside', in truth 7 mm in front of the chest): deep claims are checked by rays
            row.append(round(float(max(0, -d.min())), 1)); worst.setdefault((k, tn), []).append(row[-1])
    rows.append(row)
print(role, 'frames', len(M)); [print(f'{k[0]:16s} in {k[1]:6s} deepest {max(x):6.1f} mm in frame {int(np.argmax(x)):3d}   first frame {x[0]:5.1f}   frames over 8 mm:', [i for i, y in enumerate(x) if y > 8][:40]) for k, x in worst.items()]
