"""Shading normals as the engine skins them against the posed faces: nrm.py -> per clip the share of triangles with a corner normal more than 90 degrees off, per part."""
import numpy as np; from pose import Fig
G = Fig(); P = __import__('pathlib').Path(__file__).resolve().parents[1]; Q = [np.load(P / f'work/geo_{s}.npz') for s in ('Body', 'Head')]; ri = np.concatenate([q['ri'] for q in Q]); n = np.concatenate([q['n'] for q in Q]); pt = np.concatenate([q['part'] for q in Q])
for c in G.names:
    N = G.n(c); tot = {}; w = 0
    for f in range(0, N, max(1, N // 14)):
        A = G.c[c + '|R'][f] @ G.B.transpose(0, 2, 1); X = G.mesh(c, f); T = X[ri]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(fn, axis=1); fn /= np.maximum(a, 1e-12)[:, None]; m = np.einsum('tkj,jab,tkb->tka', G.W[ri], A, n, optimize=True); m /= np.linalg.norm(m, axis=2, keepdims=True); b = ((m * fn[:, None]).sum(2).min(1) < 0) & (a > 2e-5)
        for p, k in zip(*np.unique(pt[b], return_counts=True)): tot[str(G.PT[p])] = max(tot.get(str(G.PT[p]), 0), int(k))
    print(c, 'most triangles at once', dict(sorted(tot.items(), key=lambda x: -x[1])[:6]))
