"""winding.py: faces of work/rig.npz that are wound against their neighbours, folded back on them (over 150 degrees) or without area. Culled faces look like holes."""
import numpy as np
from pathlib import Path
g = np.load(Path(__file__).resolve().parents[1] / 'work/rig.npz'); V, F, part = g['v'], g['f'], g['part']; PN = [str(x) for x in g['parts']]; bad = 0
for i, n in enumerate(PN):
    f = F[part[F[:, 0]] == i]
    if not len(f): continue
    u, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); w = inv.ravel()[f]; p = u[w]; nr = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); a = np.linalg.norm(nr, axis=1) / 2; nr = nr / np.maximum(2 * a, 1e-12)[:, None]; E = {}
    for k, t in enumerate(w):
        for j in range(3): E.setdefault((min(t[j], t[(j + 1) % 3]), max(t[j], t[(j + 1) % 3])), []).append((k, t[j] < t[(j + 1) % 3]))
    same = [(e, x) for e, x in E.items() if len(x) == 2 and x[0][1] == x[1][1]]; fold = [(e, x) for e, x in E.items() if len(x) == 2 and x[0][1] != x[1][1] and nr[x[0][0]] @ nr[x[1][0]] < -.866 and min(a[x[0][0]], a[x[1][0]]) > 1e-7]; many = sum(len(x) > 2 for x in E.values()); small = int((a < 1e-8).sum())
    if same or fold or many or small: print(f'{n}: against neighbour {len(same)}, folded back {len(fold)}, edges with 3 faces {many}, no area {small}', [u[list(e)].mean(0).round(3).tolist() for e, _ in (same + fold)[:5]]); bad += len(same) + small
print('WINDING', 'ok' if not bad else f'{bad} bad')
