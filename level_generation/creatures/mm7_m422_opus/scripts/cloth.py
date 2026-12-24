"""Hanging cloth, offline: the coat's skirt (closed ring) and the cape as position-based sheets of nodes that fall by gravity and trail behind; the chains' bones are
turned to follow them. Colliders: legs, trunk, arms, floor; the cape also stays outside the skirt. clear() then tests the real mesh and turns the chains until legs stay
inside the coat and the cape outside coat, sleeves and belt."""
import math, os
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial.transform import Rotation as Ro
import fast
P = Path(__file__).resolve().parents[1]
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
class Sim:
    def __init__(s, G):
        s.G = G; ix, Bp = G['ix'], G['Bp']; tip = G['g']['tip']; s.ix = ix; ch = lambda pre, n: np.array([Bp[ix[f'{pre}{q}']] for q in range(1, n + 1)] + [tip[ix[f'{pre}{n}']]])
        A = [ch(f'Skirt{i}_', 3) for i in range(10)]; s.ANG = np.array([-162, -125, -88, -48, -12, 12, 48, 88, 125, 162.]); an = np.array([0, 12, 30, 48, 68, 88, 106, 125, 143, 162, 180, -162, -143, -125, -106, -88, -68, -48, -30, -12.]); s.an = an; pol = np.array([[np.hypot(*q[:2]) for q in a] for a in A]); zz = A[0][:, 2]; fr = np.linspace(0, 3, 7); X = np.zeros((7, 20, 3)); e = np.r_[s.ANG[-1] - 360, s.ANG, s.ANG[0] + 360]
        for r, f in enumerate(fr): rad = np.array([np.interp(f, range(4), q) for q in pol]); rad = np.interp(an, e, np.r_[rad[-1], rad, rad[0]]); a = np.radians(an); X[r] = np.c_[np.sin(a) * rad, -np.cos(a) * rad, np.full(20, np.interp(f, range(4), zz))]
        s.SK = X; s.skc = [int(np.where(an == a)[0][0]) for a in s.ANG]; m = 4; s.m = m
        C = np.array([ch(f'Cape{i}_', m) for i in range(5)]); u = np.linspace(0, 4, 9); v = np.linspace(0, m, 2 * m + 1); s.CP = np.array([[[np.interp(b, range(5), [np.interp(a, range(m + 1), C[i, :, k]) for i in range(5)]) for k in range(3)] for b in u] for a in v]); s.cpc = [0, 2, 4, 6, 8]; s.state = None; F = G['g']['f'][G['part'][G['g']['f'][:, 0]] == 'Cape']; s.vn = fast.vnormals(G['V'], F)      # which way the outside of the cape looks at every joint
    def frame(s, c, p, f0, f1, u):
        G = s.G; ix = s.ix; q = lambda n: p[f0, ix[n]] * (1 - u) + p[f1, ix[n]] * u; Rr = lambda n: G['unrot'](c.R[f0, ix[n]], c.R[f1, ix[n]], u) @ G['BR'][ix[n]].T; return q, Rr
    def run(s, c, warm=2.0):
        G = s.G; ix, Bp = s.ix, G['Bp']; p = c.pos(); n = c.n; S = 6; dt = 1 / 30 / S; g = np.array([0, 0, -13.]) * dt * dt; loop = c.loop; order = list(range(n - 1)) * (2 if n > 60 else 5) + [n - 1] if loop else list(range(n)); steps = []; death = getattr(c, 'death', False); tch = p[0, ix['B_Pelvis']]
        if loop or s.state is None: steps += [(order[0], order[0], 0)] * int((warm if s.state is None else .3) * 30 * S)
        for a, b in zip(order[:-1], order[1:]): b_ = n - 1 if loop and b == 0 else b; steps += [(a, b_, (k + 1) / S) for k in range(S)]
        q, Rr = s.frame(c, p, order[0], order[0], 0); Rp, Rs = Rr('B_Pelvis'), Rr('B_Spine2'); at = lambda X, R, o, n_: (X - Bp[ix[n_]]) @ R.T + o
        if s.state is None: sk = at(s.SK, Rp, q('B_Pelvis'), 'B_Pelvis'); cp = at(s.CP, Rs, q('B_Spine2'), 'B_Spine2')
        else: sk, cp = [x.copy() for x in s.state]
        vs, vc = sk.copy(), cp.copy(); L = lambda X, ax: np.linalg.norm(np.diff(X, axis=ax), axis=2); Lv, Lh = L(s.SK, 0), np.linalg.norm(np.roll(s.SK, -1, 1) - s.SK, axis=2); Kv, Kh = L(s.CP, 0), L(s.CP, 1); out = {'sk': [], 'cp': []}; kp = np.array([1, .16, .020, .010, .006, .004, .003])[:, None, None]
        if death: kp = np.array([1, .16, .012, .004, .002, .001, .0005])[:, None, None]
        rec = len(steps) - (n - 1) * S; wind = np.array([0, getattr(c, 'wind', 0.) * dt, 0]); dk, dc = getattr(c, 'drag', (.970, .968))      # the air stands still while he walks: it streams back past him
        def caps(X, C):
            for A, B, r in C:
                ab = B - A; t = np.clip(((X - A) @ ab) / (ab @ ab), 0, 1); e = X - A - ab * t[..., None]; l = np.linalg.norm(e, axis=-1); m = l < r
                if m.any(): X[m] += (e[m] / np.maximum(l[m], 1e-6)[:, None]) * (r - l[m])[:, None]
        OUT = np.c_[np.sin(np.radians(s.an)), -np.cos(np.radians(s.an)), np.zeros(20)]
        def tent(X, C, o):                                 # coat nodes stay outside the legs along their own outward direction, however far a leg swings
            for A, B, r in C:
                ab = B - A; w0 = X - A; b_ = o @ ab; d_ = (w0 * o[None]).sum(-1); e_ = w0 @ ab; cc = ab @ ab; t = np.clip((e_ - b_[None] * d_) / np.maximum(cc - b_ ** 2, 1e-6)[None], 0, 1); rel = X - A - ab * t[..., None]; al = (rel * o[None]).sum(-1); lat = np.linalg.norm(rel - al[..., None] * o[None], axis=-1); need = np.where(lat < r, np.sqrt(np.maximum(r * r - lat * lat, 0)) - al, 0); X += np.minimum(np.maximum(need, 0), .5)[..., None] * o[None]
        def pairs(X, a, b, L0, lo, hi, wa=.5): d = X[b] - X[a]; l = np.linalg.norm(d, axis=-1); t = np.clip(l, lo * L0, hi * L0); d *= ((l - t) / np.maximum(l, 1e-9))[..., None]; X[a] += d * wa; X[b] -= d * (1 - wa)      # keep |b-a| within [lo,hi] of its length
        def record(): out['sk'].append(sk.copy()); out['cp'].append(cp.copy())
        LY = getattr(c, 'lying', np.zeros(n)); ZC = np.r_[9, .070, .040, .024, np.full(2 * s.m - 3, .018)][:, None]      # on the floor: cape lowest, then the coat, then the man
        for k, (f0, f1, u) in enumerate(steps):
            if k == rec: record()
            wl = LY[f0] * (1 - u) + LY[f1] * u; q, Rr = s.frame(c, p, f0, f1, u); Rp, Rs = Rr('B_Pelvis'), Rr('B_Spine2'); op, os_ = q('B_Pelvis'), q('B_Spine2'); T = at(s.SK, Rp, op, 'B_Pelvis'); TC = at(s.CP, Rs, os_, 'B_Spine2'); toe = lambda o: q(f'B_{o}_Toe0') * 1.45 - q(f'B_{o}_Foot') * .45
            legs = [(q(f'B_{o}_Thigh'), q(f'B_{o}_Calf'), .094) for o in 'LR'] + [(q(f'B_{o}_Calf'), q(f'B_{o}_Foot'), .088) for o in 'LR'] + [(q(f'B_{o}_Foot'), toe(o), .070) for o in 'LR']
            arms = [(q(f'B_{o}_{a}'), q(f'B_{o}_{b}'), r) for o in 'LR' for a, b, r in (('UpperArm', 'Forearm', .088), ('Forearm', 'Hand', .096))] + [(q(f'B_{o}_Hand'), q(f'B_{o}_Hand') * 2.1 - q(f'B_{o}_Forearm') * 1.1 * .5 - q(f'B_{o}_Hand') * 1.1 * .5, .060) for o in 'LR']; rt = .118 if death else .160
            trunk = [(op, q('B_Spine2'), rt), (os_, q('B_Neck'), rt - .01)]
            x = sk + (sk - vs) * dk + (1 - dk) * wind * .6 + g; vs = sk; x += (T - x) * kp; sk = x
            y = cp + (cp - vc) * dc + (1 - dc) * wind + g; vc = cp; y += (TC - y) * np.array([1, .20, .10, .07, .05, .04, .03, .02, .015] if death else [1, .10, .008, .003] + [.0015] * (2 * s.m - 3))[:, None, None]; cp = y
            for it in range(5):
                tent(sk[1:], legs, OUT @ Rp.T)
                for a in (0, 1): i = np.arange(a, 6, 2); pairs(sk, i, i + 1, Lv[i], .97, 1.0, .35 if it < 4 else .0)
                for a in (0, 1): i = np.arange(a, 20, 2); xt = sk.transpose(1, 0, 2).copy(); pairs(xt, i, (i + 1) % 20, Lh.T[i], .55, 1.08); sk = xt.transpose(1, 0, 2)
                sk[..., 2] = np.maximum(sk[..., 2], .022 + .018 * wl); sk[0] = T[0]; caps(cp[1:], (trunk if wl < .3 else []) + arms + (legs if death and wl < .3 else [])); lq = (cp - op) @ Rp; ls = (sk - op) @ Rp; w = (lq[..., 2] < ls[0, :, 2].mean() + .03) & (wl < .3)      # outside the coat: compare radii in the pelvis frame
                if w.any():
                    d2 = ((lq[w][:, None] - ls.reshape(-1, 3)[None]) ** 2).sum(-1); nn = np.argsort(d2, 1)[:, :3]; wgt = 1 / (np.take_along_axis(d2, nn, 1) + 1e-5); wgt /= wgt.sum(1)[:, None]; rs = np.linalg.norm(ls.reshape(-1, 3)[nn][..., :2], axis=-1); need = (rs * wgt).sum(1) + .038 + .020 * np.clip(-lq[w][:, 2] - .1, 0, 1); r = np.linalg.norm(lq[w][:, :2], axis=1); mv_ = np.maximum(need - r, 0) * .7; dr = np.c_[lq[w][:, :2] / np.maximum(r, 1e-6)[:, None] * mv_[:, None], 0 * mv_]; cp[w] += dr @ Rp.T
                K_ = 2 * s.m
                for a in (0, 1): i = np.arange(a, K_, 2); pairs(cp, i, i + 1, Kv[i], .97, 1.0, .35 if it < 4 else .0)
                for a in (0, 1): i = np.arange(a, 8, 2); xt = cp.transpose(1, 0, 2).copy(); pairs(xt, i, i + 1, Kh.T[i], .90, 1.02); cp = xt.transpose(1, 0, 2)      # the cape stays a broad sheet
                cp[..., 2] = np.minimum(np.maximum(cp[..., 2], .010), ZC + 1.2 * (1 - wl) ** 2) if wl > 0 else np.maximum(cp[..., 2], .012); cp[0] = TC[0]
            if k >= rec and (k - rec + 1) % S == 0: record()
        return p, {k: np.array(v) for k, v in out.items()}
    def len_(s, pre, i, k): j = s.ix[f'{pre}{i + 1}']; e = s.G['Bp'][s.ix[f'{pre}{i + 2}']] if i < k - 1 else s.G['g']['tip'][j]; return float(np.linalg.norm(e - s.G['Bp'][j]))
    def fit(s, c, p, o):
        G = s.G; ix, BR = s.ix, G['BR']; n = c.n; mr = G['minrot']; LY = getattr(c, 'lying', np.zeros(n)); sm = lambda x, sg=.8: gaussian_filter1d(x[:-1], sg, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if c.loop else gaussian_filter1d(x, sg, axis=0, mode='nearest')
        def flat(Q, j):                                    # a cape on the floor lies flat: its outside down
            nl = Q @ (BR[j].T @ (G['W'][:, j] @ s.vn)); a_ = unit(Q[:, :, 0]); nl = unit(nl - (nl * a_).sum(1)[:, None] * a_); dn = np.array([0, 0, -1.]) + a_ * a_[:, 2:]; ln_ = np.linalg.norm(dn, axis=1); dn = unit(dn); w_ = np.arctan2((np.cross(nl, dn) * a_).sum(1), (nl * dn).sum(1)); return Ro.from_rotvec(a_ * (w_ * LY * G['ss'](.2, .6, ln_))[:, None]).as_matrix() @ Q
        def chain(pre, k, X, par):                         # every bone aims at its target from where its joint really is, so nothing adds up along the chain
            low = .030 - .018 * LY if pre[0] == 'C' else .030 + .012 * LY; Xs = sm(X); prev = ix[par]; at = p[:, prev]
            for i in range(k): j = ix[f'{pre}{i + 1}']; at = at + np.einsum('nab,b->na', c.R[:, prev], G['loc'][j]); base = c.R[:, prev] @ (BR[prev].T @ BR[j]); d = Xs[:, i + 1] - at; ln = s.len_(pre, i, k); d[:, 2] = np.maximum(d[:, 2], np.maximum(low - at[:, 2], -ln)); h_ = np.linalg.norm(d[:, :2], axis=1); need = np.sqrt(np.maximum(ln ** 2 - d[:, 2] ** 2, 0)); on = at[:, 2] - ln < low; d[on, :2] *= (np.maximum(need, h_) / np.maximum(h_, 1e-4))[on, None]; c.R[:, j] = flat(mr(-base[:, :, 0], d) @ base, j) if pre[0] == 'C' and LY.any() else mr(-base[:, :, 0], d) @ base; prev = j
        K = o['sk'][:, [0, 2, 4, 6]].copy(); ctr = K.mean(2, keepdims=True)      # columns between two chains: where the sheet bulges further out than the chord, both chains give way
        for j in range(20):
            if j not in s.skc: a, b = (j - 1) % 20, (j + 1) % 20; f = abs((s.an[j] - s.an[a] + 180) % 360 - 180); f = f / (f + abs((s.an[b] - s.an[j] + 180) % 360 - 180)); ch_ = K[:, :, a] * (1 - f) + K[:, :, b] * f; ou = unit(K[:, :, j] - ctr[:, :, 0]); dv = np.maximum(((K[:, :, j] - ch_) * ou).sum(-1), 0)[..., None] * ou; K[:, :, a] += dv * .75; K[:, :, b] += dv * .75
        for i in range(10): chain(f'Skirt{i}_', 3, K[:, :, s.skc[i]], 'B_Pelvis')
        K = o['cp'][:, ::2].copy(); ax = o['sk'].mean((1, 2))[:, None, None]; ou = unit((K - ax) * [1, 1, 0])
        for j in (1, 3, 5, 7): dv = np.maximum(((K[:, :, j] - (K[:, :, j - 1] + K[:, :, j + 1]) / 2) * ou[:, :, j]).sum(-1), 0)[..., None] * ou[:, :, j]; dv[:, 0] = 0; K[:, :, j - 1] += dv * .6; K[:, :, j + 1] += dv * .6
        for i in range(5): chain(f'Cape{i}_', s.m, K[:, :, s.cpc[i]], 'B_Spine2')
def border(V, f): u = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel()[f]; e = np.sort(np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); return np.isin(u, np.unique(q[c == 1])).any(1)      # at an open border inside and outside are not defined
class Mesh:
    """Which points must stay on which side of which surface."""
    def __init__(s, G):
        s.G = G; s.V, s.W, s.F, s.part, NM, ix = G['V'], G['W'], G['g']['f'], G['part'], G['NM'], G['ix']; b = np.char.partition(s.part, '.')[:, 0]; L = np.char.find(s.part.astype(str), '.L') >= 0; fb = b[s.F[:, 0]]; s.b, s.fb = b, fb; z = s.V[:, 2]; s.sk = [j for j, n in enumerate(NM) if n.startswith('Skirt')]; s.cp = [j for j, n in enumerate(NM) if n.startswith('Cape')]
        s.leg = [(np.flatnonzero(np.isin(b, ('Leg', 'Shoe', 'Shoe_sole')) & (L == (q == 'L')) & (z > lo) & (z <= hi)), ix[f'B_{q}_{a}'], ix[f'B_{q}_{e}']) for q in 'LR' for a, e, lo, hi in (('Thigh', 'Calf', .47, 9), ('Calf', 'Foot', .12, .47), ('Foot', 'Toe0', -1, .12))]; aw = lambda q, x: s.W[:, [i for n, i in ix.items() if n.startswith(tuple(f'B_{q}_{y}' for y in x))]].sum(1); s.arm = [(np.flatnonzero(np.isin(b, ('Top', 'Hand', 'Cuff', 'Nails')) & (aw(q, x) > .6)), ix[f'B_{q}_{a}'], ix[f'B_{q}_{e}']) for q in 'LR' for a, e, x in (('UpperArm', 'Forearm', ('UpperArm',)), ('Forearm', 'Hand', ('Forearm',)), ('Hand', 'Finger31', ('Hand', 'Finger')))]; s.SKF = s.F[np.isin(fb, ('Skirt',))]; s.SKI = s.F[np.isin(fb, ('SkirtIn', 'Skirt'))]
        s.BODY = s.F[np.isin(fb, ('Skirt', 'Belt', 'Top'))]; s.BO = border(s.V, s.BODY); s.CV = np.flatnonzero(np.isin(b, ('CapeIn', 'Cape')) & (s.W[:, s.cp].sum(1) > .5)); s.CIF = s.F[fb == 'CapeIn']; s.SV = np.flatnonzero(b == 'Skirt'); s.ROW = np.unique((s.V[s.SV][:, 2] / .06).round().astype(int), return_inverse=True)[1]; s.TV = np.flatnonzero((b == 'Belt') | ((b == 'Top') & (s.V[:, 1] > .02)))
    def legs(s, X, p, gap=.006, limbs=None, SK=None):
        """Leg points outside the coat: (faces of the coat, wanted shift)."""
        o = []; SK = s.SKI if SK is None else SK
        for v, a0, a1 in limbs or s.leg:
            A, B = p[a0], p[a1]; Y = X[v]; t = np.clip((Y - A) @ (B - A) / ((B - A) @ (B - A)), 0, 1); Q = A + t[:, None] * (B - A); r = unit(Y - Q); E = Y + r * gap; k = len(Y); fl = fast.pierce(np.vstack([E, Q]), np.c_[np.arange(k), np.arange(k) + k], X, SK)
            if fl.any(): d, h = fast.nearest(E[fl], X, SK, .25); m = h >= 0; o.append((SK[h[m]], r[fl][m] * np.abs(d[m])[:, None]))
        return (np.concatenate([x[0] for x in o]), np.concatenate([x[1] for x in o])) if o else (np.zeros((0, 3), int), np.zeros((0, 3)))
    def cape(s, X, p, gap=.007):
        """Cape points inside the coat, and coat points behind the cape."""
        d, h = fast.nearest(X[s.CV], X, s.BODY, .09); m = (h >= 0) & ~s.BO[np.maximum(h, 0)] & (d < gap); q = s.BODY[np.maximum(h, 0)]; n = unit(np.cross(X[q[:, 1]] - X[q[:, 0]], X[q[:, 2]] - X[q[:, 0]])); F1 = np.repeat(s.CV[m][:, None], 3, 1); D1 = n[m] * (gap - d[m])[:, None]
        Y = X[s.SV]; k = len(Y); Q = np.array([Y[s.ROW == r].mean(0) for r in range(s.ROW.max() + 1)])[s.ROW]; r = unit(Y - Q); E = Y + r * gap; fl = fast.pierce(np.vstack([E, Q]), np.c_[np.arange(k), np.arange(k) + k], X, s.CIF)
        if fl.any(): d2, h2 = fast.nearest(E[fl], X, s.CIF, .25); m2 = h2 >= 0; F1 = np.vstack([F1, s.CIF[h2[m2]]]); D1 = np.vstack([D1, r[fl][m2] * np.abs(d2[m2])[:, None]])
        F2, D2 = s.legs(X, p, .008, s.arm, s.CIF); return np.vstack([F1, F2]), np.vstack([D1, D2])
def clear(c, G, M, name, its=14):
    """Turns the chains of coat and cape, smoothly in time, until the tests of Mesh are quiet."""
    G_ = G; W = M.W; n = c.n; ends = None if c.loop or name == 'Standing' else G['ss'](0, .10, c.t) * (1 if name == 'Death' else G['ss'](c.t[-1], c.t[-1] - .10, c.t)); md = 'wrap' if c.loop else 'nearest'; log = []
    for ids, test, lim in ((M.sk, M.legs, .45), (M.cp, M.cape, .45)):
        ext = np.zeros((n, len(ids), 3)); R0 = c.R.copy(); ps = {j: ids.index(G['par'][j]) if G['par'][j] in ids else -1 for j in ids}; worst = []; best = (9e9, R0)
        def build(e):
            R = R0.copy(); q = Ro.from_rotvec(e.reshape(-1, 3)).as_matrix().reshape(n, len(ids), 3, 3); cum = [None] * len(ids)
            for k, j in enumerate(ids): cum[k] = q[:, k] @ cum[ps[j]] if ps[j] >= 0 else q[:, k]; R[:, j] = cum[k] @ R0[:, j]
            return R
        for it in range(its):
            c.R = build(ext); p = c.pos(); X = G['skin'](c.R, p); add = np.zeros_like(ext); w = np.zeros(n)
            for f in range(n - 1 if c.loop else n):
                F, D = test(X[f], p[f])
                if not len(F): continue
                l = np.linalg.norm(D, axis=1); w[f] = l.max(); Wq = W[F].mean(1)[:, ids]; Y = X[f][F].mean(1)
                for k, j in enumerate(ids):
                    m = Wq[:, k] > .12
                    if not m.any(): continue
                    b = np.flatnonzero(m)[np.argsort(-l[m])[:10]]; r = Y[b] - p[f, j]; tq = np.cross(r, D[b]) / np.maximum((r * r).sum(1), .07 ** 2)[:, None]; add[f, k] = (.6 * tq[np.argmax(np.linalg.norm(tq, axis=1))] + .4 * tq.mean(0)) * .55
            if c.loop: add[-1] = add[0]; w[-1] = w[0]
            w *= 1 if test == M.legs or not hasattr(c, 'lying') else c.lying < .1; worst.append(w.max()); cost = w.sum()
            if cost < best[0]: best = (cost, c.R)
            if w.max() < .0015: break
            if test == M.legs: q_ = add.reshape(n, 10, 3, 3); add = (.5 * q_ + .25 * np.roll(q_, 1, 1) + .25 * np.roll(q_, -1, 1)).reshape(add.shape) * 1.15      # neighbouring chains give way together
            else: q_ = add.reshape(n, 5, -1, 3); q2 = np.pad(q_, ((0, 0), (1, 1), (0, 0), (0, 0)), mode='edge'); add = (.6 * q_ + .2 * q2[:, :-2] + .2 * q2[:, 2:]).reshape(add.shape) * 1.1
            if test == M.cape and hasattr(c, 'lying'): add *= 1 - G['ss'](.1, .5, c.lying)[:, None, None]      # on the floor the simulation's order counts: cape, coat, man
            if ends is not None: add *= ends[:, None, None]
            if it < its - 4: a = gaussian_filter1d(add[:-1], .9, axis=0, mode='wrap') if c.loop else gaussian_filter1d(add, .9, axis=0, mode='nearest'); add = (np.concatenate([a, a[:1]]) if c.loop else a) * 1.25
            ext = ext + add; an = np.linalg.norm(ext, axis=-1, keepdims=True); ext *= np.minimum(1, lim / np.maximum(an, 1e-9))
        c.R = best[1]; log.append([round(1000 * x) for x in worst])
    print('   clear', name, 'legs in the coat, mm per pass', log[0], '| cape off the coat', log[1])
def lie(c, G, clear_=.005):
    """Death: whatever part of a hanging chain's own cloth still sinks into the floor lifts its bone, from the root of the chain to the tip."""
    ix, NM, W = G['ix'], G['NM'], G['W']; hang = [n for n in NM if n.startswith(('Skirt', 'Cape'))]; sel = {n: np.flatnonzero((W[:, ix[n]] > .30) | ((W[:, ix[n]] > .12) & (W[:, ix[n]] >= .8 * W.max(1)))) for n in hang}
    for it in range(24):
        X = G['skin'](c.R, c.pos()); worst = 0.; dp_ = {n: np.maximum(clear_ - X[:, sel[n], 2].min(1), 0) if len(sel[n]) else np.zeros(c.n) for n in hang}
        for n in hang:
            if not len(sel[n]): continue
            d = dp_[n]; worst = max(worst, d.max()); d = np.maximum(d, .6 * np.maximum(dp_[f"Skirt{(int(n[5]) - 1) % 10}{n[6:]}"], dp_[f"Skirt{(int(n[5]) + 1) % 10}{n[6:]}"])) if n[0] == 'S' else d; d = gaussian_filter1d(maximum_filter1d(d, 3), 1.0) * .55
            if d.max() < 1e-4: continue
            j = ix[n]; b = -c.R[:, j][:, :, 0]; tip = G['g']['tip'][j]; ln = max(np.linalg.norm(tip - G['Bp'][j]) if tip[0] < 8 else .2, .10); t = b * ln; t[:, 2] = np.minimum(t[:, 2] + d, np.maximum(.97 * ln, t[:, 2])); h = np.linalg.norm(t[:, :2], axis=1); t[:, :2] *= (np.sqrt(np.maximum(ln ** 2 - t[:, 2] ** 2, 0)) / np.maximum(h, 1e-4))[:, None]; q = G['minrot'](b, t)
            for i in [i for i in range(len(NM)) if G['under'](i, j)]: c.R[:, i] = q @ c.R[:, i]
    print('   floor lift: deepest before the last pass mm', round(worst * 1000))
def even(c, G, w, its=3, pre='Cape', m=5, qs=range(1, 5)):
    """Neighbouring chains of the cape turn alike where w (per frame) says so: a sheet that hits the floor creases, it does not tear apart."""
    ix, BR = G['ix'], G['BR']; fr = np.flatnonzero(w > .02)
    for _ in range(its):
        for q in qs:
            j = [ix[f'{pre}{i}_{q}'] for i in range(m)]; D = np.array([c.R[fr, k] @ BR[k].T for k in j]); N = D.copy()
            for i in range(m):
                a, b = (D[max(i - 1, 0)], D[min(i + 1, 4)]) if pre == 'Cape' else (D[i - 1], D[(i + 1) % m])
                for n_, f in enumerate(fr): N[i, n_] = Ro.from_matrix(np.array([D[i, n_], a[n_], b[n_]])).mean([1, .5 * w[f], .5 * w[f]]).as_matrix()
            for i, k in enumerate(j): c.R[fr, k] = N[i] @ BR[k]
def settle(c, NM, pre, a, b):
    """Fallen cloth comes to rest: from frame a on its movement runs out and ends in the shape of frame b."""
    f = np.arange(c.n); u = np.clip((f - a) / (c.n - 1 - a), 0, 1); tau = np.where(f < a, f, a + (b - a) * (1 - (1 - u) ** 2)); i = np.minimum(tau.astype(int), c.n - 2)
    for j in [j for j, n in enumerate(NM) if n.startswith(pre)]: A, B = Ro.from_matrix(c.R[i, j]), Ro.from_matrix(c.R[i + 1, j]); c.R[:, j] = (A * Ro.from_rotvec((A.inv() * B).as_rotvec() * (tau - i)[:, None])).as_matrix()
def finish(CL, S0, G):
    G['unrot'] = lambda a, b, u: a if u == 0 or (a == b).all() else b if u == 1 else (Ro.from_matrix(a) * Ro.from_rotvec(u * (Ro.from_matrix(a).inv() * Ro.from_matrix(b)).as_rotvec())).as_matrix()
    s = Sim(G); M = Mesh(G); NM = G['NM']; hang = [i for i, n in enumerate(NM) if n.startswith(('Skirt', 'Cape'))]; only = os.environ.get('ONLY'); D = P / 'work/clip_parts'; D.mkdir(exist_ok=True)
    if only == 'Standing':                                 # first: how coat and cape hang while he stands; every other clip starts from it
        c = CL['Standing']; p, o = s.run(c); s.fit(c, p, o); c.R[-1] = c.R[0]; c.R[:, hang] = c.R[:1, hang]; clear(c, G, M, 'Standing'); c.R[:, hang] = c.R[:1, hang]; np.savez(P / 'work/stand.npz', sk=o['sk'][0], cp=o['cp'][0], R=c.R[0, hang])
    else:
        q = np.load(P / 'work/stand.npz'); c = CL[only]; name = only; R0 = q['R']; s.state = (q['sk'], q['cp']); p, o = s.run(c); s.fit(c, p, o)
        if c.loop: c.R[-1] = c.R[0]
        else:
            w = 1 - G['ss'](0, .12, c.t)
            if name != 'Death': w = np.maximum(w, G['ss'](c.t[-1] - .30, c.t[-1], c.t))
            for k, j in enumerate(hang): a = Ro.from_matrix(c.R[:, j]); b = Ro.from_matrix(np.repeat(R0[k][None], c.n, 0)); c.R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
        if name == 'Death': settle(c, NM, ('Cape', 'Skirt'), 56, 66)
        clear(c, G, M, name, 26 if name == 'Death' else 14)
        if name == 'Death': even(c, G, G['ss'](1.10, 1.30, c.t) * G['ss'](2.0, 1.75, c.t)); lie(c, G)
    np.savez(D / f'{only}.npz', R=c.R, p=c.pos()); print(only.ljust(9), 'n', c.n, 's', round(float(c.t[-1]), 3), c.info)
def merge():
    out = {}
    for n in ('Standing', 'Walking', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'): d = np.load(P / f'work/clip_parts/{n}.npz'); out[n + '|R'], out[n + '|p'] = d['R'], d['p']
    out['Dead|R'], out['Dead|p'] = np.repeat(out['Death|R'][-1:], 31, 0), np.repeat(out['Death|p'][-1:], 31, 0); np.savez_compressed(P / 'work/clips.npz', **out); print('CLIPS written')
if __name__ == '__main__': merge()
