"""Step 8b: the mantle of a one-shot as real cloth on the finished body motion, only as the wish for fit.py. A sheet of points and springs (outer layer) is carried by collar and shoulders, falls, slides and is pushed by arms, body, head and
floor in 24 small steps a frame, so the cloth never jumps to the other side of an arm. drape.py <clip> -> work/tmp/drape_<clip>.npz (X: every point of the mantle, frames x points x 3)"""
import sys, os
import fit
from fit import *
name = sys.argv[1]; DA, SQ = (3., .12) if name == 'Death' else (5., .25); SUB = int(os.environ.get('SUB', 24)); IT = int(os.environ.get('IT', 14)); MU = float(os.environ.get('MU', .45)); R, p = d[name + '|R'], d[name + '|p']; n = len(R); S = r.skin(R, p); X0 = XR[MV]; nw = wel.max() + 1
G_ = [ix[x] for x in NM if 'Mantle' in x]; free = np.clip((W[:, G_].sum(1) - .06) / .30, 0, 1); free = np.maximum(free, np.clip((W[:, J].sum(1) - .06) / .30, 0, 1)); hold = np.zeros(nw); np.maximum.at(hold, wel, HOLD); inv = np.zeros(nw); np.maximum.at(inv, wel, free); inv[inv < .03] = 0; inv[np.setdiff1d(np.arange(nw), wel[MF])] = 0
avg = lambda A: np.stack([np.bincount(wel, A[:, c], nw) for c in range(3)], 1) / np.bincount(wel, minlength=nw)[:, None]
x0 = avg(X0); T_ = wel[MF]; T_ = T_[(T_[:, 0] != T_[:, 1]) & (T_[:, 1] != T_[:, 2]) & (T_[:, 0] != T_[:, 2])]; E = np.unique(np.sort(np.vstack([T_[:, [0, 1]], T_[:, [1, 2]], T_[:, [2, 0]]]), 1), axis=0); op2 = defaultdict(list); [op2[tuple(sorted((t[a], t[(a + 1) % 3])))].append(t[(a + 2) % 3]) for t in T_ for a in range(3)]
Bn = np.array([v for v in op2.values() if len(v) == 2 and v[0] != v[1]]); from scipy.spatial import cKDTree
pr_ = cKDTree(x0).query_pairs(.013, output_type='ndarray'); EE = np.vstack([E, Bn, pr_]); kd = np.r_[np.ones(len(E)), np.full(len(Bn), .10), np.full(len(pr_), 1.)]; l0 = np.linalg.norm(x0[EE[:, 0]] - x0[EE[:, 1]], axis=1); isE = np.r_[np.ones(len(E)), np.zeros(len(Bn)), np.ones(len(pr_))] > 0
SI2 = wel[SI]; cnt = lambda i, w: np.bincount(i.ravel(), w.ravel(), nw); print(name, 'points', nw, 'free', int((inv > 0).sum()), 'springs', len(EE), 'samples', len(SI2)); BFH = np.vstack([BF, HF]); sk = np.stack([avg(S[f][MV]) for f in range(n)]); x = sk[0].copy(); v = np.zeros_like(x); out = [x.copy()]; h = 1 / 30 / SUB; wmin = inv[:, None]
want = np.clip(D0, 0., .006); deep = []
for f in range(1, n):
    dm = 0
    for k in range(1, SUB + 1):
        a, a0 = k / SUB, (k - 1) / SUB; Y, Y0 = S[f - 1] * (1 - a) + S[f] * a, S[f - 1] * (1 - a0) + S[f] * a0; pin = sk[f - 1] * (1 - a) + sk[f] * a; pin0 = sk[f - 1] * (1 - a0) + sk[f] * a0; xp = x.copy(); v[:, 2] -= 9.81 * h; v *= np.exp(-DA * h); x = x + v * h * (inv > 0)[:, None]; x += (pin - pin0) * (1 - inv)[:, None] * (inv > 0)[:, None]; x[inv == 0] = pin[inv == 0]; Tr = Tree(Y, BFH)
        for it in range(IT):
            dl = x[EE[:, 1]] - x[EE[:, 0]]; L = np.linalg.norm(dl, axis=1); c = (L - l0) * kd * np.where(L > l0, 1., SQ); wi, wj = inv[EE[:, 0]], inv[EE[:, 1]]; g = (c / np.maximum(L, 1e-6) / np.maximum(wi + wj, 1e-6))[:, None] * dl; D = np.stack([np.bincount(EE[:, 0], g[:, q] * wi, nw) - np.bincount(EE[:, 1], g[:, q] * wj, nw) for q in range(3)], 1); N_ = np.bincount(EE.ravel(), np.tile(kd[:, None], 2).ravel(), nw); x += D * (1.6 / np.maximum(N_, 1))[:, None] * (inv > 0)[:, None] * 1.5
            x += (pin - x) * np.maximum((1 - inv) ** 2 * .25, .035 * hold * (inv > 0))[:, None]      # near collar and shoulder seam the cloth stays with its carrier
            if it % 2 == 0 or it == IT - 1:
                q = np.einsum('sk,skc->sc', SB, x[SI2]); dd, i, near, bw, nn = Tr.near(q, .06); u = q - near; pr = (u * nn).sum(1); so = np.where(pr < 0, -1., 1.); vv = so * dd; on = (i >= 0) & (vv < want) & ((pr > 0) | (-pr > .5 * dd))
                C = np.zeros_like(x); Wt = np.zeros(nw)
                if on.any():
                    dr = np.where((dd > 4e-4)[:, None], so[:, None] * u / np.maximum(dd, 1e-9)[:, None], nn)[on]; ne = (want - vv)[on]; t = BFH[i[on]]; mv = np.einsum('sk,skc->sc', bw[on], Y[t] - Y0[t]); qp = np.einsum('sk,skc->sc', SB[on], xp[SI2[on]]); sl_ = mv - (q[on] - qp); sl_ -= (sl_ * dr).sum(1)[:, None] * dr; go = dr * ne[:, None] + MU * sl_ * np.minimum(1, ne * 400)[:, None]; wb = SB[on] ** 2 * (inv[SI2[on]] > 0); den = np.maximum((SB[on] ** 2 * inv[SI2[on]]).sum(1), .08); dm = max(dm, ne.max()) if it == IT - 1 else dm
                    I_ = SI2[on]; ww = SB[on] * np.minimum(1, ne * 1000 + .05)[:, None]
                    for q_ in range(3): C[:, q_] = cnt(I_, ww * (go[:, q_] / den)[:, None] * SB[on].clip(.15))
                    Wt = cnt(I_, ww); x += C / np.maximum(Wt, 1e-9)[:, None] * np.where(inv > 0, np.sqrt(inv), 0)[:, None] * 1.0
                if name == 'Death': x[:, 2] = np.where(inv > 0, np.maximum(x[:, 2], .006), x[:, 2])
        v = (x - xp) / h; sp = np.linalg.norm(v, axis=1); v *= np.minimum(1, 6 / np.maximum(sp, 1e-6))[:, None]
    out.append(x.copy()); deep.append(round(dm * 1e3))
out = np.array(out); L = np.linalg.norm(out[:, E[:, 0]] - out[:, E[:, 1]], axis=2) / np.linalg.norm(x0[E[:, 0]] - x0[E[:, 1]], axis=1); print('short of clear mm by frame', deep); print('edges', np.percentile(L, [1, 50, 99]).round(2), 'fastest point mm a frame', round(float(np.linalg.norm(np.diff(out, axis=0), axis=2).max() * 1e3)))
np.savez(P / f'work/tmp/drape_{name}.npz', X=out[:, wel])
