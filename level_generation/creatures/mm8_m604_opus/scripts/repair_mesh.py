"""After STOP B, points 1, 2 and 4: flat locks of hair on the old charts, the four old holes of the mantle closed and eight torn ones cut inside the old charts, the rough plaits in the detailed mesh.
Reads work/stopB_state (never changed) and work/gear_{lo,hi,at}.npz of the new gear.py; writes work/frozen/{rig,geo_Body,geo_Head,high}.npz and work/rig.npz. All other corners keep their UVs. Holes in (u, v) of the mantle -> work/mantle_holes.npz."""
import shutil, sys
from collections import Counter
from geo import *
import json
S = P / 'work/stopB_state'; O = P / 'work/frozen'; g = dict(np.load(S / 'rig.npz', allow_pickle=True)); parts = [str(x) for x in g['parts']]; V, F, W, pt = g['v'].astype(float), g['f'].astype(int), g['w'].astype(float), g['part']; N0 = len(V); names = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(names)}
asp = np.array([.0052, .30]); at = np.load(P / 'work/gear_at.npz'); gb, gh = dict(np.load(S / 'geo_Body.npz')), dict(np.load(S / 'geo_Head.npz'))
# ---- hair: same points and faces, new places
im = np.flatnonzero(pt == parts.index('Hair')); hv, hf, _ = Mesh.load(P / 'work/gear_lo.npz').p['Hair']; hv = np.asarray(hv, float); assert len(hv) == len(im) and (tri(hf) + im[0] == F[np.isin(F[:, 0], im)]).all(), 'another topology of the hair'
V[im] = hv; ed = edges(tri(hf)); import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
n_, lab = connected_components(sp.coo_matrix((np.ones(len(ed)), (ed[:, 0], ed[:, 1])), (len(hv),) * 2), False); w = np.zeros((len(hv), len(names)))
for q in range(n_): i = np.flatnonzero(lab == q); m_ = hv[i].mean(0); b = 'B_Hair' + ('B' if m_[1] > 0 and abs(m_[0]) < .093 else 'L' if m_[0] > 0 else 'R') + '1'; h = g['pos'][ix[b]]; t = ss(.012, -.055, hv[i, 2] - h[2]); w[i, ix['B_Head']] = 1 - t; w[i, ix[b]] = t; print('lock', b, m_.round(3), 'free', round(float(t.max()), 2))
W[im] = w
# ---- mantle
i0 = np.flatnonzero(pt == parts.index('Mantle')); a0, n = i0[0], len(i0) // 2; uv = at['Mantle']; uv_old = np.load(S / 'gear_at.npz')['Mantle'][:n, 3:].copy(); uv = uv_old; out = (F >= a0) & (F < a0 + n); inn = (F >= a0 + n) & (F < a0 + 2 * n)
fo = np.flatnonzero(out.all(1)); fi = np.flatnonzero(inn.all(1)); T0 = F[fo] - a0; Ti = F[fi] - a0 - n; 
geo_of = {int(f): k for k, f in enumerate(gb['fid'])}      # rig face -> row of geo_Body
def corner_uv(faces, base):
    """row: rig faces; -> uv per corner in the order of the rig's own corners"""
    o = np.full((len(faces), 3, 2), np.nan)
    for r, f in enumerate(faces):
        k = geo_of[int(f)]
        for c in range(3): o[r, c] = gb['uv'][k][list(gb['f'][k]).index(F[f, c])]
    return o
Uo, Ui = corner_uv(fo, 0), corner_uv(fi, n)
def loops(T):
    e = Counter((int(t[i]), int(t[(i + 1) % 3])) for t in T for i in range(3)); b = {x: y for x, y in e if (y, x) not in e}; L = []
    while b:
        s = next(iter(b)); l = [s]
        while True:
            q = b.pop(l[-1])
            if q == s: break
            l.append(q)
        L.append(l)
    return L
