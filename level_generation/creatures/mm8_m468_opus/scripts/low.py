"""Step 4: the game mesh (LOD0) by quadric reduction with hand-set weights -> work/low.npz. Skin: one half is reduced and mirrored, hidden skin under the trousers goes; vest and trousers get rim and lining, the webbing two sides."""
import subprocess
from tear import *
import parts
VP = P.parent / 'claude_shared/meshlab_venv/bin/python'; N = json.loads((P / 'scripts/budget.json').read_text())
S = Mesh.load(P / 'work/skin.npz'); G = Mesh.load(P / 'work/garments.npz'); Q = Mesh.load(P / 'work/parts.npz'); sw = np.load(P / 'work/skin_w.npz'); W, bn = sw['W'], [str(x) for x in sw['bn']]
def reduce(name, items):
    """items: {part: (v, f, quality, target, boundary weight)}; returns {part: (v, f)}"""
    fn = P / f'work/tmp/red_{name}.npz'; d = {}
    for k, (v, f, q, n, b) in items.items(): d |= {k + '|v': v, k + '|f': np.asarray(f, 'i4'), k + '|q': np.asarray(q, float) * np.ones(len(v)), k + '|n': np.array([n, b], float)}
    np.savez(fn, **d); subprocess.run([str(VP), str(P / 'scripts/reduce.py'), str(fn)], check=True); r = np.load(fn); return {k: (r[k + '|rv'], r[k + '|rf'].astype('i4')) for k in items}
# ------------------------------------------------------------------ skin
v, f, SKIN = S.p['Skin']; f = tri(f); grp = lambda *k: W[:, [i for i, n in enumerate(bn) if any(q in n for q in k)]].sum(1); O = np.array([0, -.052, .028]); q_ = np.abs(v) * [1, 0, 1] + v * [0, 1, 0]; h = (q_ - O) * 1e3      # h: mm in the head's own frame
el = lambda c, r: np.linalg.norm((h - c) / r, axis=1) < 1
q = np.full(len(v), 1.); hand = grp('wrist', 'finger', 'metacarpal') > .5; foot = grp('foot', 'toe') > .5; arm = grp('upperarm', 'lowerarm') > .5; hd = (h[:, 2] > 1555) & (grp('head', 'jaw', 'oris', 'levator', 'special', 'temporalis', 'risorius', 'orbicularis', 'oculi', 'eye', 'tongue') + W[:, bn.index('head'):].sum(1) > .5)
q[arm] = 1.4; q[(v[:, 1] < -.02) & (v[:, 2] > 1.1) & (v[:, 2] < 1.62) & ~arm & (np.abs(v[:, 0]) < .13)] = 1.6; q[foot] = 5; q[grp('toe') > .5] = 9; q[hand] = 9; q[grp(*[f'finger{i}-{j}' for i in range(1, 6) for j in (1, 2, 3)]) > .5] = 16; q[grp(*[f'finger{i}-3' for i in range(1, 6)]) > .5] = 40; q[hd] = 26
q[hd & (h[:, 1] < -95)] = 26; q[el([42, -160, 1775], [40, 40, 15])] = 55; q[el([42, -150, 1755], [24, 30, 11])] = 95; q[el([0, -165, 1645], [32, 32, 44])] = 60; q[el([0, -185, 1712], [24, 36, 24])] = 75; q[(q_[:, 0] > .088) & (v[:, 2] > 1.72) & hd] = 34; q[el([0, -165, 1582], [34, 60, 26])] = 34
T0 = Tree(v, f); n = vnorm(v, f); inside = hd & ((h[:, 1] < -88) | (h[:, 0] < 24)) & (h[:, 1] > -158) & (h[:, 2] > 1585) & (h[:, 2] < 1705) & (h[:, 0] < 48) & ((n * un(v - (np.array([0, -120, 1645]) / 1e3 + O))).sum(1) < -.05); q[inside] = 1.2      # the pocket of the mouth: closed, dark, cheap
TR = Tree(*G.p['Trousers'][:2]); KZ = .489
def hidden(v, f):
    """skin nobody sees: under the trousers further than a hand from every tear, hem and slit, and under the belt"""
    tv, tf, _ = G.p['Trousers']; tv, tf = compact(tv, tf); tf = np.array(tf); b = tv[np.concatenate(border(tf))]; b = b[b[:, 2] < 1.02]; from scipy.spatial import cKDTree; d = cKDTree(b).query(v)[0]; hid = (v[:, 2] < 1.040) & (v[:, 2] > .43) & (grp_low(v) < .5) & (d > np.where((v[:, 0] > .02) & (v[:, 2] > .55) & (v[:, 2] < .98), .105, .055)) & (np.abs(v[:, 0]) < .33); return hid[f].all(1)
