"""weapon_follow.py <steps.npz of weapon_steps.py> <out.npz>: the same pieces reduced with qem.py, whose corners follow the atlas (no triangle reads across a chart's edge), normals fitted to LOD0's shading. It stops earlier than Blender's collapse, but its steps never smear; weapon_lods.py takes the better of both."""
import sys, numpy as np; from pathlib import Path
from scipy.sparse import coo_matrix, identity; from scipy.sparse.linalg import spsolve; from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent)); import qem
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12); z = np.load(sys.argv[1]); top = {}
for k in z.files: i, n, _ = k.split('|'); top[i] = max(top.get(i, 0), int(n))
def fitted(P, N, T, F0):
    g = np.random.default_rng(1); fn = lambda F: unit(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]))
    def sample(F, n): a = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1) + 1e-12; k = g.choice(len(F), n, p=a / a.sum()); r = np.sqrt(g.random(n)); s = g.random(n); c = np.c_[1 - r, r * (1 - s), r * s]; return k, c, np.einsum('nk,nkd->nd', c, P[F[k]])
    k0, c0, x0 = sample(F0, 40 * len(F0) + 400); k1, c1, x1 = sample(T, 150 * len(T) + 300); d, j = cKDTree(np.c_[x1, .01 * fn(T)[k1]]).query(np.c_[x0, .01 * fn(F0)[k0]]); want = unit(np.einsum('nk,nkd->nd', c0, N[F0[k0]])); u, s = np.unique(T, return_inverse=True); s = s.reshape(-1, 3); t, c = k1[j], c1[j]; n, m = len(t), len(u)
    M = coo_matrix((c.ravel(), (np.repeat(np.arange(n), 3), s[t].ravel())), shape=(n, m)).tocsr(); A = (M.T @ M + .05 * n / m * identity(m)).tocsc(); r = unit(np.c_[tuple(spsolve(A, M.T @ want[:, e] + .05 * n / m * N[u][:, e]) for e in range(3))])[s]; f = fn(T); bad = (r * f[:, None]).sum(2) < .05; r[bad] = N[T][bad]; return r
R = {}
for i, n in top.items():
    p, nn, uv = (z[f'{i}|{n}|{c}'] for c in 'pnu'); q, w = np.unique(np.c_[p.reshape(-1, 3), nn.reshape(-1, 3), uv.reshape(-1, 2)].round(6), axis=0, return_inverse=True); T = w.reshape(-1, 3); X, h = np.unique(q[:, :3], axis=0, return_inverse=True); f = h.reshape(-1)[T]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); N = unit(q[:, 3:6])
    for m, (t, _, _) in qem.ladder(X[None], f[ok], sorted({max(2, round(n * .85 ** k)) for k in range(1, 40)}), 2., None, (), (), T[ok], q[:, 6:], 6 / 1024).items(): R[f'{i}|{m}|p'], R[f'{i}|{m}|n'], R[f'{i}|{m}|u'] = q[t, :3], fitted(q[:, :3], N, t, T[ok]), q[t, 6:]
np.savez(sys.argv[2], **R); print('FOLLOW', {i: sorted(int(k.split('|')[1]) for k in R if k.startswith(i + '|') and k.endswith('p')) for i in top})