cr = lambda a, b: a[0] * b[1] - a[1] * b[0]
def ear(poly, X):
    """triangles of a simple polygon (list of indices, points X[i] in metres), best ears first; keeps the direction of the polygon"""
    p = list(poly); o = []; sg = np.sign(sum(cr(X[p[i]], X[p[(i + 1) % len(p)]]) for i in range(len(p))))
    while len(p) > 3:
        best = None
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; A, B, C = X[a], X[b], X[c]; ar = cr(B - A, C - A) * sg
            if ar <= 1e-10: continue
            ins = False
            for q in p:
                if q in (a, b, c): continue
                Q = X[q]
                if cr(B - A, Q - A) * sg > -1e-12 and cr(C - B, Q - B) * sg > -1e-12 and cr(A - C, Q - C) * sg > -1e-12: ins = True; break
            if ins: continue
            l = max(np.linalg.norm(B - A), np.linalg.norm(C - B), np.linalg.norm(A - C)); s = ar / l ** 2
            if best is None or s > best[0]: best = (s, i)
        assert best, 'no ear'; i = best[1]; o.append((p[i - 1], p[i], p[(i + 1) % len(p)])); p.pop(i)
    return o + [tuple(p)]
X = uv.copy(); P2 = lambda x: np.asarray(x) * asp; Vo, Vi, Wo, Wi = V[a0:a0 + n], V[a0 + n:a0 + 2 * n], W[a0:a0 + n], W[a0 + n:a0 + 2 * n]
shells = []
def by_old(e, reg, Y):
    """lining, region across a seam: a new triangle takes the picture of the old one its middle lies in"""
    m = sum(Y[q] for q in e) / 3; t = max(reg, key=lambda t: min(bary(m, *[Y[q] for q in t['v']]))); return np.array([bary(Y[q], *[Y[x] for x in t['v']]) @ t['u'] for q in e])
def near_u(U, c): return c + (U - c + 180) % 360 - 180
# 2. cut the new ones
src = open(P / 'scripts/gear.py').read(); HOLES = [np.asarray(h, float) for h in np.load(P / 'work/tmp/hol.npy', allow_pickle=True)]; pv = [None] * n      # extra points: (triangle data)
EX = dict(vo=[], vi=[], wo=[], wi=[], uv=[]); nid = n; HL = []
def bary(q, a, b, c): d = cr(b - a, c - a); y, z = cr(q - a, c - a) / d, cr(b - a, q - a) / d; return np.array([1 - y - z, y, z])
allv = lambda q: (Vo[q], Vi[q], Wo[q], Wi[q]) if q < n else (EX['vo'][q - n], EX['vi'][q - n], EX['wo'][q - n], EX['wi'][q - n])
allx = lambda q: X[q] if q < n else EX['uv'][q - n]
def meets(A, H):
    """triangle A and polygon H overlap (metres)"""
    e = lambda p, i: (p[i], p[(i + 1) % len(p)])
    for i in range(3):
        for j in range(len(H)):
            a, b = e(A, i); c, d = e(H, j)
            if cr(b - a, c - a) * cr(b - a, d - a) < 0 and cr(d - c, a - c) * cr(d - c, b - c) < 0: return True
    q = A.mean(0); ins = False
    for i in range(len(H)):
        a, b = e(H, i)
        if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]: ins = not ins
    return ins or bool(min(bary(H[0], *A)) > -1e-9)