from scipy.spatial import cKDTree
KT = cKDTree(v); armw = grp('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); grp_low = lambda p: armw[KT.query(p)[1]]
hid_f = hidden(v, f); q_h = q.copy(); q_h[np.unique(f[hid_f])] = .10; cx = v[f][:, :, 0].mean(1); keep_ = cx > 0; hv, hf, hq = compact(v, f[keep_], q_h[:, None]); print('faces across the middle', int(((v[f][:, :, 0] > 1e-4).any(1) & (v[f][:, :, 0] < -1e-4).any(1)).sum()))
R = reduce('skin', {'Skin': (hv, np.array(hf), smooth(hq, edges(np.array(hf)), 3, .5)[:, 0], N['skin'] / 2, 60.)}); rv, rf = R['Skin']; cen = np.unique(np.concatenate(border(rf))); print('centre line', len(cen), 'worst x mm', round(1e3 * float(np.abs(rv[cen, 0]).max()), 2)); rv[cen, 0] = 0
mp = np.arange(len(rv)); off = np.ones(len(rv), bool); off[cen] = 0; mp[off] = len(rv) + np.arange(off.sum()); vv = np.vstack([rv, rv[off] * [-1, 1, 1]]); ff = np.vstack([rf, mp[rf][:, ::-1]]); d = hidden(vv, ff); vv, ff = compact(vv, ff[~d]); print('skin', len(ff), 'hidden dropped', int(d.sum())); L = Mesh(); L.add('Skin', vv, np.array(ff), SKIN)
for s in 'LR':                                                   # eyes: caps of 9 x 2 rings
    np.savez(P / 'work/tmp/lowskin.npz', v=L.p['Skin'][0], f=tri(L.p['Skin'][1])) if s == 'L' else None; e = S.p['Eye.' + s][0]; c = (e.min(0) + e.max(0)) / 2; r = .0185 - .0003; A = np.linspace(0, 2 * math.pi, 9, endpoint=False); rows = [[c + r * np.array([math.sin(t) * math.cos(a), -math.cos(t), math.sin(t) * math.sin(a)]) for a in A] for t in (.42, .95, 1.42)]; V = np.vstack([np.array(rows).reshape(-1, 3), c - [0, r, 0]]); F = [[9 * k + i, 9 * k + (i + 1) % 9, 9 * k + 9 + (i + 1) % 9, 9 * k + 9 + i] for k in (0, 1) for i in range(9)] + [[27, (i + 1) % 9, i] for i in range(9)]; t = tri(F); m_ = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]); L.add('Eye.' + s, V, t if (m_ * (V[t].mean(1) - c)).sum() > 0 else t[:, ::-1], (.75, .10, .06))
    from lids import socket; a_, b_ = socket(L.p['Skin'][0], tri(L.p['Skin'][1]), c, 1 if s == 'L' else -1, 12); L.p['Skin'] = (a_, b_, SKIN)
