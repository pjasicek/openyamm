"""Step 6: the game mesh. The skin loses eye sockets, mouth cavity and everything hair and clothes hide; the lips lie on one line; then every region is thinned by half edge collapses
(her left half, mirrored; lid edges, lip line, nostrils and the mouth's border are kept). Clothes, rolls, patches, hair and kit follow. Writes work/rig.npz (same keys as rig.py)."""
import json, sys
from collections import defaultdict
from scipy.spatial import cKDTree
from skin import *
import geom as G, dress, hair as HR
ID = face.ID
def inside(F, ring, outer):
    E = defaultdict(list); [E[min(a, b), max(a, b)].append(k) for k, f in enumerate(F) for a, b in zip(f, f[1:] + f[:1])]; W = {(min(a, b), max(a, b)) for a, b in zip(ring, ring[1:] + ring[:1])}; assert all(e in E for e in W); o = set(outer); st = [k for e in W for k in E[e] if not o & set(F[k])]; S_ = set(st)
    while st:
        f = F[st.pop()]
        for a, b in zip(f, f[1:] + f[:1]):
            e = (min(a, b), max(a, b))
            if e not in W: [(S_.add(q), st.append(q)) for q in E[e] if q not in S_]
    return S_
def cage(K):
    """cavities out, lips on one smooth line (as in the accepted women)"""
    X = K.X.copy(); F = [[int(i) for i in f] for f in K.F]; M = K.M; mm = lambda L: [int(M[i]) for i in L]; h, q = ID['HALF'], ID['MOUTH_IN']; drop = inside(F, ID['R1'], ID['B1']) | inside(F, mm(ID['R1']), mm(ID['B1'])) | inside(F, h + mm(h[1:-1])[::-1], q + mm(q)); to = {}; grp = defaultdict(list); [grp[k].append(int(v)) for v, k in list(ID['UP'].items()) + list(ID['LO'].items())]; lo_of = {}
    for k, g in sorted(grp.items()):
        up = [v for v in g if str(v) in ID['UP']]; lo = [v for v in g if str(v) in ID['LO']]
        if k == 7: up, lo = g, []
        r = up[0]; c = X[g].mean(0) if lo or k == 7 else X[up].mean(0); c[1] = X[up][:, 1].mean() + .0005
        if k == 7: c[0] = X[g][:, 0].max() + .0012; c[1] = X[g][:, 1].mean() + .0010
        for v in up: to[v] = r; to[int(M[v])] = int(M[r])
        if lo: lo_of[k] = lo[0]
        for v in lo: to[v] = lo[0]; to[int(M[v])] = int(M[lo[0]])
        X[r] = c; X[M[r]] = c * [-1, 1, 1]; grp[k] = up
    r = [to[grp[k][0]] for k in sorted(grp)]; q = X[r, 0]
    for d in (1, 2): X[r, d] = np.polyval(np.polyfit(q ** 2, X[r, d], 2), q ** 2)
    X[M[r]] = X[r] * [-1, 1, 1]
    for k, v in lo_of.items(): f_ = 1 if k < 6 else .5; X[v] = X[to[grp[k][0]]] + [0, .0021 * f_, .0009 * f_]; X[M[v]] = X[v] * [-1, 1, 1]
    kept = [k for k in range(len(F)) if k not in drop]; f1 = {k: to[g[0]] for k, g in grp.items()}; nb = defaultdict(set); [nb[to.get(a, a)].update((to.get(b, b), to.get(d, d))) for k in kept for d, a, b in zip(F[k][-1:] + F[k][:-1], F[k], F[k][1:] + F[k][:1])]; ce = X[f1[7]].copy(); ar = [i for i in nb if i not in set(to.values()) and np.linalg.norm(X[i] - ce) < .0026 and X[i, 0] > 0]
    for _ in range(2):
        Y = {i: .5 * X[i] + .5 * X[[j for j in nb[i] if j != i]].mean(0) for i in ar}
        for i, y in Y.items(): X[i] = y; X[M[i]] = y * [-1, 1, 1]
    N = [list(dict.fromkeys(to.get(i, i) for i in F[k])) for k in kept]; return X, [f for f in N if len(f) > 2], {to[v] for v in to}
