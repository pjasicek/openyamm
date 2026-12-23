"""drop.py: how the bow falls in Death: tries the moment she lets go, fall time, sideways arc and resting place, and keeps the way that stays furthest from her mesh. Prints values for clips.py (DROP)."""
import itertools
from motion import *
from scipy.spatial import cKDTree
from arrow import bowcloud
c = np.load(P / 'work/clips.npz'); R, p = c['Death|R'], c['Death|p']; HL, BO = ix['B_L_Hand'], ix['Bow']; n = len(R); t = np.arange(n) / 30; off = BR[HL].T @ (Bp[BO] - Bp[HL]); bih = BR[HL].T @ BR[BO]; F = FC[~isp('String')[FC].any(1)]
hand = W[:, [i for i, x in enumerate(NM) if x.startswith('B_L_Finger') or x == 'B_L_Hand']].sum(1) > .3; T0, T1 = [], []
for f in range(n): v = skin(R[f:f + 1], p[f:f + 1])[0]; a, b = F[~hand[F].any(1)], F; T0.append(cKDTree(np.concatenate([v[np.unique(a)], v[a].mean(1)]))); T1.append(cKDTree(np.concatenate([v[np.unique(b)], v[b].mean(1)])))
bc = bowcloud()[::3]; bv = np.load(P / 'work/bow.npz')['v']; res = []
for k, T, bx, bz, lx, ly, yaw in itertools.product((10, 12, 14), (.30, .38, .46), (0, .15, .30), (0, .15), (.42, .50, .58), (-.85, -.62, -.40), (.35, 0, -.35)):
    H = R[:, HL] @ bih; G = p[:, HL] + np.einsum('nij,j->ni', R[:, HL], off); z_ = unit(np.array([yaw, -1, 0])); y_ = np.cross(Z, z_); y_ = y_ * (1 if y_ @ H[k][:, 1] > 0 else -1); Bf = np.stack([np.cross(y_, z_), y_, z_], -1); u = np.clip((t - t[k]) / T, 0, 1); f_ = t > t[k]; B = H.copy(); B[f_] = slerpR(np.repeat(H[k][None], n, 0), np.repeat(Bf[None], n, 0), ss(0, 1, u))[f_]
    q = G[k] + (np.array([lx, ly, .013]) - G[k]) * np.stack([u * (1.6 - .6 * u)] * 2 + [u ** 2], 1) + np.outer(np.sin(math.pi * u), [bx, 0, bz]); G = np.where(f_[:, None], q, G); lo = np.einsum('nij,vj->nvi', B, bv)[..., 2].min(1) + G[:, 2]; G[:, 2] += np.where(f_, np.maximum(0, .003 - lo), 0); m = 9.
    for f in range(k + 1, min(n, k + 16)):
        d = (T0 if f < k + 4 else T1)[f].query(bc @ B[f].T + G[f], distance_upper_bound=.2)[0].min(); m = min(m, d)
        if m < .004: break
    res.append((m if np.isfinite(m) else .2, k, T, bx, bz, lx, ly, yaw))
res.sort(key=lambda r: -r[0] + .02 * r[3] + .02 * r[4]); print('DROP now', n)
for r in res[:10]: print('DROP', round(r[0] * 1000), 'mm', r[1:])