# ------------------------------------------------------------------ garments
def outer(n): v, f, c = G.p[n]; return (*[np.asarray(x) for x in compact(v, f)], c)
A, Af, Ac = outer('Vest'); sm_ = [l for l in border(np.array(Af)) if np.linalg.norm(np.diff(A[np.array(l)], axis=0), axis=1).sum() < .22]; print('small tears of the vest', len(sm_)); near_ = cKDTree(A[np.concatenate(sm_)]).query(A)[0] < .006; B, Bf, Bc = outer('Trousers'); knee = np.exp(-((B[:, 2] - KZ) / .10) ** 2); st_ = [l for l in border(np.array(Bf)) if np.linalg.norm(np.diff(B[np.array(l)], axis=0), axis=1).sum() < .60]; print('small tears of the trousers', len(st_)); knee = knee + 9 * (cKDTree(B[np.concatenate(st_)]).query(B)[0] < .006); R = reduce('cloth', {'Vest': (A, Af, 1 + 1.5 * (A[:, 2] > 1.45) + 14 * near_, N['vest'], 9.), 'Trousers': (B, Bf, 1 + 1.5 * knee, N['trousers'], 6.)})
def fringe(v, f, V, F, K, chance, reach, seed):
    """the torn edge runs out into flat pointed rags: a border edge of the sheet and its twin of the lining get a tip in common, hanging down and outwards; edges that look up stay as they are"""
    g = np.random.default_rng(seed); n = vnorm(v, f); N = len(v); tips, front, back, gone = [], [], [], set()
    for l in border(f):
        l = np.array(l); m = np.roll(l, -1); L_ = np.linalg.norm(v[m] - v[l], axis=1); small = L_.sum() < .20
        for a, b, e in zip(l, m, L_):
            t = (v[b] - v[a]) / max(e, 1e-6); nn = un(n[a] + n[b]); o = np.cross(t, nn); dn = np.array([g.normal(0, .15), 0, -1.]); dn = dn - nn * (dn @ nn)
            fm = f[(f == a).any(1) & (f == b).any(1)][0]; o = o * -np.sign(o @ (v[fm].mean(0) - (v[a] + v[b]) / 2))
            if e < .009 or o[2] > .30 or small or g.random() > chance: continue
            h = min(e * g.uniform(.7, 1.5), .045) * reach * (.45 if small else 1); d = un(o * (.55 if o @ dn > .3 else .9) + dn * (0 if small else .75)); c = v[a] + (v[b] - v[a]) * g.uniform(.25, .75); k = -1 - len(tips); tips.append(c + d * h - nn * .002); q = (a, b, k) if np.cross(v[b] - v[a], tips[-1] - v[a]) @ nn > 0 else (b, a, k); front.append(q); a2, b2 = q[0] + N, q[1] + N; back += [(b2, a2, k), (q[0], k, a2), (q[1], b2, k)]; gone.add(frozenset((int(a), int(b))))
    rim = F[K == 2]; keep = np.array([frozenset(int(x) % N for x in r) not in gone for r in rim]); T = np.array(tips); fix = lambda A, base: np.where(np.array(A) < 0, base - 1 - np.array(A), np.array(A))
    return np.vstack([v, T]), np.vstack([f, fix(front, N)]), np.vstack([V, T]), np.vstack([rim[keep], fix(back, len(V))])
def sheet(name, thick, col, lin, inner, chance=.85, reach=1.):
    """outer sheet, a rim and the lining where `inner` (function of points) says it can be seen"""
    v, f = R[name]; v, f = biggest(v, f); V, F, K = shell(v, f, thick); n0 = len(f); on = inner(V[F[K == 1]].mean(1)); v, f, V, R2 = fringe(v, f, V, F, K, chance, reach, 7) if chance else (v, f, V, F[K == 2]); L.add(name, v, f, col); keep = np.vstack([F[K == 1][on], R2]); a, b = compact(V, keep); L.add(name + 'In', a, np.array(b), lin); print(name, n0, 'lining', int(on.sum()), 'rim and rags', len(R2))