for sh, (T_, U_) in enumerate(((T0, Uo), (Ti[:, ::-1], Ui[:, ::-1]))):      # the outside, then the lining turned over; each has its own triangles
    tr = [dict(v=tuple(int(x) for x in t), u=U_[r]) for r, t in enumerate(T_)]; TD = T_; nid = n; HL = []
    for L in loops(TD):
        if len(L) > 8: continue
        L = L[::-1]; c = X[L[0], 0]; Y = {q: P2([near_u(X[q, 0], c), X[q, 1]]) for q in L}; cu = {}
        for t in tr:
            for k, q in enumerate(t['v']):
                if q in L: cu.setdefault(q, []).append(t['u'][k])
        one = all(np.ptp(np.array(cu[q]), 0).max() < 1e-6 for q in L); assert one or sh, 'the hole lies across a seam'
        if not one:      # lining, across a seam: each piece borrows the picture of a neighbour of the same size (dark folds, seen only from below)
            nb = [t for t in tr if set(t['v']) & set(L)]; ar = lambda x: abs(cr(x[1] - x[0], x[2] - x[0]))
            for e in ear(L, Y): t = min(nb, key=lambda t: abs(math.log(max(ar(np.array([P2([near_u(X[q, 0], c), X[q, 1]]) for q in t['v']])), 1e-9) / max(ar(np.array([Y[q] for q in e])), 1e-9)))); tr.append(dict(v=e, u=np.array(t['u'])))
            print('shell', sh, 'closed over a seam', len(L)); continue
        for e in ear(L, Y): tr.append(dict(v=e, u=np.array([cu[q][0] for q in e]), fill=1))
        print('shell', sh, 'closed a hole of', len(L), 'points at', X[L].mean(0).round(2))
    for hn, H in enumerate(HOLES):
        c = H[:, 0].mean(); HP = P2(np.c_[near_u(H[:, 0], c), H[:, 1]]); HP = HP if sum(cr(HP[i], HP[(i + 1) % len(HP)]) for i in range(len(HP))) > 0 else HP[::-1]; tp = lambda t: np.array([P2([near_u(allx(q)[0], c), allx(q)[1]]) for q in t['v']]); hit = [k for k, t in enumerate(tr) if np.abs(tp(t)[:, 0] / asp[0] - c).max() < 90 and meets(tp(t), HP)]; assert hit, hn
        ids = []; cU = []
        for h in HP:
            k = max(hit, key=lambda k: min(bary(h, *tp(tr[k])))); b = bary(h, *tp(tr[k])); assert b.min() > -1e-6, ('hole outside the cloth', hn, b); q = [allv(x) for x in tr[k]['v']]
            if not sh:
                for j, nm in enumerate(('vo', 'vi', 'wo', 'wi')): EX[nm].append(sum(b[z] * q[z][j] for z in range(3)))
                EX['uv'].append(h / asp)
            ids.append(nid); nid += 1; cU.append(b @ tr[k]['u'])
        reg = [tr[k] for k in hit]; L = loops([t['v'] for t in reg]); assert len(L) == 1, (hn, 'region with holes', len(L)); L = L[0]; cu = {}
        for t in reg:
            for z, q in enumerate(t['v']): cu.setdefault(q, []).append(t['u'][z])
        one = all(np.ptp(np.array(cu[q]), 0).max() < 1e-6 for q in cu); assert one or sh, (hn, 'seam in the region')
        cu = {q: x[0] for q, x in cu.items()} | dict(zip(ids, cU)); Y = {q: P2([near_u(allx(q)[0], c), allx(q)[1]]) for q in cu}; sgL = np.sign(sum(cr(Y[L[i]], Y[L[(i + 1) % len(L)]]) for i in range(len(L)))); hl = ids[::-1] if sgL > 0 else ids      # the hole runs against the outline
        # bridge: shortest link that crosses nothing
        segs = [(L[i], L[(i + 1) % len(L)]) for i in range(len(L))] + [(hl[i], hl[(i + 1) % len(hl)]) for i in range(len(hl))]; best = min(((np.linalg.norm(Y[a] - Y[b]), a, b) for a in L for b in hl if not any(a not in s and b not in s and cr(Y[b] - Y[a], Y[s[0]] - Y[a]) * cr(Y[b] - Y[a], Y[s[1]] - Y[a]) < 0 and cr(Y[s[1]] - Y[s[0]], Y[a] - Y[s[0]]) * cr(Y[s[1]] - Y[s[0]], Y[b] - Y[s[0]]) < 0 for s in segs)), key=lambda x: x[0]); _, a, b = best; i, j = L.index(a), hl.index(b)
        # doubled ends of the bridge get their own keys, a hair apart
        a2, b2 = ('a', a), ('b', b); Y[a2], Y[b2] = Y[a], Y[b]; poly = L[i:] + L[:i]; hp = hl[j:] + hl[:j]; poly = poly + [a2] + [b2] + hp[1:] + [b] if 0 else [a] + poly[1:] + [a2, b] + hp[1:] + [b2]
        def ears2(p):
            """ear clipping that lets the doubled points touch"""
            p = list(p); o = []; sg = sgL; same = lambda x, y: np.linalg.norm(Y[x] - Y[y]) < 1e-9
            while len(p) > 3:
                best = None
                for i in range(len(p)):
                    x, y, z = p[i - 1], p[i], p[(i + 1) % len(p)]; A, B, C = Y[x], Y[y], Y[z]; ar = cr(B - A, C - A) * sg
                    if ar <= 1e-10 or any(not (same(q, x) or same(q, y) or same(q, z)) and cr(B - A, Y[q] - A) * sg > -1e-12 and cr(C - B, Y[q] - B) * sg > -1e-12 and cr(A - C, Y[q] - C) * sg > -1e-12 for q in p if q not in (x, y, z)): continue
                    l = max(np.linalg.norm(B - A), np.linalg.norm(C - B), np.linalg.norm(A - C)); s = ar / l ** 2
                    if best is None or s > best[0]: best = (s, i)
                assert best, (hn, 'no ear', len(p)); i = best[1]; o.append((p[i - 1], p[i], p[(i + 1) % len(p)])); p.pop(i)
            return o + [tuple(p)]
        re_ = lambda q: q[1] if isinstance(q, tuple) else q; new = [tuple(re_(q) for q in e) for e in ears2(poly)]; A_ = lambda T: sum(abs(cr(Y[t[1]] - Y[t[0]], Y[t[2]] - Y[t[0]])) / 2 for t in T); hA = abs(sum(cr(HP[i], HP[(i + 1) % len(HP)]) for i in range(len(HP)))) / 2
        assert abs(A_(new) + hA - A_([t['v'] for t in reg])) < 1e-9, (hn, 'area', A_(new) + hA, A_([t['v'] for t in reg])); lost = {q for t in reg for q in t['v']} - {q for e in new for q in e}
        # flip long diagonals (Delaunay inside the region)
        for _ in range(200):
            E = {}; [E.setdefault(frozenset((e[i], e[(i + 1) % 3])), []).append(k) for k, e in enumerate(new) for i in range(3)]; done = True
            for ee, ks in E.items():
                if len(ks) != 2: continue
                a_, b_ = ee; k1, k2 = ks; c1 = next(q for q in new[k1] if q not in ee); c2 = next(q for q in new[k2] if q not in ee); an = lambda c: math.acos(np.clip(np.dot(un(Y[a_] - Y[c]), un(Y[b_] - Y[c])), -1, 1))
                if an(c1) + an(c2) > math.pi + 1e-6 and cr(Y[c2] - Y[c1], Y[a_] - Y[c1]) * cr(Y[c2] - Y[c1], Y[b_] - Y[c1]) < 0:
                    f1, f2 = (c1, c2, a_), (c2, c1, b_); f1, f2 = [f if cr(Y[f[1]] - Y[f[0]], Y[f[2]] - Y[f[0]]) * sgL > 0 else f[::-1] for f in (f1, f2)]
                    if min(abs(cr(Y[f[1]] - Y[f[0]], Y[f[2]] - Y[f[0]])) for f in (f1, f2)) < 1e-9: continue
                    new[k1], new[k2] = f1, f2; done = False; break
            if done: break
        tr = [t for k, t in enumerate(tr) if k not in set(hit)] + [dict(v=e, u=np.array([cu[q] for q in e]) if one else by_old(e, reg, Y)) for e in new]; HL.append((ids, dict(zip(ids, cU)))); print(f'hole {hn}: {len(H)} points, {np.ptp(HP, 0)[0] * 100:.1f} x {np.ptp(HP, 0)[1] * 100:.1f} cm, {len(reg)} -> {len(new)} triangles, points dropped {len(lost)}')
    shells.append((tr, HL))
