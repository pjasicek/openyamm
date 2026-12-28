"""After panel 1, P7 and P8: cuffs and lower forearms thicker, calf belly lower. The frozen points are moved in place (no face, no UV, no weight changes): reads work/before_panel2/, writes rig.npz and geo_*.npz into work/ and work/frozen/."""
import sys, os, shutil
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator as Pc
P = Path(__file__).resolve().parents[1]; B = P / 'work/before_panel2'; F = P / 'work/frozen'; r = dict(np.load(B / 'rig.npz')); NM = [str(x) for x in r['names']]; ix = {n: i for i, n in enumerate(NM)}; PT = np.array([str(x) for x in r['parts']])[r['part']]
un = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True); mm = lambda ks: (lambda f, a, b: lambda u: f(np.clip(u, a, b)) / 1000)(Pc(*zip(*ks)), ks[0][0], ks[-1][0])
# millimetres outwards along the limb (0 = elbow or knee, 1 = wrist or ankle), seen from the front and from the side
ARM = dict(front=mm([(.15, 0), (.3, .4), (.4, 1.7), (.5, 4.2), (.62, 6.3), (1., 6), (1.06, 5), (1.22, 0)]), side=mm([(.15, 0), (.3, 2), (.4, 4.5), (.5, 7.5), (.62, 9.5), (.70, 8.5), (1., 8.5), (1.06, 5), (1.22, 0)]))
CALF = dict(back=mm([(.03, 0), (.12, 2), (.2, 5), (.3, 13), (.37, 22), (.45, 32), (.51, 37), (.553, 38), (.572, 28.5), (.591, 18.5), (.611, 8.5), (.628, 0)]), front=mm([(.36, 0), (.45, 2), (.51, 5), (.553, 6), (.591, 3), (.628, 0)]), inner=mm([(.08, 0), (.18, -4), (.28, -6), (.35, -3), (.42, 5), (.51, 11), (.553, 11), (.591, 5.5), (.628, 0)]), outer=mm([(.08, 0), (.2, -2), (.28, -3), (.35, -1), (.42, 4), (.51, 8), (.553, 8), (.591, 4), (.628, 0)]))      # after panel 2, Q3: belly lower, depth kept down to the band, less width at the top
def axes(s, a, b): o, e = r['pos'][ix[f'B_{s}_{a}']], r['pos'][ix[f'B_{s}_{b}']]; l = np.linalg.norm(e - o); ax = (e - o) / l; k = 1 if s == 'L' else -1; f = un(np.cross(ax, [0, 1., 0])) * k; g = un(np.cross(ax, [1., 0, 0])); return o, ax, l, f, g
def arm(x, s):
    o, ax, l, f, g = axes(s, 'Forearm', 'Hand'); d = x - o; u = d @ ax / l; q = d - np.outer(d @ ax, ax); n = np.maximum(np.linalg.norm(q, axis=1), 1e-6); a, b = q @ f / n, q @ g / n; m = ARM['front'](u) * a * a + ARM['side'](u) * b * b; return x + q / n[:, None] * (m * np.clip(n / .02, 0, 1))[:, None]
def calf(x, s):
    o, ax, l, f, g = axes(s, 'Calf', 'Foot'); d = x - o; u = d @ ax / l; q = d - np.outer(d @ ax, ax); n = np.maximum(np.linalg.norm(q, axis=1), 1e-6); a, b = q @ f / n, q @ g / n; bk = np.maximum(-b if g[1] < 0 else b, 0) ** 1.3 if False else np.maximum(b * np.sign(g[1]), 0) ** 1.3
    fr_ = np.maximum(-b * np.sign(g[1]), 0) ** 1.3; m = CALF['back'](u) * bk + CALF['front'](u) * fr_ + CALF['inner'](u) * np.maximum(-a, 0) ** 2 + CALF['outer'](u) * np.maximum(a, 0) ** 2; return x + q / n[:, None] * (m * np.clip(n / .02, 0, 1))[:, None]