def hidden_vest(K, X):
    """how deep a point lies under the vest (m); negative: bare"""
    a, h = dress.fields_vest(K, X); return np.minimum(a, h)
def skin_low(K, BUD):
    X, F, lips = cage(K); T = np.array([t for f in F for t in ([f] if len(f) == 3 else [[f[0], f[i], f[i + 1]] for i in range(1, len(f) - 1)])]); X[np.abs(X[:, 0]) < 1e-6, 0] = 0
    arm, hand, foot, head = K.of('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'), K.of('wrist', 'finger', 'metacarpal'), K.of('foot', 'toe', 'lowerleg'), K.of('head', 'neck'); z = X[:, 2]
    hv = hidden_vest(K, X); up, hm = dress.fields_legs(K, X); hl = np.minimum(up, hm); HX = HR.Hair(K); rel = X - HX.C; d = unit(rel); az = np.degrees(np.arctan2(d[:, 0], -d[:, 1])) % 360; e = HX.edge(np.concatenate([az - 7, az, az + 7])).reshape(3, -1, 3); ez = np.arcsin(e[..., 2]).max(0); hid_h = (np.arcsin(d[:, 2]) - ez) * .09; earm = np.linalg.norm(target('l-ear-wing-incr')[:NB] + target('r-ear-wing-incr')[:NB], axis=1) > 1e-5
    br = K.X @ np.zeros(3)                                 # under the bracer: forearm of her left arm only
    a, b = RIG.pos[RIG.ix['B_L_Forearm']], RIG.pos[RIG.ix['B_L_Hand']]; t = (X - a) @ (b - a) / ((b - a) @ (b - a)); ub = (X[:, 0] > .2) & (t > .22) & (t < .82) & (arm > .9)
    hide = ((hv > .030) & (arm < .5) & ~((z < 1.165) & (z > 1.06))) | ((hl > .016) & (z > .325) & (z < 1.03) & (arm < .3)) | ((hid_h > .012) & (z > K.eye[2] - .06) & ~earm)
    def tidy(T, hide): return T[~hide[T].all(1)]
    A = np.c_[K.N, K.W]; T0 = tidy(T, hide); half = T0[(X[T0][:, :, 0] > -1e-7).all(1)]; mid = np.nonzero(np.abs(X[:, 0]) < 1e-7)[0]
    # eyes: the rim is closed to a ball cap
    R1 = ID['R1']; keep = R1[::2]; rows = [ID['LIP'][4][::2] + ID['LIP'][4][-1:], ID['LIP'][2][11::2] + ID['LIP'][2][-1:], ID['LIP'][2][:6:2], ID['LID'][2][::3]]; lock = {int(q) for r in rows for q in r} | {int(ID['WING'])} | {int(q) for q in lips} | {int(q) for q in keep}
    wt = np.ones(NB); EZ = K.eye[2]; fc = ss(-.030, -.070, X[:, 1]) * ss(EZ - .118, EZ - .090, z) * ss(EZ + .050, EZ + .030, z); wt += 45 * fc; nl = X[ID['WING']] * [0, 1, 1]; wt += 90 * np.exp(-(np.linalg.norm((X - nl) * [.7, 1, 1], axis=1) / .012) ** 4); wt += 130 * np.exp(-(np.linalg.norm((X - X[R1].mean(0)) * [.75, 1, 1.15], axis=1) / .016) ** 4); mc = K.C[ID['HALF']].mean(0) * [0, 1, 1]; wt += 900 * np.exp(-(np.linalg.norm((X - mc) * [.52, .6, 1.0], axis=1) / .0130) ** 6); wt[earm] += 7; fin = K.of('finger'); wt += 26 * hand + 16 * fin + 7 * K.of('foot') + 14 * K.of('toe') + 170 * K.of(*[f'finger{i}-3' for i in range(1, 6)]) + 30 * K.of('toe1-2', *[f'toe{i}-3' for i in range(2, 6)]); wt += 5 * ss(1.36, 1.40, z) * ss(1.50, 1.46, z) * (arm < .3) + 1.5 * (arm > .3)
    for n in ('B_L_Forearm', 'B_L_Calf', 'B_L_UpperArm'): wt += 3 * np.exp(-(np.linalg.norm(X - RIG.pos[RIG.ix[n]], axis=1) / .07) ** 2)
    reg = np.select([hand[T0].mean(1) > .5, (K.of('foot', 'toe', 'lowerleg')[T0].mean(1) > .5), arm[T0].mean(1) > .5, z[T0].mean(1) > 1.462], [2, 3, 1, 0], 4); reg = reg[(X[T0][:, :, 0] > -1e-7).all(1)]; out = []
    for k, n in enumerate(BUD):                            # region after region; its border is kept as it is until the neighbour has had its turn
        S_ = half[reg == k]; oth = set(np.unique(half[reg != k]).tolist()) if k < 5 else set(); rim = set(np.unique(S_).tolist()) & oth; out.append(G.thin(X, S_, lock | rim, wt, n, mid))
    full = np.vstack(out); n = len(full); seam = set(); nt = sum(BUD); full = G.thin(X, full, lock, wt * np.where(np.isin(np.arange(NB), []), 1, 1), nt - 60, mid); return X, A, full, wt, ub, earm
