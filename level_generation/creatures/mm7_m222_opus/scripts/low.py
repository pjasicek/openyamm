"""Step 4: the game mesh of skin and clothes. The shells of dress.py are cut from the cage and thinned by half edge collapses (quadric error, weighted by region); what is
symmetric is thinned on her left half and mirrored. Head: without eye sockets, mouth cavity and what helmet and hair hide, the lips on one line, lid edges, lip border and nostril
rims kept. Every vertex carries its rig weights from the cage. Writes work/low.npz: V, N (skin normals), W, F, part, parts, eye."""
import heapq, json, sys
from collections import defaultdict
import numpy as np
from scipy.spatial import cKDTree
import dress, fast, headgear, weights as rigw
from shapes import *
ID = json.loads((P / 'scripts/face_ids.json').read_text())
def inside(F, ring, outer):
    """Faces enclosed by a closed ring: flood from the side that does not touch `outer`."""
    E = defaultdict(list); [E[min(a, b), max(a, b)].append(k) for k, f in enumerate(F) for a, b in zip(f, f[1:] + f[:1])]; W = {(min(a, b), max(a, b)) for a, b in zip(ring, ring[1:] + ring[:1])}; assert all(e in E for e in W), 'ring is no edge loop'
    o = set(outer); st = [k for e in W for k in E[e] if not o & set(F[k])]; S = set(st)
    while st:
        f = F[st.pop()]
        for a, b in zip(f, f[1:] + f[:1]):
            e = (min(a, b), max(a, b))
            if e not in W: [(S.add(q), st.append(q)) for q in E[e] if q not in S]
    return S
def cage(K):
    X = K.B.copy(); F = [[int(i) for i in f] for f in K.F]; M = K.M; print('symmetric to mm', (1000 * np.abs(X - X[M] * [-1, 1, 1]).max()).round(4)); mm = lambda L: [int(M[i]) for i in L]; h, q = ID['HALF'], ID['MOUTH_IN']; drop = inside(F, ID['R1'], ID['B1']) | inside(F, mm(ID['R1']), mm(ID['B1'])) | inside(F, h + mm(h[1:-1])[::-1], q + mm(q)); to = {}; grp = defaultdict(list); [grp[k].append(int(v)) for v, k in list(ID['UP'].items()) + list(ID['LO'].items())]
    lo_of = {}                                             # the two lips stay apart: the upper one ends on the line, the lower one goes on behind it; so the line is crisp and nothing is seen through
    for k, g in sorted(grp.items()):
        up = [v for v in g if str(v) in ID['UP']]; lo = [v for v in g if str(v) in ID['LO']]
        if k == 7: up, lo = g, []                          # the corner is one point
        r = up[0]; c = X[g].mean(0) if lo or k == 7 else X[up].mean(0); c[1] = X[up][:, 1].mean() + .0005
        if k == 7: c[0] = X[g][:, 0].max() + .0012; c[1] = X[g][:, 1].mean() + .0010         # it keeps the width of the mouth
        for v in up: to[v] = r; to[int(M[v])] = int(M[r])
        if lo: lo_of[k] = lo[0]
        for v in lo: to[v] = lo[0]; to[int(M[v])] = int(M[lo[0]])
        X[r] = c; X[M[r]] = c * [-1, 1, 1]; grp[k] = up
    r = [to[grp[k][0]] for k in sorted(grp)]; q = X[r, 0]        # one smooth curve
    for d in (1, 2):
        w = np.polyfit(q ** 2, X[r, d], 2); X[r, d] = np.polyval(w, q ** 2)
    X[M[r]] = X[r] * [-1, 1, 1]
    for k, v in lo_of.items(): f_ = 1 if k < 6 else .5; X[v] = X[to[grp[k][0]]] + [0, .0021 * f_, .0009 * f_]; X[M[v]] = X[v] * [-1, 1, 1]
    N = []; kept = [k for k in range(len(F)) if k not in drop]; f1 = {k: to[g[0]] for k, g in grp.items()}
    nb = defaultdict(set); [nb[to.get(a, a)].update((to.get(b, b), to.get(d, d))) for k in kept for d, a, b in zip(F[k][-1:] + F[k][:-1], F[k], F[k][1:] + F[k][:1])]; ce = X[f1[7]].copy(); ar = [i for i in nb if i not in set(to.values()) and np.linalg.norm(X[i] - ce) < .0026 and X[i, 0] > 0]
    for _ in range(2):                                     # the folds round the corner of the mouth are smaller than a pixel and tear when thinned
        Y = {i: .5 * X[i] + .5 * X[[j for j in nb[i] if j != i]].mean(0) for i in ar}
        for i, y in Y.items(): X[i] = y; X[M[i]] = y * [-1, 1, 1]
    for k in kept: f = list(dict.fromkeys(to.get(i, i) for i in F[k])); N.append(f) if len(f) > 2 else None
    print('faces', len(F), 'cavities out', len(drop), 'left', len(N)); cage.up = {i for x in f1.values() for i in (x, int(M[x]))}; return X, N, M, {to[v] for v in to}