def geo_n(v):
    """normals of the calf's own surface, points at the same place taken together"""
    f_ = r['f'][np.isin(PT[r['f'][:, 0]], ['Shin.L', 'Shin.R', 'Knee.L', 'Knee.R', 'Thigh.L', 'Thigh.R', 'Leg.L', 'Leg.R'])]; c = np.unique(np.round(r['v0_'] * 2e4).astype(int), axis=0, return_inverse=True)[1].reshape(-1); o = np.zeros((c.max() + 1, 3)); q = np.cross(v[f_[:, 1]] - v[f_[:, 0]], v[f_[:, 2]] - v[f_[:, 0]])
    for i in range(3): a, b, d = v[f_[:, i]], v[f_[:, (i + 1) % 3]], v[f_[:, (i + 2) % 3]]; w = np.arccos(np.clip((un(b - a) * un(d - a)).sum(1), -1, 1)); np.add.at(o, c[f_[:, i]], un(q + 1e-15) * w[:, None])
    return un(o + 1e-12)[c]
def turned(n, a, b):
    """n turned by the turn that brings a to b"""
    x = np.cross(a, b); c = (a * b).sum(1)[:, None]; return un(n * c + np.cross(x, n) + x * (x * n).sum(1)[:, None] / np.maximum(1 + c, 1e-6))
def jac_n(fn, x, n, s, h=5e-4): J = np.stack([(fn(x + e, s) - fn(x - e, s)) / (2 * h) for e in np.eye(3) * h], -1); return un(np.einsum('nji,nj->ni', np.linalg.inv(J), n))
fore = r['w'][:, [ix[f'B_{s}_{j}'] for s in 'LR' for j in ('Forearm', 'ForearmTwist', 'Elbow', 'Hand')]].sum(1); V0, N0 = r['v'].copy(), r['n'].copy(); V1, sel = V0.copy(), {}
for s in 'LR':
    for fn, pn in ((arm, ('Forearm.' + s, 'Bracer.' + s, 'Hand.' + s)), (calf, ('Shin.' + s, 'Knee.' + s))): m = np.isin(PT, pn); V1[m] = fn(V0[m], s); r['n'][m] = jac_n(fn, V0[m], N0[m], s); sel[fn, s] = m
def fair(s):
    """Q3: the few points of the lower calf move a little (outwards and along the shin) until its surface has no folds, with the wanted widths; the rim under the band stays"""
    from scipy.optimize import minimize
    o, ax, l, f, g = axes(s, 'Calf', 'Foot'); c = np.unique(np.round(V0 * 2e4).astype(int), axis=0, return_inverse=True)[1].reshape(-1); T = c[r['f'][np.isin(PT[r['f'][:, 0]], ['Shin.' + s, 'Knee.' + s])]]; first = np.unique(c, return_index=True)[1]; Y = V1[first].copy(); u = ((V0[first] - o) @ ax) / l; used = np.unique(T); mv = used[(u[used] > .39) & (u[used] < .62)]; T = T[(u[T] > .25).all(1) & (u[T].min(1) < .64)]
    E = {}
    for i, (a, b, d) in enumerate(T):
        for e in ((a, b), (b, d), (d, a)): E.setdefault(tuple(sorted(e)), []).append(i)
    E2 = np.array([v for v in E.values() if len(v) == 2]); kk = np.array([k for k, v in E.items() if len(v) == 2]); d = Y[mv] - o; q = d - np.outer(d @ ax, ax); rad = un(q); ed = np.unique(np.sort(np.vstack([T[:, :2], T[:, 1:], T[:, [2, 0]]]), 1), axis=0); want = dict(zip((.42, .47, .51, .56), ((143, 149), (143, 148), (141, 146), (134, 137))))      # mm: depth, width
    def pos_(x): y = Y.copy(); y[mv] = Y[mv] + rad * x[:len(mv), None] + ax * x[len(mv):, None]; return y
    def cost(x):
        y = pos_(x / 1000); n = un(np.cross(y[T[:, 1]] - y[T[:, 0]], y[T[:, 2]] - y[T[:, 0]]) + 1e-12); le = np.linalg.norm(y[kk[:, 0]] - y[kk[:, 1]], axis=1); w = n[E2[:, 0]]; z = n[E2[:, 1]]; bend = 1 - (w * z).sum(1); mid = y[T].mean(1); conc = np.maximum(((mid[E2[:, 1]] - mid[E2[:, 0]]) * w).sum(1), 0); c_ = 40 * (le * bend).sum() + 400 * conc.sum(); uu = (y - o) @ ax / l; A, B_ = (y - o) @ f * 1000, (y - o) @ g * 1000
        for at, (dep, wid) in want.items():
            i, j = ed.T; m = (uu[i] - at) * (uu[j] - at) < 0; i, j = i[m], j[m]; t = (at - uu[i]) / (uu[j] - uu[i]); a, b = A[i] * (1 - t) + A[j] * t, B_[i] * (1 - t) + B_[j] * t; k_ = 4 if at > .54 else 1; c_ += k_ * (.006 * (np.ptp(b) - dep) ** 2 + .004 * (np.ptp(a) - wid) ** 2)
        return c_ + .002 * (x[:len(mv)] ** 2).sum() + .01 * (x[len(mv):] ** 2).sum()
    x = np.zeros(2 * len(mv)); k0 = cost(x); q_ = minimize(cost, x, method='L-BFGS-B', bounds=[(-16, 16)] * len(mv) + [(-9, 9)] * len(mv), options=dict(maxiter=150, maxfun=60000)); y = pos_(q_.x / 1000); print('fair', s, len(mv), 'points, cost', round(k0, 2), '->', round(q_.fun, 2), 'most mm', np.abs(q_.x).max().round(1)); m = np.isin(PT, ['Shin.' + s, 'Knee.' + s]) & np.isin(c, mv); V1[m] = y[c[m]]
