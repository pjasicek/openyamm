"""twins.py: faces of the far levels that share all three corner places (a slab squeezed flat): do they face opposite ways, and does each side keep its own vertices and normal?"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import numpy as np; from glblib import Glb
P = Path(__file__).resolve().parents[1]; a = Glb(P / 'export/mm6_bar1_opus.glb')
for m in a.d['meshes']:
    for p in m['primitives']:
        if 'TEXCOORD_0' not in p['attributes']: continue
        V, N = (a.acc(p['attributes'][k]).astype(float) for k in ('POSITION', 'NORMAL')); F = a.acc(p['indices']).reshape(-1, 3).astype(int); key = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].ravel(); K = np.sort(key[F], 1); _, g, c = np.unique(K, axis=0, return_inverse=True, return_counts=True); g = g.ravel(); d = np.flatnonzero(c[g] > 1)
        n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); A = np.linalg.norm(n, axis=1) / 2 * 1e6; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; ag = (n * N[F].mean(1)).sum(1); same = [i for i in d if any(j != i and g[j] == g[i] and set(F[i]) == set(F[j]) for j in d)]; wrong = np.flatnonzero((ag < 0) & (A > 30))
        dup = [i for i in d if any(j != i and g[j] == g[i] and n[i] @ n[j] > 0 for j in d)]
        print(m['name'], len(F), 'twins', len(d), 'on the same vertices', len(same), 'same direction', len(dup), '| faces against their normal', len(wrong), 'area cm2', round(A[wrong].sum() / 100, 1), 'at', V[F[wrong[np.argsort(-A[wrong])]]].mean(1).round(2).tolist()[:8])