def thin(X, T, lock, wt, target_, mid):
    """Half edge collapses on triangles T until target_ remain. mid: vertices on the mirror plane may only slide along it."""
    T = [list(t) for t in T]; al = [True] * len(T); vt = defaultdict(set); [vt[i].add(k) for k, t in enumerate(T) for i in t]; Q = defaultdict(lambda: np.zeros((4, 4)))
    def pl(t): n = np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]]); a = np.linalg.norm(n); return n / (a + 1e-18), a / 2
    ec = defaultdict(list)
    for t in T:
        n, a = pl(t); p = np.r_[n, -n @ X[t[0]]]; q = np.outer(p, p) * a; [Q.__setitem__(i, Q[i] + q) for i in t]; [ec[min(x, y), max(x, y)].append((x, y, n)) for x, y in zip(t, t[1:] + t[:1])]
    bd = set()
    for (a, b), l in ec.items():                           # open edges are held by upright planes
        if len(l) == 1:
            x, y, n = l[0]; e = X[y] - X[x]; m = np.cross(e, n); m /= np.linalg.norm(m) + 1e-18; p = np.r_[m, -m @ X[x]]; q = np.outer(p, p) * (e @ e) * 12; Q[a] = Q[a] + q; Q[b] = Q[b] + q; bd |= {a, b}
    ver = defaultdict(int); hp = []; nb = lambda i: {j for k in vt[i] for j in T[k]} - {i}
    def cost(a, b): p = np.r_[X[b], 1.]; l = X[a] - X[b]; return (max(p @ (Q[a] + Q[b]) @ p, 0) + 2.2e-6 * (l @ l) * wt[a] ** .5 * .012) * wt[a]
    def push(a, b):
        if a in lock or (a in mid and b not in mid) or (a in bd and b not in bd): return
        heapq.heappush(hp, (cost(a, b), a, b, ver[a], ver[b]))
    [(push(a, b), push(b, a)) for a, b in ec]; n = len(T); wt = np.asarray(wt)
    while n > target_ and hp:
        c, a, b, x, y = heapq.heappop(hp)
        if ver[a] != x or ver[b] != y or not vt[a] or not vt[b]: continue
        sh = vt[a] & vt[b]
        if not sh or len(nb(a) & nb(b)) != len(sh): continue
        ok = True
        for k in vt[a] - sh:
            t = T[k]; n0, a0 = pl(t); t2 = [b if i == a else i for i in t]; n1, a1 = pl(t2); L = max(np.sum((X[t2[i]] - X[t2[i - 1]]) ** 2) for i in range(3))
            if n0 @ n1 < .35 or a1 < .055 * L: ok = False; break
        if not ok: continue
        for k in sh: al[k] = False; n -= 1; [vt[i].discard(k) for i in T[k]]
        for k in list(vt[a]): T[k] = [b if i == a else i for i in T[k]]; vt[b].add(k)
        vt[a] = set(); Q[b] = Q[b] + Q[a]; ver[b] += 1; ver[a] += 1; [(push(b, j), push(j, b)) for j in nb(b)]
    return [t for t, o in zip(T, al) if o]