for s in 'LR': fair(s)
# P15: the cut-off end of the beard gets a round tip: the last ring is drawn together, its middle comes forward
RING, MID = np.arange(1190, 1198), 1199; assert (PT[np.r_[RING, MID]] == 'Beard').all(); oB = r['pos'][ix['B_Beard']]; aB = un(r['pos'][ix['B_Beard1']] - oB); cB = V0[RING].mean(0); radB = un(V0[RING] - cB); V1[RING] = cB + (V0[RING] - cB) * .60 - aB * .0005; V1[MID] = cB + aB * .0085
NB = dict(zip(RING.tolist(), un(radB * .62 + aB * .78))) | {MID: aB}; r['n'][list(NB)] = np.array(list(NB.values()))
r['v0_'] = V0; GA, GB = geo_n(V0), geo_n(V1); del r['v0_']; CA = sel[calf, 'L'] | sel[calf, 'R']; r['n'][CA] = turned(N0[CA], GA[CA], GB[CA])
r['v'] = V1; print('moved', int((np.abs(V1 - V0).max(1) > 1e-6).sum()), 'of', len(V0), 'most mm', round(1000 * np.linalg.norm(V1 - V0, axis=1).max(), 1))
def save(to_, **k): t = Path(str(to_) + '.new.npz'); np.savez(t, **k); os.replace(t, to_)
for d in (P / 'work', F): save(d / 'rig.npz', **r)
for w in ('Body', 'Head'):
    q = dict(np.load(B / f'geo_{w}.npz')); i, ri = q['f'].reshape(-1), q['ri'].reshape(-1); v = q['v'].copy(); old = v[i].copy(); assert np.abs(V0[ri] - old).max() < 5e-5; v[i] = np.where((np.abs(V1 - V0).max(1) > 1e-6)[ri][:, None], V1[ri], v[i]); q['v'] = v; n = q['n'].reshape(-1, 3).copy()
    for (fn, s), m in sel.items():
        k = m[ri]
        if k.any(): n[k] = turned(n[k], GA[ri[k]], GB[ri[k]]) if fn is calf else jac_n(fn, old[k], n[k], s)
    for z, k in enumerate(ri.tolist()):
        if k in NB: n[z] = NB[k]
    q['n'] = n.reshape(q['n'].shape); [save(d / f'geo_{w}.npz', **q) for d in (P / 'work', F)]
