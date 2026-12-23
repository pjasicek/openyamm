"""Hanging cloth, offline: skirt (closed ring with the inner robe across the front), cape, bell sleeves and beard as position-based sheets of nodes; the chains'
bones are turned to follow them. Colliders: legs, trunk, arms, staff, floor; the cape also stays outside the skirt."""
import math
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
P = Path(__file__).resolve().parents[1]
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
class Sim:
    def __init__(s, G):
        s.G = G; ix, Bp = G['ix'], G['Bp']; tip = G['g']['tip']; s.ix = ix; ch = lambda pre, n: np.array([Bp[ix[f'{pre}{q}']] for q in range(1, n + 1)] + [tip[ix[f'{pre}{n}']]])
        A = [ch(f'Skirt{i}_', 3) for i in range(10)]; s.ANG = np.array([-162, -125, -85, -45, -10, 10, 45, 85, 125, 162.]); an = np.array([0, 10, 28, 45, 65, 85, 105, 125, 143, 162, 180, -162, -143, -125, -105, -85, -65, -45, -28, -10.]); s.an = an; c0 = np.array([0, .005]); pol = np.array([[np.hypot(*(q[:2] - c0)) for q in a] for a in A]); zz = A[0][:, 2]; fr = np.linspace(0, 3, 7); X = np.zeros((7, 20, 3)); e = np.r_[s.ANG[-1] - 360, s.ANG, s.ANG[0] + 360]
        for r, f in enumerate(fr):
            rad = np.array([np.interp(f, range(4), q) for q in pol]); rad = np.interp(an, e, np.r_[rad[-1], rad, rad[0]]); rad[0] -= .012; a = np.radians(an); X[r] = np.c_[c0[0] + np.sin(a) * rad, c0[1] - np.cos(a) * rad, np.full(20, np.interp(f, range(4), zz))]
        s.SK = X; s.skc = [int(np.where(an == a)[0][0]) for a in s.ANG]
        C = np.array([ch(f'Cape{i}_', 5) for i in range(5)]); u = np.linspace(0, 4, 9); v = np.linspace(0, 5, 11); Y = np.array([[[np.interp(b, range(5), [np.interp(a, range(6), C[i, :, k]) for i in range(5)]) for k in range(3)] for b in u] for a in v]); s.CP = Y; s.cpc = [0, 2, 4, 6, 8]
        s.SL = {o: ch(f'Sleeve{o}', 2) for o in 'LR'}; s.BE = ch('Beard', 3); s.state = None
    def frame(s, c, p, f0, f1, u):
        """Collider and anchor frames between two frames."""
        G = s.G; ix = s.ix; q = lambda n: p[f0, ix[n]] * (1 - u) + p[f1, ix[n]] * u; Rr = lambda n: G['unrot'](c.R[f0, ix[n]], c.R[f1, ix[n]], u) @ G['BR'][ix[n]].T; return q, Rr
    def run(s, c, warm=2.0):
        G = s.G; ix, Bp = s.ix, G['Bp']; p = c.pos(); n = c.n; S = 6; dt = 1 / 30 / S; g = np.array([0, 0, -14.]) * dt * dt; loop = c.loop; order = list(range(n - 1)) * (2 if n > 60 else 4) + [n - 1] if loop else list(range(n)); steps = []
        if loop or s.state is None: steps += [(order[0], order[0], 0)] * int((warm if s.state is None else .3) * 30 * S)
        for a, b in zip(order[:-1], order[1:]): b_ = n - 1 if loop and b == 0 else b; steps += [(a, b_, (k + 1) / S) for k in range(S)]
        q, Rr = s.frame(c, p, order[0], order[0], 0); Rp, Rs = Rr('B_Pelvis'), Rr('B_Spine2'); at = lambda X, R, o, n_: (X - Bp[ix[n_]]) @ R.T + o
        if s.state is None: sk = at(s.SK, Rp, q('B_Pelvis'), 'B_Pelvis'); cp = at(s.CP, Rs, q('B_Spine2'), 'B_Spine2'); sl = {o: at(s.SL[o], Rr(f'B_{o}_Forearm'), q(f'B_{o}_Forearm'), f'B_{o}_Forearm') for o in 'LR'}; be = at(s.BE, Rs, q('B_Spine2'), 'B_Spine2')
        else: sk, cp, sl, be = [({k: v.copy() for k, v in x.items()} if isinstance(x, dict) else x.copy()) for x in s.state]
        vs, vc, vl, vb = sk.copy(), cp.copy(), {o: sl[o].copy() for o in 'LR'}, be.copy(); L = lambda X, ax: np.linalg.norm(np.diff(X, axis=ax), axis=2)
        Lv, Lh = L(s.SK, 0), np.linalg.norm(np.roll(s.SK, -1, 1) - s.SK, axis=2); Kv, Kh = L(s.CP, 0), L(s.CP, 1); out = {k: [] for k in ('sk', 'cp', 'L', 'R', 'be')}; kp = np.array([1, .30, .030, .014, .008, .005, .003])[:, None, None]
        if getattr(c, 'death', False): kp = np.array([1, .30, .020, .006, .002, .001, .0005])[:, None, None]
        rec = len(steps) - (n - 1) * S; done = 0; wind = np.array([0, getattr(c, 'wind', 0.) * dt, 0]); dk, dc = getattr(c, 'drag', (.970, .968))      # the air stands still while he walks: it streams back past him
        def caps(X, C):
            for A, B, r in C:
                ab = B - A; t = np.clip(((X - A) @ ab) / (ab @ ab), 0, 1); e = X - A - ab * t[..., None]; l = np.linalg.norm(e, axis=-1); m = l < r
                if m.any(): X[m] += (e[m] / np.maximum(l[m], 1e-6)[:, None]) * (r - l[m])[:, None]
        OUT = np.c_[np.sin(np.radians(s.an)), -np.cos(np.radians(s.an)), np.zeros(20)]
        def tent(X, C, o):
            """Skirt nodes stay outside the legs along their own outward direction, however far a leg swings."""
            for A, B, r in C:
                ab = B - A; w0 = X - A; b_ = o @ ab; d_ = (X * 0 + w0 * o[None]).sum(-1); e_ = w0 @ ab; cc = ab @ ab; t = np.clip((e_ - b_[None] * d_) / np.maximum(cc - b_ ** 2, 1e-6)[None], 0, 1); rel = X - A - ab * t[..., None]; al = (rel * o[None]).sum(-1); lat = np.linalg.norm(rel - al[..., None] * o[None], axis=-1); need = np.where(lat < r, np.sqrt(np.maximum(r * r - lat * lat, 0)) - al, 0); X += np.minimum(np.maximum(need, 0), .5)[..., None] * o[None]
        def pairs(X, a, b, L0, lo, hi, wa=.5):             # keep |b-a| within [lo,hi] of its length
            d = X[b] - X[a]; l = np.linalg.norm(d, axis=-1); t = np.clip(l, lo * L0, hi * L0); d *= ((l - t) / np.maximum(l, 1e-9))[..., None]; X[a] += d * wa; X[b] -= d * (1 - wa)
        def record(): out['sk'].append(sk.copy()); out['cp'].append(cp.copy()); out['be'].append(be.copy()); [out[o].append(sl[o].copy()) for o in 'LR']
        for k, (f0, f1, u) in enumerate(steps):
            if k == rec: record()
            q, Rr = s.frame(c, p, f0, f1, u); Rp, Rs = Rr('B_Pelvis'), Rr('B_Spine2'); op, os_ = q('B_Pelvis'), q('B_Spine2'); T = at(s.SK, Rp, op, 'B_Pelvis'); TC = at(s.CP, Rs, os_, 'B_Spine2')
            legs = [(q(f'B_{o}_Thigh'), q(f'B_{o}_Calf'), .116) for o in 'LR'] + [(q(f'B_{o}_Calf'), q(f'B_{o}_Foot'), .116) for o in 'LR'] + [(q(f'B_{o}_Foot'), q(f'B_{o}_Toe0') * 1.6 - q(f'B_{o}_Foot') * .6, .085) for o in 'LR']; legs = [(A, B, r * 1.32) for A, B, r in legs] if getattr(c, 'death', False) else legs; st = c.R[f1, ix['Staff']][:, 1]; o_ = q('Staff'); staff = [(o_ - st * 1.18, o_ + st * .9, .050)]
            trunk = [(op, os_, .165), (os_, q('B_Neck'), .135)]; arms = [(q(f'B_{o}_{a}'), q(f'B_{o}_{b}'), .082) for o in 'LR' for a, b in (('UpperArm', 'Forearm'), ('Forearm', 'Hand'))]
            x = sk + (sk - vs) * dk + (1 - dk) * wind * .6 + g; vs = sk; x += (T - x) * kp; sk = x
            y = cp + (cp - vc) * dc + (1 - dc) * wind + g; vc = cp; y += (TC - y) * np.array([1, .12, .006, .003] + [.0015] * 7)[:, None, None]; cp = y
            for it in range(5):
                tent(sk[1:], legs, OUT @ Rp.T)
                if it % 2 == 0: caps(sk[1:], staff)
                for a in (0, 1): i = np.arange(a, 6, 2); pairs(sk, i, i + 1, Lv[i], .97, 1.0, .35 if it < 4 else .0)
                for a in (0, 1): i = np.arange(a, 20, 2); xt = sk.transpose(1, 0, 2).copy(); pairs(xt, i, (i + 1) % 20, Lh.T[i], .62, 1.05); sk = xt.transpose(1, 0, 2)
                sk[..., 2] = np.maximum(sk[..., 2], .022); sk[0] = T[0]
                caps(cp[1:], trunk + arms + staff)
                # outside the skirt: compare radii in the pelvis frame
                lq = (cp - op) @ Rp; ls = (sk - op) @ Rp; w = lq[..., 2] < ls[0, :, 2].mean() + .03
                if w.any():
                    d2 = ((lq[w][:, None] - ls.reshape(-1, 3)[None]) ** 2).sum(-1); nn = np.argsort(d2, 1)[:, :3]; wgt = 1 / (np.take_along_axis(d2, nn, 1) + 1e-5); wgt /= wgt.sum(1)[:, None]; rs = np.linalg.norm(ls.reshape(-1, 3)[nn][..., :2], axis=-1); need = (rs * wgt).sum(1) + .068 + .030 * np.clip(-lq[w][:, 2] - .3, 0, 1); r = np.linalg.norm(lq[w][:, :2], axis=1); mv_ = np.maximum(need - r, 0) * .7; dr = np.c_[lq[w][:, :2] / np.maximum(r, 1e-6)[:, None] * mv_[:, None], 0 * mv_]; cp[w] += dr @ Rp.T
                for a in (0, 1): i = np.arange(a, 10, 2); pairs(cp, i, i + 1, Kv[i], .97, 1.0, .35 if it < 4 else .0)
                for a in (0, 1): i = np.arange(a, 8, 2); xt = cp.transpose(1, 0, 2).copy(); pairs(xt, i, i + 1, Kh.T[i], .70, 1.03); cp = xt.transpose(1, 0, 2)
                cp[..., 2] = np.maximum(cp[..., 2], .016); cp[0] = TC[0]
            for o in 'LR':
                Rf = Rr(f'B_{o}_Forearm'); T_ = at(s.SL[o], Rf, q(f'B_{o}_Forearm'), f'B_{o}_Forearm'); x = sl[o] + (sl[o] - vl[o]) * .87 + g * 1.5; vl[o] = sl[o]; x += (T_ - x) * .0012; sl[o] = x; d0 = unit(T_[1] - T_[0])
                for it in range(4):
                    x[0] = T_[0]
                    for j in (1, 2):
                        e = unit(x[j] - x[j - 1]); lim = .30 if j == 1 else -.1; cs = e @ d0      # the bell stays under its arm
                        if cs < lim: e = unit(e + d0 * (lim - cs + .05))
                        x[j] = x[j - 1] + e * np.linalg.norm(s.SL[o][j] - s.SL[o][j - 1])
                    lq = (x - op) @ Rp; ls = ((sk - op) @ Rp).reshape(-1, 3)
                    for j in (1, 2):
                        if lq[j, 2] < .12: d = ((ls - lq[j]) ** 2).sum(1); m = np.argsort(d)[:4]; need = np.linalg.norm(ls[m][:, :2], axis=1).max() + (.06 if o == 'L' else .085) + .035 * j; r = np.linalg.norm(lq[j, :2]); x[j] += (Rp @ np.r_[lq[j, :2] / max(r, 1e-6) * max(0, need - r) * .6, 0])
                    lt = (x - op) @ Rs                      # and clear of the trunk above the belt, which leans with the chest
                    for j in (1, 2):
                        if .10 < lt[j, 2] < .45: r = np.linalg.norm(lt[j, :2]); x[j] += Rs @ np.r_[lt[j, :2] / max(r, 1e-6) * max(0, .165 + .035 * j + .03 - r) * .6, 0]
                    if o == 'L':                           # the bell hangs behind the shaft; where the shaft runs back under the forearm it hangs on the outside
                        A_, B_ = q('B_L_Forearm'), q('B_L_Hand'); fa = B_ - A_; fl = np.linalg.norm(fa); fa = fa / fl; dn = np.array([0, 0, -1.]) + fa * fa[2]; dn = dn / max(np.linalg.norm(dn), .25); lat = np.cross(fa, dn); lat *= 1. if lat @ ((A_ + B_) / 2 - op) >= 0 else -1.; s0 = o_ - A_; sd = st @ dn
                        for j in (1, 2):
                            z_ = max(float((x[j] - A_) @ dn), .05); y_ = (z_ - s0 @ dn) / sd if abs(sd) > .25 else 0.; hit = s0 + st * y_; al = hit @ fa
                            if y_ < -1.17 or y_ > .1 and abs(sd) > .25: continue
                            if al - .045 > .50 * fl: x[j] -= fa * np.clip((x[j] - A_) @ fa - (al - .045), 0, .03)
                            elif al > .15 * fl: x[j] += lat * np.clip(min(hit @ lat + .075, .20 if getattr(c, 'death', False) else .13) - (x[j] - A_) @ lat, 0, .05 if getattr(c, 'death', False) else .015)
                    x[:, 2] = np.maximum(x[:, 2], .02)
            T_ = at(s.BE, Rs, os_, 'B_Spine2'); x = be + (be - vb) * .95 + g; vb = be; x += (T_ - x) * (.006 if getattr(c, 'death', False) else .035); be = x
            for it in range(4):
                x[0] = T_[0]
                for j in (1, 2, 3): e = unit(x[j] - x[j - 1]); x[j] = x[j - 1] + e * np.linalg.norm(s.BE[j] - s.BE[j - 1])
                lq = (x - os_) @ Rs; lr = s.BE - Bp[ix['B_Spine2']]; lq[:, 1] = np.minimum(lq[:, 1], lr[:, 1] - .008 + np.array([0, .020, .100, .200]) * (np.clip(1 - 1.15 * abs(Rs[2, 2]), 0, 1) ** 2 if getattr(c, 'death', False) else 0)); lq[:, 0] = np.clip(lq[:, 0], -.05, .05); x[:] = lq @ Rs.T + os_
            if k >= rec and (k - rec + 1) % S == 0: record()
        s.last = (sk, cp, sl, be); return p, {k: (np.array(v)) for k, v in out.items()}
    def len_(s, pre, i, k): j = s.ix[f'{pre}{i + 1}']; e = s.G['Bp'][s.ix[f'{pre}{i + 2}']] if i < k - 1 else s.G['g']['tip'][j]; return float(np.linalg.norm(e - s.G['Bp'][j]))
    def fit(s, c, p, o):
        G = s.G; ix, BR = s.ix, G['BR']; n = c.n; mr = G['minrot']
        def sm(x, sg=.8): return gaussian_filter1d(x[:-1], sg, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if c.loop else gaussian_filter1d(x, sg, axis=0, mode='nearest')
        def chain(pre, k, X, par):
            low = (.115 if pre.startswith('Sleeve') else .045) if getattr(c, 'death', False) else .030; Xs = sm(X); prev = ix[par]; at = p[:, prev]        # every bone aims at its target from where its joint really is, so nothing adds up along the chain
            for i in range(k): j = ix[f'{pre}{i + 1}']; at = at + np.einsum('nab,b->na', c.R[:, prev], G['loc'][j]); base = c.R[:, prev] @ (BR[prev].T @ BR[j]); d = Xs[:, i + 1] - at; ln = s.len_(pre, i, k); d[:, 2] = np.maximum(d[:, 2], np.maximum(low - at[:, 2], -ln)); h_ = np.linalg.norm(d[:, :2], axis=1); need = np.sqrt(np.maximum(ln ** 2 - d[:, 2] ** 2, 0)); on = at[:, 2] - ln < low; d[on, :2] *= (np.maximum(need, h_) / np.maximum(h_, 1e-4))[on, None]; c.R[:, j] = mr(-base[:, :, 0], d) @ base; prev = j
        K = o['sk'][:, [0, 2, 4, 6]].copy(); ctr = K[:, :, :].mean(2, keepdims=True)      # columns between two chains: where the sheet bulges further out than the chord, both chains give way
        for j in range(20):
            if j not in s.skc and s.an[j] != 0:
                a, b = (j - 1) % 20, (j + 1) % 20; f = abs((s.an[j] - s.an[a] + 180) % 360 - 180); f = f / (f + abs((s.an[b] - s.an[j] + 180) % 360 - 180)); ch_ = K[:, :, a] * (1 - f) + K[:, :, b] * f; ou = unit(K[:, :, j] - ctr[:, :, 0]); dv = np.maximum(((K[:, :, j] - ch_) * ou).sum(-1), 0)[..., None] * ou; K[:, :, a] += dv * .75; K[:, :, b] += dv * .75
        for i in range(10): chain(f'Skirt{i}_', 3, K[:, :, s.skc[i]], 'B_Pelvis')
        K = o['cp'][:, ::2].copy(); ax = o['sk'].mean((1, 2))[:, None, None]; ou = unit((K - ax) * [1, 1, 0])
        for j in (1, 3, 5, 7): dv = np.maximum(((K[:, :, j] - (K[:, :, j - 1] + K[:, :, j + 1]) / 2) * ou[:, :, j]).sum(-1), 0)[..., None] * ou[:, :, j]; dv[:, 0] = 0; K[:, :, j - 1] += dv * .6; K[:, :, j + 1] += dv * .6
        for i in range(5): chain(f'Cape{i}_', 5, K[:, :, s.cpc[i]], 'B_Spine2')
        for q in 'LR': chain(f'Sleeve{q}', 2, o[q], f'B_{q}_Forearm')
        chain('Beard', 3, o['be'], 'B_Spine2')
def apart(c, G, name):
    """Last correction on the real mesh: a bell that still sits in robe, belt or chest swings out from the trunk; a shoulder that shows through the
    mantle's shoulder plate lifts the plate. Both smooth in time."""
    import fast
    from scipy.ndimage import maximum_filter1d
    ix, NM, W, V, F, part = G['ix'], G['NM'], G['W'], G['V'], G['g']['f'], G['part']; base = np.char.partition(part, '.')[:, 0]; fp = base[F[:, 0]]; arm = {s: W[:, [ix[x] for x in NM if x.startswith((f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', f'Sleeve{s}', f'B_{s}_Finger'))]].sum(1) for s in 'LR'}
    trunk = F[np.isin(fp, ('Skirt', 'Belt', 'Medal')) | ((fp == 'Top') & ((arm['L'] + arm['R'])[F].max(1) < .15))]; bell = {s: np.flatnonzero((base == 'Top') & (arm[s] > .97) & (W[:, [ix[f'Sleeve{s}1'], ix[f'Sleeve{s}2']]].sum(1) > .25)) for s in 'LR'}
    fN = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); MN = F[(fp == 'Mantle') & (fN[:, 2] > 0)]; TU = np.flatnonzero((base == 'Top') & (V[:, 2] > 1.42) & (np.abs(V[:, 0]) < .30)); md = 'wrap' if c.loop else 'nearest'; w = np.ones(c.n) if c.loop or name == 'Death' else G['ss'](0, .10, c.t) * G['ss'](c.t[-1], c.t[-1] - .10, c.t)
    u = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel()[trunk]; ed_ = np.sort(np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1); qe, ce = np.unique(ed_, axis=0, return_counts=True); rim = np.isin(u, np.unique(qe[ce == 1])).any(1)      # at an open border inside and outside are not defined
    sm = lambda d: gaussian_filter1d(maximum_filter1d(d, 5, mode=md), 1.2, mode=md) * w; tot = [0., 0.]; lift = {s: np.zeros(c.n) for s in 'LR'}
    for it in range(6):
        p = c.pos(); X = G['skin'](c.R, p); dm = {s: np.zeros(c.n) for s in 'LR'}; ds = {s: np.zeros(c.n) for s in 'LR'}
        for f in range(c.n):
            for s in 'LR':
                Y = X[f, bell[s]]; d, h = fast.nearest(Y, X[f], trunk, .07); e = np.where((h >= 0) & ~rim[np.maximum(h, 0)], -d, -1); ds[s][f] = max(float(e.max()) + .004, 0) if e.max() > .001 else 0
                q = TU[(V[TU, 0] > 0) == (s == 'L')]; Y = X[f, q]; k = len(Y); Q = Y * [.55, 1, 1] + X[f, TU].mean(0) * [.45, 0, 0] - [0, 0, .12]; fl = fast.pierce(np.vstack([Y, Q]), np.c_[np.arange(k), np.arange(k) + k], X[f], MN)
                if fl.any(): d, h = fast.nearest(Y[fl], X[f], MN, .1); dm[s][f] = float(np.abs(d).max()) + .004
        tot = [max(tot[0], *(x.max() for x in ds.values())), max(tot[1], *(x.max() for x in dm.values()))]
        if max(x.max() for x in (*ds.values(), *dm.values())) < 1e-4: break
        for s, k in (('L', 1), ('R', -1)):
            if ds[s].max() > 0:
                a = sm(ds[s]); o = p[:, ix[f'Sleeve{s}2']] - p[:, ix['B_Pelvis']]; o[:, 2] = 0; o = unit(o)
                for j in (ix[f'Sleeve{s}1'], ix[f'Sleeve{s}2']): b = -c.R[:, j][:, :, 0]; c.R[:, j] = G['minrot'](b, b + o * (a / .16)[:, None]) @ c.R[:, j]
            if dm[s].max() > 0:
                a = np.minimum(sm(dm[s]) / .17, .24 - lift[s]).clip(0); lift[s] += a; sp = ix['B_Spine2']; q = c.R[:, sp] @ G['BR'][sp].T; j = ix[f'Mantle{s}']; c.R[:, j] = q @ G['rv'](np.outer(-k * a, (0, 1, 0))) @ q.transpose(0, 2, 1) @ c.R[:, j]
    print('   apart', name, 'bell mm', round(tot[0] * 1000), 'mantle mm', round(tot[1] * 1000), 'lift deg', {s: round(float(np.degrees(x.max()))) for s, x in lift.items()}, 'passes', it + 1)
def lie(c, G, clear=.005):
    """Death: whatever part of a hanging chain's own cloth still sinks into the floor lifts its bone, from the root of the chain to the tip."""
    from scipy.ndimage import maximum_filter1d
    ix, NM, W = G['ix'], G['NM'], G['W']; hang = [n for n in NM if n.startswith(('Skirt', 'Cape', 'Sleeve'))]; sel = {n: np.flatnonzero(W[:, ix[n]] > .30) for n in hang}
    for it in range(10):
        X = G['skin'](c.R, c.pos()); worst = 0.
        for n in hang:
            if not len(sel[n]): continue
            d = np.maximum(clear - X[:, sel[n], 2].min(1), 0); worst = max(worst, d.max()); d = gaussian_filter1d(maximum_filter1d(d, 3), 1.0) * .55
            if d.max() < 1e-4: continue
            j = ix[n]; b = -c.R[:, j][:, :, 0]; tip = G['g']['tip'][j]; ln = np.linalg.norm(tip - G['Bp'][j]) if np.isfinite(tip).all() else .2; ln = max(ln, .10); t = b * ln; t[:, 2] = np.minimum(t[:, 2] + d, np.maximum((.30 if n.startswith('Sleeve') else .97) * ln, t[:, 2])); h = np.linalg.norm(t[:, :2], axis=1); t[:, :2] *= (np.sqrt(np.maximum(ln ** 2 - t[:, 2] ** 2, 0)) / np.maximum(h, 1e-4))[:, None]; c.R[:, j] = G['minrot'](b, t) @ c.R[:, j]
    print('floor lift: deepest before the last pass mm', round(worst * 1000))
def settle(c, NM, pre, a, b):
    """Fallen cloth comes to rest: from frame a on its movement runs out and ends in the shape of frame b. Later the cape bunched up under the body and the staff hand's bell swung over the shaft."""
    from scipy.spatial.transform import Rotation as Ro
    f = np.arange(c.n); u = np.clip((f - a) / (c.n - 1 - a), 0, 1); tau = np.where(f < a, f, a + (b - a) * (1 - (1 - u) ** 2)); i = np.minimum(tau.astype(int), c.n - 2)
    for j in [j for j, n in enumerate(NM) if n.startswith(pre)]: A, B = Ro.from_matrix(c.R[i, j]), Ro.from_matrix(c.R[i + 1, j]); c.R[:, j] = (A * Ro.from_rotvec((A.inv() * B).as_rotvec() * (tau - i)[:, None])).as_matrix()
def finish(CL, S0, G):
    from scipy.spatial.transform import Rotation as Ro, Slerp
    G['unrot'] = lambda a, b, u: a if u == 0 or (a == b).all() else b if u == 1 else (Ro.from_matrix(a) * Ro.from_rotvec(u * (Ro.from_matrix(a).inv() * Ro.from_matrix(b)).as_rotvec())).as_matrix()
    G['BR'] = G['BR']; s = Sim(G); NM = G['NM']; ix = G['ix']; hang = [i for i, n in enumerate(NM) if n.startswith(('Skirt', 'Cape', 'Sleeve', 'Beard'))]; out = {}
    c = CL['Standing']; p, o = s.run(c); s.fit(c, p, o); stand = tuple(({q: o[q][0] for q in 'LR'}) if k == 'sl' else o[k][0] for k in ('sk', 'cp', 'sl', 'be')); R0 = c.R[0, hang].copy(); c.R[-1] = c.R[0]
    import os; only = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None      # ONLY=Death: the other clips stay as they are in work/clips.npz
    if only: out = dict(np.load(P / 'work/clips.npz'))
    for name, c in CL.items():
        if only and name not in only: continue
        if name != 'Standing':
            s.state = stand; p, o = s.run(c); s.fit(c, p, o)
            if c.loop: c.R[-1] = c.R[0]
            else:
                w = 1 - G['ss'](0, .10, c.t)
                if name != 'Death': w = np.maximum(w, G['ss'](c.t[-1] - .30, c.t[-1], c.t))
                for k, j in enumerate(hang): a = Ro.from_matrix(c.R[:, j]); b = Ro.from_matrix(np.repeat(R0[k][None], c.n, 0)); c.R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
        if name == 'Death': settle(c, NM, 'Cape', 48, 56.4); settle(c, NM, 'SleeveL', 56, 64)
        if name != 'Standing': apart(c, G, name)
        if name == 'Death': lie(c, G)
        p = c.pos(); out[name + '|R'], out[name + '|p'] = c.R, p; print(name.ljust(9), 'n', c.n, 's', round(float(c.t[-1]), 3), c.info)
    d = out['Death|R']; out['Dead|R'], out['Dead|p'] = np.repeat(d[-1:], 31, 0), np.repeat(out['Death|p'][-1:], 31, 0); np.savez_compressed(P / 'work/clips.npz', **out); print('CLIPS written')