HEAD, BUDGET = 2150, {'collar': 100, 'mail': 930, 'sash': 120, 'rag': 56, 'belly': 170, 'arm_L': 110, 'arm_R': 60, 'trunks': 300, 'thigh': 100, 'wrap': 510, 'glove': 1300}
SYM = {'collar', 'sash', 'belly', 'trunks', 'thigh', 'wrap', 'glove'}
def reduce(m, n, sym, wt, lock=()):
    """Thinned copy of a shell: (index of the kept points, triangles); a symmetric one is thinned on the left half, the mirrored half comes back as a second set."""
    X = m.X; T = m.F[(X[m.F][:, :, 0] > -1e-6).all(1)] if sym else m.F; mid = set(np.nonzero(np.abs(X[:, 0]) < 1e-6)[0].tolist()) if sym else set(); return np.array(thin(X, [[int(i) for i in t] for t in T], set(lock), wt, n // 2 if sym else n, mid))
def finish(X, N, W, T, sym, K, nw):
    u, inv = np.unique(T, return_inverse=True); T = inv.reshape(-1, 3); X, N, W = X[u], N[u], W[u][:, nw:]
    if not sym: return X, N, W, T
    on = np.abs(X[:, 0]) < 1e-6; X[on, 0] = 0; k = len(X); mp = np.where(on, np.arange(k), 0); mp[~on] = k + np.arange((~on).sum()); sw = finish.swap; return np.vstack([X, X[~on] * [-1, 1, 1]]), np.vstack([N, N[~on] * [-1, 1, 1]]), np.vstack([W, W[~on][:, sw]]), np.vstack([T, mp[T][:, ::-1]])
def head(K, nw, n):
    X, F, M, lips = cage(K); T = np.array([t for f in F for t in ([f] if len(f) == 3 else [[f[0], f[i], f[i + 1]] for i in range(1, len(f) - 1)])]); T = T[(X[T][:, :, 0] > -1e-5).all(1) & (X[T][:, :, 2] > 1.2).all(1) & (K.barm[T] < .3).all(1)]; fl = dress.Fields(K, X, K.W); m = dress.Mesh(X, normals(K.B, K.F), K.W, T).clip(fl.neck + .008); V = m.X; back = np.degrees(np.abs(np.arctan2(V[:, 0], -V[:, 1]))); c = headgear.C0(K); hid = (V[:, 2] > c[2] + .036) | ((V[:, 1] > .034) & (V[:, 2] > K.EZ - .060)); m.F = m.F[~hid[m.F].all(1)]
    d, i = cKDTree(V).query(X[:NB]); at = {int(k): int(i[k]) for k in np.nonzero(d < 1e-9)[0]}; g = lambda L: [at[int(q)] for q in L if int(q) in at]; z = V[:, 2]; EZ = K.EZ; wt = np.ones(len(V)); face = ss(-.055, -.085, V[:, 1]) * ss(EZ - .115, EZ - .088, z) * ss(EZ + .055, EZ + .035, z); wt += 70 * face; nl = X[ID['WING']] * [0, 1, 1]; wt += 90 * np.exp(-(np.linalg.norm((V - nl) * [.7, 1, 1], axis=1) / .012) ** 4); wt += 110 * np.exp(-(np.linalg.norm((V - X[ID['R1']].mean(0)) * [.75, 1, 1.15], axis=1) / .016) ** 4); mc_ = K.B[ID['HALF']].mean(0) * [0, 1, 1]; wt += 900 * np.exp(-(np.linalg.norm((V - mc_) * [.52, .6, 1.0], axis=1) / .0130) ** 6); ear = np.zeros(NB); ear[:] = K.bear; wt[g(np.nonzero(K.bear)[0])] += 6
    R1 = g(ID['R1']); keep = R1[::2]; rows = [ID['LIP'][4][::2] + ID['LIP'][4][-1:], ID['LIP'][2][11::2] + ID['LIP'][2][-1:], ID['LIP'][2][:6:2], ID['LID'][2][::3]]; lock = {q for r in rows for q in g(r)} | set(g([ID['WING']])) | {at[int(q)] for q in lips if int(q) in at} | set(keep); mid = set(np.nonzero(np.abs(V[:, 0]) < 1e-5)[0].tolist()); T = thin(V, [[int(q) for q in t] for t in m.F], lock, wt, (n - 2 * 3 * len(keep)) // 2, mid); used = {i_ for t in T for i_ in t}; ring = [q for q in R1 if q in used]
    e, r = headgear.ball(K); f = np.array([0, -1., 0]); b = len(V); D = unit(V[ring] - e); hw = np.zeros((1, m.W.shape[1])); hw[0, nw + K.ix['B_Head']] = 1; add = np.vstack([e + unit(D * .5 + f * .5) * r, e + f * r]); V = np.vstack([V, add]); N = np.vstack([m.N, unit(add - e)]); W = np.vstack([m.W, np.repeat(hw, len(add), 0)]); k = len(ring); E = []
    for q in range(k): j = (q + 1) % k; E += [[ring[q], ring[j], b + j], [ring[q], b + j, b + q], [b + q, b + j, b + k]]
    o = np.cross(V[E[2][1]] - V[E[2][0]], V[E[2][2]] - V[E[2][0]]); E = [t[::-1] for t in E] if o[1] > 0 else E; W[ring] = np.repeat(hw, k, 0); a = finish(V, N, W, np.array(T + E), True, K, nw); ey = np.r_[np.zeros(len(T), int), np.ones(len(E), int)]; return (*a, np.r_[ey, ey])
def build(verbose=True):
    K = Skin(); K.barm = K.of(K.W, 'upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); J, Pa, H, T, ix, B = rigw.clothe(K); K.ix = ix; nw = K.nw; finish.swap = [ix[n.replace('_L', '_#').replace('_R', '_L').replace('_#', '_R')] if ('_L' in n or '_R' in n) else i for i, n in enumerate(J)]; o = {}; X, N, W, F, ey = head(K, nw, HEAD); o['head'] = (X, N, W, F); S = dress.shells(K, False)
    for k, m in S.items():
        if k == 'head': continue
        wt = np.ones(len(m.X)); W_ = m.W; g = lambda *q: K.of(W_, *q); hand = ss(.4, .9, g('wrist', 'finger', 'metacarpal')); wt += 10 * hand + 8 * ss(.4, .9, g('finger'))
        for s in ('lowerarm01.L', 'lowerarm01.R', 'lowerleg01.L', 'lowerleg01.R', 'upperarm01.L', 'upperarm01.R'): wt += 1.6 * np.exp(-(np.linalg.norm(m.X - K.J[s][0], axis=1) / .07) ** 2)
        Tn = reduce(m, BUDGET[k], k in SYM, wt); m.W = m.W.copy(); off = np.c_[m.N, m.off]; X, N, W, F = finish(m.X, off, m.W, Tn, k in SYM, K, nw) if False else fin4(m, Tn, k in SYM, K, nw)
        if k in HEM: X, N, W, F = dress.hem(X, N[:, :3], W, F, *HEM[k], N[:, 3])
        o[k] = (X, N[:, :3], W, F)
    return K, J, Pa, H, T, o, ey
def fin4(m, T, sym, K, nw):
    """finish() that also carries the stand-off as a fourth column of N."""
    u, inv = np.unique(T, return_inverse=True); T = inv.reshape(-1, 3); X, N, W = m.X[u].copy(), np.c_[m.N, m.off][u], m.W[u][:, nw:]
    if not sym: return X, N, W, T
    on = np.abs(X[:, 0]) < 1e-6; X[on, 0] = 0; k = len(X); mp = np.where(on, np.arange(k), 0); mp[~on] = k + np.arange((~on).sum()); return np.vstack([X, X[~on] * [-1, 1, 1]]), np.vstack([N, N[~on] * [-1, 1, 1, 1]]), np.vstack([W, W[~on][:, finish.swap]]), np.vstack([T, mp[T][:, ::-1]])
HEM = {'mail': (.0032, .026), 'trunks': (.0032, .014), 'collar': (.0024, .009), 'sash': (.0022, .010), 'rag': (.0022, .012), 'wrap': (.0020, .005)}
if __name__ == '__main__':
    K, J, Pa, H, T, o, ey = build(); V, N, W, F, part, eye, n = [], [], [], [], [], [], 0
    for i, (k, (x, nn, w, f)) in enumerate(o.items()): V.append(x); N.append(nn); W.append(w); F.append(f + n); part.append(np.full(len(x), i)); eye.append(ey if k == 'head' else np.zeros(len(f), int)); n += len(x)
    F = np.vstack(F); np.savez_compressed(P / 'work/low.npz', V=np.vstack(V), N=np.vstack(N), W=np.vstack(W), F=F, part=np.concatenate(part), parts=np.array(list(o)), eye=np.concatenate(eye)); print({k: len(f) for k, (x, nn, w, f) in o.items()}, 'sum', len(F))
