"""Step 4: the game mesh of the skin: the base mesh without eye sockets, mouth cavity and what hair and bracers hide, both lips welded on one line, thinned on his left
half by half edge collapses (quadric error, weighted by region) and mirrored, so it is exactly symmetric. Lid edges, lip border, nostril rims stay. Every vertex keeps its number
in the base mesh ('cid'), so skin weights need no transfer. Args: triangles wanted for the whole skin. Writes work/low.npz."""
import heapq, json, sys
from collections import defaultdict
import numpy as np
from scipy.spatial import cKDTree
import fast, headgear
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
def hidden(K, X):
    """Skin well under the hair or inside a bracer."""
    h = headgear.Hair(K).covered(X)
    for s, sg in (('.L', 1), ('.R', -1)): A, Bw = K.J['lowerarm01' + s][0], K.J['wrist' + s][0]; ax = Bw - A; t = ((X - A) @ ax) / (ax @ ax); rr = np.linalg.norm(X - A - t[:, None] * ax, axis=1); h |= (t > .50) & (t < .84) & (rr < .07) & (X[:, 0] * sg > .1)
    return h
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
    [(push(a, b), push(b, a)) for a, b in ec]; n = len(T)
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
def eyeball(K, X, M):
    """Eye patches that end on the lid edge: outer ring = the lid's own vertices, then the ball; no gap can open."""
    R = ID['R1']; e = K.J['eye.L'][0]; r = np.linalg.norm(X[R] - e, axis=1).mean() * .985; d = unit(X[R] - e); f = unit(np.array([.06, -1., 0])); out = []
    for k in (1., .45): q = unit(d * k + f * (1 - k)); out.append(e + q * r)
    return np.vstack([out[1], e + f * r]), len(R)