va = A[np.concatenate(border(np.array(Af)))]; tv = cKDTree(va); sheet('Vest', .0075, Ac, G.p['VestIn'][2], lambda p: (tv.query(p)[0] < .045) | (p[:, 2] < 1.36) | ((p[:, 1] > .02) & (p[:, 2] < 1.52)), 0)
def tufts(v, f, seed=4):
    """hair and strips on the torn edge of the hide: narrow flat points that start inside the sheet, of very unequal length and distance, drawn from both sides. Returns v, f, the point of the edge each belongs to"""
    g = np.random.default_rng(seed); n = vnorm(v, f); P0, F0, R0_ = [], [], []; no = 0
    for l in border(f):
        l = np.array(l); m = np.roll(l, -1); L_ = np.linalg.norm(v[m] - v[l], axis=1); total = L_.sum()
        if total < .20: continue
        c = np.r_[0, np.cumsum(L_)]; s = g.uniform(0, .02)
        while s < total:
            k = min(np.searchsorted(c, s, 'right') - 1, len(l) - 1); a, b = l[k], m[k]; u = (s - c[k]) / max(L_[k], 1e-6); p = v[a] * (1 - u) + v[b] * u; nn = un(n[a] * (1 - u) + n[b] * u); t = un(v[b] - v[a]); fm = f[(f == a).any(1) & (f == b).any(1)][0]; o = np.cross(t, nn); o = o * -np.sign(o @ (v[fm].mean(0) - (v[a] + v[b]) / 2))
            hemb = p[1] > .02 and o[2] < -.4; r = g.random(); ln = g.uniform(.009, .020) if r < .62 else g.uniform(.020, .040) if r < (.80 if hemb else .92) else g.uniform(.045, .085 if hemb else .055); s += g.choice([g.uniform(.005, .012), g.uniform(.012, .030), g.uniform(.030, .060)], p=[.40, .42, .18])
            if o[2] > .45: ln = min(ln, .012)
            dn = np.array([g.normal(0, .25), g.normal(0, .1), -1.]); dn = dn - nn * (dn @ nn); d = un(o * .6 + dn * (1.1 if o[2] < .45 else .2) + t * g.normal(0, .30)); w = g.uniform(.0030, .0055) + .075 * ln; sd = un(np.cross(nn, d)); root = p - o * .007 - nn * .0025; q = [root - sd * w, root + sd * w]
            if ln > .024: mid = p + d * ln * .5 + sd * g.normal(0, .0025) + nn * .001; q += [mid - sd * w * .72, mid + sd * w * .72]; d = un(d + dn * .5 + sd * g.normal(0, .25))
            q.append((q[2] + q[3]) / 2 + d * ln * .55 if len(q) == 4 else p + d * ln); q = np.array(q)
            for _ in range(3): e_ = SKT.signed(q); q += SKT.near(q)[4] * np.maximum(.004 - e_, 0)[:, None]
            k_ = [[0, 1, 2]] if len(q) == 3 else [[0, 1, 3], [0, 3, 2], [2, 3, 4]]; k_ = np.array(k_); nq = np.cross(q[1] - q[0], q[2] - q[0]); k_ = k_ if nq @ nn > 0 else k_[:, ::-1]; P0 += [q, q]; F0 += [k_ + no, k_[:, ::-1] + no + len(q)]; R0_ += [np.tile(p, (2 * len(q), 1))]; no += 2 * len(q)
    return np.vstack(P0), np.vstack(F0), np.vstack(R0_)