# ---- put together: old arrays, the new points at the end
nx = nid - n; vo, vi = np.array(EX['vo']), np.array(EX['vi']); I_o = lambda q: a0 + q if q < n else N0 + q - n; I_i = lambda q: a0 + n + q if q < n else N0 + nx + q - n
V2 = np.vstack([V, vo, vi]); W2 = np.vstack([W, EX['wo'], EX['wi']]); q = np.argsort(-W2, 1)[:, :4]; z = np.zeros_like(W2); np.put_along_axis(z, q, np.take_along_axis(W2, q, 1), 1); W2 = np.where((np.arange(len(W2)) >= N0)[:, None], z / z.sum(1, keepdims=True), W2); pt2 = np.r_[pt, np.full(2 * nx, parts.index('Mantle'))]
oldrim = set()
for L in loops(T0):
    if len(L) <= 8: oldrim |= {a0 + q for q in L}
mf = np.isin(F, i0).all(1); isrim = mf & ~out.all(1) & ~inn.all(1); drop_ = np.zeros(len(F), bool); drop_[fo] = drop_[fi] = True; md = lambda x: np.where(x >= a0 + n, x - n, x); drop_ |= isrim & np.isin(md(F), list(oldrim)).all(1)
newF, rows = [], []      # rig faces; rows of geo: (label, lining, uv)
for t in shells[0][0]: newF.append([I_o(q) for q in t['v']]); rows.append(('Mantle', False, t['u']))
for t in shells[1][0]: newF.append([I_i(q) for q in t['v'][::-1]]); rows.append(('MantleIn', True, t['u'][::-1]))
tr, HL = shells[0]
for ids, cU in HL:
    c = np.mean([cU[q] for q in ids], 0); bl = {(e[i], e[(i + 1) % 3]) for t in tr for e in (t['v'],) for i in range(3)}
    for i in range(len(ids)):
        a, b = ids[i], ids[(i + 1) % len(ids)]; a, b = (a, b) if (a, b) in bl else (b, a); assert (a, b) in bl; ua, ub = cU[a], cU[b]; ua2, ub2 = ua + (c - ua) * .30, ub + (c - ub) * .30      # the edge of the cloth is painted just inside the hole, where the chart is empty now
        newF += [[I_o(b), I_o(a), I_i(a)], [I_o(b), I_i(a), I_i(b)]]; rows += [('Mantle', False, np.array([ub, ua, ua2])), ('Mantle', False, np.array([ub, ua2, ub2]))]