def eyecap(K, X, A, T):
    """ring of the lid edge -> ball -> front of the eye"""
    used = set(np.unique(T).tolist()); ring = [int(q) for q in ID['R1'] if int(q) in used]; e = K.eye; r = float(np.median(np.linalg.norm(X[ring] - e, axis=1))) - .0002; f = unit(np.array([-.03, -1., -.045])); D_ = unit(X[ring] - e); b = len(X); add = np.vstack([e + unit(D_ * .5 + f * .5) * r, e + f * r]); hw = np.zeros((len(add), A.shape[1])); hw[:, 3 + RIG.ix['B_Head']] = 1; hw[:, :3] = unit(add - e); k = len(ring); E = []
    for q in range(k): j = (q + 1) % k; E += [[ring[q], ring[j], b + j], [ring[q], b + j, b + q], [b + q, b + j, b + k]]
    V = np.vstack([X, add]); o = np.cross(V[E[2][1]] - V[E[2][0]], V[E[2][2]] - V[E[2][0]]); E = [t[::-1] for t in E] if o[1] > 0 else E; return V, np.vstack([A, hw]), np.array(E), r
if __name__ == '__main__':
    K = Skin(0); X, A, T, wt, ub, earm = skin_low(K, [900, 120, 480, 330, 260]); V, B, E, r = eyecap(K, X, A, T); print('skin half', len(T), 'eye', len(E)); m = G.mirror(G.Mesh(V, B, np.vstack([T, E])).compact(), swap); print('skin', len(m.F), [len(l) for l in G.loops(m.F)]); np.savez(P / 'work/cr/skin_low.npz', X=m.X, A=m.A, F=m.F)
    import subprocess
    S2 = m; vs = m.X; f = m.F; H = HR.Hair(K); hv, hf, _ = H.grid(); K1 = Skin(1); o = dress.shells(K1); MV = [vs, hv, o['vest'].X, o['trousers'].X]; MF = [f, hf, o['vest'].F, o['trousers'].F]; C_ = [(.47, .43, .40), (.6, .6, .61), (.30, .36, .30), (.28, .33, .30)]; n = 0; FF, CC = [], []
    for v, q, c in zip(MV, MF, C_): FF.append(q + n); CC.append(np.tile(c, (len(q), 1))); n += len(v)
    v, q, c = np.vstack(MV), np.vstack(FF), np.vstack(CC); fast.save([[fast.draw(v, q, c, a, 0, (0, -.03, 1.60), .32, 700, 2, persp=1.) for a in (0, -45, -90, 180)], [fast.draw(v, q, c, a, 0, (0, 0, .9), 1.8, 700, 2) for a in (0, -45, -90, 180)]], P / 'work/tmp/low.png')