SKT = Tree(*S.p['Skin'][:2]) if isinstance(S.p['Skin'][1], np.ndarray) and np.shape(S.p['Skin'][1])[1] == 3 else Tree(S.p['Skin'][0], tri(S.p['Skin'][1])); tv_, tf_, tr_ = tufts(*L.p['Vest'][:2]); L.add('Tufts', tv_, tf_, Ac); np.savez(P / 'work/tufts.npz', root=tr_); print('Tufts', len(tf_))
bz = {1: J_ for J_ in (0,)}; tb = cKDTree(B[np.concatenate(border(np.array(Bf)))][B[np.concatenate(border(np.array(Bf)))][:, 2] < 1.02]); sheet('Trousers', .0035, Bc, G.p['TrousersIn'][2], lambda p: tb.query(p)[0] < np.where(p[:, 2] < .95, .15, .08), .30, .7)
# ------------------------------------------------------------------ belt, clasps, mouth and webbing: built anew with few faces, on the same curves
B_ = np.load(P / 'work/belt_rows.npz'); k = np.unique(np.r_[0, np.linspace(0, len(B_['a']) - 1, 19).round().astype(int)]); a, r, yc, zc, hh, rb_, rt_ = (B_[q][k] for q in ('a', 'r', 'yc', 'z', 'h', 'rb', 'rt')); ra = lambda s_: rb_ * max(-s_, 0) + r * (1 - abs(s_)) + rt_ * max(s_, 0); rows = np.stack([np.stack([np.sin(a) * (ra(s_) + t), yc - np.cos(a) * (ra(s_) + t), zc + s_ * hh], -1) for s_, t in ((-1, -.030), (-1, .002), (-.93, .0115), (.95, .0085), (1, .0035), (1, -.030))], 1); V, F = grid(rows, close_u=False); F = np.array(tri(F)); m_ = rows.shape[1]; n_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = F if (n_ * (V[F].mean(1) - [0, 0, 1.082]))[:, :2].sum() > 0 else F[:, ::-1]
L.add('Belt', V, F, G.p['Belt'][2])
def rod(c, r, S, tip=True, up=(0, 0, 1), sq=1., root=False):
    """a rod of rings along the points c, open at its hidden root, closed to a point or a flat cap at its end"""
    c = np.asarray(c, float); V, F = tube(c, r, S, up=up, caps=False, sq=sq); m = len(c); F = [p for p in grid(np.zeros((m - 1, S, 3)))[1]]
    if tip: V = np.vstack([V[:(m - 1) * S], c[-1]]); F += [[(m - 2) * S + i, (m - 2) * S + (i + 1) % S, (m - 1) * S] for i in range(S)]
    else: F = [p for p in grid(np.zeros((m, S, 3)))[1]] + [[(m - 1) * S + i for i in range(S)]]
    if root: F = list(F) + [[i for i in range(S)][::-1]]
    return V, tri(outward(V, F))
def pile(P_): V, F, o = [], [], 0; [(V.append(v), F.append(tri(f) + o_)) for (v, f), o_ in zip(P_, np.cumsum([0] + [len(p[0]) for p in P_])[:-1])]; return np.vstack(V), np.vstack(F)
O3 = np.array([0, -.052, .028])
for n, T_ in (('TeethUp', parts.UP), ('TeethLow', parts.LOW)): L.add(n, *pile([rod(np.array([a_, (np.asarray(a_) + b_) / 2 + np.asarray(w_), b_] if big else [a_, b_]) + O3, np.array([r_, r_ * .72, 0] if big else [r_, 0]) * 1.08, 4, up=(0, 1, 0)) for a_, b_, r_, w_, big in T_]), parts.TOOTH)
for n, (z0, y0, wd, d) in (('GumUp', (1.6815, -.1665, .0205, .045)), ('GumLow', (1.6110, -.1565, .0185, .043))): c = np.array([(wd * math.sin(q), y0 + d * (1 - math.cos(q)), z0 + .006 * (1 - math.cos(q))) for q in np.linspace(-1.3, 1.3, 7)]) + O3; V, F = tube(c, .0055, 3, up=(0, 0, 1), caps=False); L.add(n, V, tri(outward(V, F)), parts.GUM)
u = np.array([0, .45, .8, 1.]); wd = np.array([.010, .0145, .0125, .006]); X_ = np.array([-1, -.5, 0, .5, 1]); Z_ = np.array([0, .36, .30, .36, 0]); rows = np.stack([np.c_[X_ * w_, np.full(5, -.080 - .073 * q), 1.634 + .006 * math.sin(math.pi * q) - .010 * q * q + Z_ * w_] for q, w_ in zip(u, wd)]) + O3; V, F = grid(rows, close_u=False); F = tri(F); V = np.vstack([V, [[0, -.158, 1.6235] + O3]]); F = np.vstack([F, [[15 + i, 16 + i, 20] for i in range(4)]]); n_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F[n_[:, 2] < 0] = F[n_[:, 2] < 0][:, ::-1]; L.add('Tongue', V, F, parts.TONGUE)
for n in ('Clasp.L', 'Clasp.R'):
    v = Q.p[n][0]; web = np.load(P / 'work/web.npz'); c = web['c_' + n]; r = web['r_' + n]; k = [0, 3, 9, 14, 20, 25] if n[0] == 'C' else [0, 8, 15, 23]; L.add(n, *rod(c[k], r[k] * 1.12, 5 if n[0] == 'C' else 3, tip=n[0] == 'C', up=(0, 1, 0), root=n[0] == 'C'), Q.p[n][2])