keepf = np.flatnonzero(~drop_); F2 = np.vstack([F[keepf], newF]); re_f = np.full(len(F), -1); re_f[keepf] = np.arange(len(keepf))
def border_open(T): e = Counter((int(t[i]), int(t[(i + 1) % 3])) for t in T for i in range(3)); return sum((y, x) not in e for x, y in e), sum(c > 1 for c in e.values())
m2 = np.isin(F2, np.flatnonzero(pt2 == parts.index('Mantle'))).all(1); print('mantle: open edges, doubled edges', border_open(F2[m2]), 'before', border_open(F[mf]), 'triangles', int(mf.sum()), '->', int(m2.sum()), 'all', len(F), '->', len(F2))
def rebuilt(q, add):
    k = re_f[q['fid']] >= 0; o = {x: (q[x][k] if x != 'v' else V2) for x in q}; o['fid'] = re_f[q['fid'][k]]
    if add: o['f'] = np.vstack([o['f'], newF]); o['uv'] = np.concatenate([o['uv'], np.array([r[2] for r in rows])]); o['lab'] = np.r_[o['lab'], np.array([r[0] for r in rows], o['lab'].dtype)]; o['inn'] = np.r_[o['inn'], [r[1] for r in rows]]; o['fid'] = np.r_[o['fid'], len(keepf) + np.arange(len(newF))]; o['n'] = np.concatenate([o['n'], np.zeros((len(newF), 3, 3))])
    return o