def build(n):
    K = Skin(); X, F, M, lips = cage(K); h = hidden(K, X); F = [f for f in F if not h[f].all()]; T = [t for f in F for t in ([f] if len(f) == 3 else [[f[0], f[i], f[i + 1]] for i in range(1, len(f) - 1)])]; c = X[:, 0]; mid = {i for i in range(NB) if abs(c[i]) < 1e-5}; L = [t for t in T if all(c[i] > -1e-5 for i in t)]; print('triangles', len(T), 'left half', len(L))
    g = lambda *k: K.W[:, [i for i, m in enumerate(K.names) if m.startswith(k)]].sum(1); wt = np.ones(NB); z = X[:, 2]; face = ss(-.045, -.085, X[:, 1]) * ss(K.EZ - .125, K.EZ - .095, z) * ss(K.EZ + .075, K.EZ + .05, z); wt += 70 * face; nl = X[ID['WING']] * [0, 1, 1]; wt += 90 * np.exp(-(np.linalg.norm((X - nl) * [.7, 1, 1], axis=1) / .013) ** 4); wt += 110 * np.exp(-(np.linalg.norm((X - X[ID['R1']].mean(0)) * [.75, 1, 1.15], axis=1) / .017) ** 4); mc_ = K.B[ID['HALF']].mean(0) * [0, 1, 1]; wt += 900 * np.exp(-(np.linalg.norm((X - mc_) * [.52, .6, 1.0], axis=1) / .0135) ** 6); q = np.linalg.norm(target('l-ear-trans-up'), axis=1)[:NB]; wt += 4 * (q > .93 * q.max()); hand = ss(.4, .9, g('wrist', 'finger', 'metacarpal')); wt += 8 * hand; wt *= 1 - .45 * ss(.4, .9, g('foot', 'toe'))
    for s in ('lowerarm01.L', 'lowerleg01.L', 'upperarm01.L', 'upperleg01.L'): wt += 1.2 * np.exp(-(np.linalg.norm(X - K.J[s][0], axis=1) / .07) ** 2)
    lock = set(ID['RIM_U']) | set(ID['R1']) | {ID['WING']} | {i for i in lips if c[i] > -1e-5}; ball, m = eyeball(K, X, M); cost_eye = 3 * m
    keep = ID['R1'][::2]; lock = (lock - set(ID['R1'])) | set(keep); T = thin(X, L, lock, wt, (n - 2 * 3 * len(keep)) // 2, mid)
    # eye patch from what is left of the lid ring, in order
    used = {i for t in T for i in t}; ring = [i for i in ID['R1'] if i in used]; e = K.J['eye.L'][0]; r = np.linalg.norm(X[ID['R1']] - e, axis=1).mean() * .985; f = unit(np.array([.05, -1., .0])); V = list(X); b = len(V); d = unit(X[ring] - e); V += [e + unit(q * .5 + f * .5) * r for q in d]; V.append(e + f * r); k = len(ring); E = []
    for i in range(k): j = (i + 1) % k; E += [[ring[i], ring[j], b + j], [ring[i], b + j, b + i], [b + i, b + j, b + k]]
    V = np.array(V); o = np.cross(V[E[2][1]] - V[E[2][0]], V[E[2][2]] - V[E[2][0]]); E = [t[::-1] for t in E] if o[1] > 0 else E
    A = np.array(T + E); eye_ = np.r_[np.zeros(len(T), int), np.ones(len(E), int)]; u, inv = np.unique(A, return_inverse=True); A = inv.reshape(-1, 3); Vl = V[u]; cid = np.where(u < NB, u, -1); on = np.array([int(i) in mid for i in u]); Vl[on, 0] = 0; nv = len(u); mp = np.where(on, np.arange(nv), 0); mp[~on] = nv + np.arange((~on).sum())
    VV = np.vstack([Vl, Vl[~on] * [-1, 1, 1]]); FF = np.vstack([A, mp[A][:, ::-1]]); cid = np.r_[cid, np.where(cid[~on] >= 0, M[np.maximum(cid[~on], 0)], -1)]; build.lip = np.array(sorted(np.nonzero(np.isin(cid, list(cage.up)))[0], key=lambda i: VV[i, 0])); return K, VV, FF, cid, np.r_[eye_, eye_]
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 8420; K, V, F, cid, eye = build(n); w = ss(.085, .100, np.abs(V[:, 0])) * ss(.150, .140, np.abs(V[:, 0])) * ss(-.020, -.045, V[:, 1]) * ss(.945, .957, V[:, 2]) * ss(.994, .986, V[:, 2]); V = V - normals(V, F) * (.0045 * w)[:, None]; print('sunk under the belt', int((w > .1).sum()), 'vertices')      # the hip's corner under belt and cloth would show through the coarse cloth
    np.savez_compressed(P / 'work/low.npz', V=V, F=F, cid=cid, eye=eye, lip=build.lip); e = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, ct = np.unique(e, axis=0, return_counts=True); print('skin', len(F), 'triangles,', len(V), 'vertices; edges on more than two faces', (ct > 2).sum(), 'open edges', (ct == 1).sum())
    c = V[F].mean(1); hd = c[:, 2] > K.EZ - .11; hn = np.abs(c[:, 0]) > .47; ft = c[:, 2] < .09; print({'head': int(hd.sum()), 'hands': int(hn.sum()), 'feet': int(ft.sum()), 'rest': int((~hd & ~hn & ~ft).sum())})
    import gear; G = {**headgear.all_(K, False), **gear.all_(K, False)}; COL = {**headgear.COL, **gear.COL}; Vv, Ff, col, N, m = [V], [F], [np.where(eye[:, None] == 1, [.7, .7, .66], [.50, .36, .28])], [normals(V, F)], len(V)
    for k, (v, f) in G.items(): f = tri(f); Vv.append(v); Ff.append(f + m); col.append(np.tile(COL[k], (len(f), 1))); m += len(v); N.append(normals(v, f))
    tot = sum(map(len, Ff)); print('whole figure', tot, 'triangles'); Vv, Ff, col, N = map(np.vstack, (Vv, Ff, col, N)); d = lambda az, at, sz, res=700, el=0: fast.draw(Vv, Ff, col, az, el, at, sz, res, 2, N=N); hL = K.J['finger3-2.L'][0]
    HV, Hf, Hc, HN = K.V, K.f, np.tile([.50, .36, .28], (len(K.f), 1)), normals(K.V, K.F1); hh = lambda az, at, sz: fast.draw(HV, Hf, Hc, az, 0, at, sz, 700, 2, N=HN)
    fast.save([[d(az, (0, -.03, 1.545), .20) for az in (0, -40, -90)] + [d(180, (0, -.03, 1.58), .30)], [hh(az, (0, -.03, 1.545), .20) for az in (0, -40, -90)] + [d(a, (0, 0, 1.2), .6) for a in (0,)], [d(20, hL, .20), d(-70, hL, .20), d(110, hL, .20), d(180, (0, 0, 1.2), .6)]], P / 'work/clay/low.png')