for sd, s in ((1, 'L'), (-1, 'R')):
    w = parts.Web(sd); t = np.array([-.04, .06, .20, .33, .48, .63, .82, .98, 1.13, 1.28, 1.42, 1.58, 1.74, 1.90]); m = np.array([0, .13, .42, .72, 1.]); R_ = parts.reach(t, 5 if sd > 0 else 9); R_[[4, 8, 9]] += np.array([.012, -.010, .014]); G_ = w.curve(t[:, None], R_[:, None] * m[None]); dist = np.min([np.abs(t - parts.SP[q][0]) for q in parts.SP], axis=0) * .27; down = np.sin(math.pi * np.clip(dist / .10, 0, 1) / 2)[:, None] * np.sin(math.pi * m * .9)[None] * .006; V, F = grid(G_, close_u=False); F = tri(F); F = F if vnorm(V, F)[:, 2].sum() > 0 else F[:, ::-1]; n_ = vnorm(V, F); V = V - n_ * down.reshape(-1, 1); wd = 5
    n_ = vnorm(V, F); rim = np.zeros(len(V), bool); rim[np.concatenate(border(F))] = 1; root = np.tile(np.arange(wd) == 0, len(t)); mp = np.arange(len(V)) + len(V); mp[rim & ~root] = np.flatnonzero(rim & ~root); V = np.vstack([V + n_ * .0008 * (~rim[:, None] | root[:, None]), V - n_ * np.where(root, .005, .0028)[:, None]]); F = np.vstack([F, mp[F][:, ::-1]]); V, F = compact(V, F); L.add('Web.' + s, V, np.array(F), parts.WEB)
for sd, s in ((1, 'L'), (-1, 'R')):
    w = parts.Web(sd)
    for k, (t0, ang, lean, ln, bend, rad) in parts.SP.items():
        u = np.array([-.03, .10, .32, .58, .80, 1.0]) if k == 2 else np.array([-.04, .14, .45, .75, 1.0]); c = w.curve(np.full(len(u), t0), u * ln); r = rad * 1.10 * (1 - .90 * np.clip(u, 0, 1) ** 1.6); V, F = tube(c, r, 5, up=(0, 0, 1), caps=False); m = len(V); S5 = 5; rr = len(u); V = np.vstack([V[:(rr - 1) * 5], c[-1]]); F = [p for p in grid(np.zeros((rr - 1, 5, 3)))[1]] + [[(rr - 2) * 5 + i, (rr - 2) * 5 + (i + 1) % 5, (rr - 1) * 5] for i in range(5)]; F = outward(V, F); L.add(f'Spine{k}.{s}', V, tri(F), parts.HORN)
# the pocket of the mouth is a part of its own, dark
v, f, c_ = L.p['Skin']; hh = (v[f].mean(1) - O) * 1e3; fn = un(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); mo = ((hh[:, 1] < -88) | (np.abs(hh[:, 0]) < 24)) & (hh[:, 2] > np.interp(hh[:, 1], [-100, -88], [1585, 1612])) & (np.abs(hh[:, 0]) < 48) & (hh[:, 1] > -168) & (hh[:, 1] < -40) & (hh[:, 2] > 1585) & (hh[:, 2] < 1705) & ((fn * un(v[f].mean(1) - (np.array([0, -120, 1645]) / 1e3 + O))).sum(1) < -.2); a, b = compact(v, f[mo]); L.add('Mouth', a, np.array(b), (.16, .05, .06)); a, b = compact(v, f[~mo]); L.p['Skin'] = (a, np.array(b), c_)
L.save(P / 'work/low.npz'); cnt = {n: len(x[1]) for n, x in L.p.items()}; print('LOW', sum(cnt.values()), cnt)