gb2, gh2 = rebuilt(gb, True), rebuilt(gh, False); fn = np.cross(V2[F2[:, 1]] - V2[F2[:, 0]], V2[F2[:, 2]] - V2[F2[:, 0]]); fu = un(fn); pid = np.unique(np.c_[np.round(V2 * 2e4), pt2[:, None]], axis=0, return_inverse=True)[1].reshape(-1); adj = [[] for _ in range(pid.max() + 1)]; [adj[pid[x]].append(i) for i in range(len(F2)) for x in F2[i]]
for q in (gb2, gh2):
    for r in np.flatnonzero(np.isin(q['lab'], ('Mantle', 'MantleIn', 'Hair'))):
        i = q['fid'][r]; lim = -.1 if q['lab'][r] != 'Hair' else -.95
        for c in range(3): k = np.array(adj[pid[q['f'][r, c]]]); k = k[fu[k] @ fu[i] > lim]; s = fn[k].sum(0) if len(k) else fn[i]; l = np.linalg.norm(s); q['n'][r, c] = s / l if l > 1e-14 else fu[i]
g['v'], g['f'], g['w'], g['part'] = V2.astype(g['v'].dtype), F2.astype(g['f'].dtype), W2.astype(g['w'].dtype), pt2.astype(g['part'].dtype)
for w_ in (O / 'rig.npz', P / 'work/rig.npz'): t_ = w_.with_name('new_' + w_.name); np.savez_compressed(t_, **g); t_.replace(w_)
np.savez(O / 'geo_Body.npz', **gb2); np.savez(O / 'geo_Head.npz', **gh2); np.savez(P / 'work/mantle_holes.npz', old=np.array([np.r_[X[L].mean(0), np.ptp(near_u(X[L, 0], X[L[0], 0])) / 2, np.ptp(X[L, 1]) / 2] for L in loops(T0) if len(L) <= 8]), n=len(HOLES), uv=np.vstack([uv, np.array(EX['uv'])]), **{f'h{i}': h for i, h in enumerate(HOLES)}, base=a0, nn=n, N0=N0, nx=nx)
# ---- detailed mesh: mantle, hair, plaits
H = dict(np.load(S / 'high.npz')); MN = [str(x) for x in H['names']]; hi = Mesh.load(P / 'work/gear_hi.npz').p
for nme, mat in (('Mantle', 'cloth'), ('Hair', 'hair'), ('Armlet', 'gold'), ('AnkleRing', 'gold')):
    v, f, _ = hi[nme]; v = np.asarray(v, float); f = tri(f); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]; e = edges(f); vn = vnorm(v, f); c = [((v - smooth(v, e, i, .6)) * vn).sum(1) * 1e3 for i in (4, 40)]; H.update({nme + '|v': v.astype('f4'), nme + '|f': f.astype('i4'), nme + '|m': np.full(len(v), MN.index(mat), 'u1'), nme + '|c': np.stack(c, 1).astype('f4'), nme + '|h': np.zeros(len(v), 'f4'), nme + '|i': np.zeros(len(v), 'f4')})
np.savez_compressed(O / 'high.npz', **H); print('REPAIRED', len(V2), 'points', len(F2), 'triangles')
