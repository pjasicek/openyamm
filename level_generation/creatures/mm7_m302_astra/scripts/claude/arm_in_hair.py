"""arm_in_hair.py [glb]: Fidget, every key: how much of the left bracer, sleeve and hand is inside the beard, by winding number, and how deep (check.py takes the nearest sampled surface; hand_in_hair.py looked at the palm only)"""
import sys
from ren import *
from scipy.spatial import cKDTree
f = Fig(sys.argv[1] if len(sys.argv) > 1 else P / 'export/mm7_m302_p.glb')
def tri(names): return f.F[np.isin(f.parts[f.F[:, 0]], names)]
hair = tri(['beard', 'lock', 'tache']); core = tri(['beard']); rng = np.random.default_rng(0); B = rng.dirichlet((1, 1, 1), 12)
def solid(x, V, T):
    a, b, c = [V[T[:, i]][None] - x[:, None] for i in range(3)]; A, B_, C = [np.linalg.norm(q, axis=-1) for q in (a, b, c)]; n = np.einsum('ijk,ijk->ij', a, np.cross(b, c)); d = A * B_ * C + (a * b).sum(-1) * C + (b * c).sum(-1) * A + (c * a).sum(-1) * B_; return np.arctan2(n, d).sum(1) / (2 * np.pi)
for part in ('Lpalm', 'Lbrace', 'Lsleeve'):
    t = tri([part]); worst = (0, 0, 0, 0); ks = []
    for k in range(0, 76):
        X, _ = f.pose(f.at('Fidget', k / 30)); q = np.unique(np.vstack([X[t].mean(1), X[np.unique(t)]]), axis=0); near = cKDTree(X[np.unique(hair)]).query(q)[0] < .06
        if not near.any(): continue
        q = q[near]; i = abs(solid(q, X, hair)) > .5; j = abs(solid(q, X, core)) > .5
        if not i.any(): continue
        s = np.einsum('sk,tkc->stc', B, X[hair]).reshape(-1, 3); d = cKDTree(s).query(q[i])[0].max() * 1000; ks.append(k); worst = max(worst, (round(d, 1), k, int(i.sum()), int(j.sum())))
    print(part, 'worst: depth mm, key, points inside hair, of them inside the core', worst, 'keys with contact', (ks[0], ks[-1], len(ks)) if ks else None)
