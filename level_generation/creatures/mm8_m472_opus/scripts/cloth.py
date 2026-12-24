"""Hanging cloth, offline: the skirt as a ring of nodes, the bells' four chains, both cord ends and the hair tips as strings of nodes; the chains' bones are turned to follow them.
Colliders: legs under the robe, the cuirass (rigid, from its own mesh), the moving skirt, the floor."""
import math, multiprocessing
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates, maximum_filter
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; C0 = np.array([0, -.037]); ANG = np.array([-162, -125, -85, -45, -12, 12, 45, 85, 125, 162.]); STR = {'SleeveLa': 2, 'SleeveLb': 2, 'SleeveRa': 2, 'SleeveRb': 2, 'CordR': 3, 'CordL': 3, 'HairB': 3}
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
ONE_OUT = {}
def _call(n): return _ONE(n)
class Sim:
    def __init__(s, G):
        s.G = G; ix, Bp = G['ix'], G['Bp']; tip = G['g']['tip']; s.ix = ix; s.par = {k: G['NM'][G['par'][ix[k + ('_1' if k.startswith('Skirt') else '1')]]] for k in STR}; ch = lambda pre, n: np.array([Bp[ix[f'{pre}{q}']] for q in range(1, n + 1)] + [tip[ix[f'{pre}{n}']]])
        A = [ch(f'Skirt{i}_', 3) for i in range(10)]; an = np.array([0, 12, 28, 45, 65, 85, 105, 125, 143, 162, 180, -162, -143, -125, -105, -85, -65, -45, -28, -12.]); s.an = an; pol = np.array([[np.hypot(*(q[:2] - C0)) for q in a] for a in A]); zz = A[0][:, 2]; fr = np.linspace(0, 3, 7); X = np.zeros((7, 20, 3)); e = np.r_[ANG[-1] - 360, ANG, ANG[0] + 360]
        for r, f in enumerate(fr):
            rad = np.array([np.interp(f, range(4), q) for q in pol]); rad = np.interp(an, e, np.r_[rad[-1], rad, rad[0]]); a = np.radians(an); X[r] = np.c_[C0[0] + np.sin(a) * rad, C0[1] - np.cos(a) * rad, np.full(20, np.interp(f, range(4), zz))]
        s.SK = X; s.skc = [int(np.where(an == a)[0][0]) for a in ANG]; s.S = {k: ch(k, n) for k, n in STR.items()}; s.state = None
        m = np.isin(G['base_'], ('Cuirass', 'RimArm', 'RimWaist1', 'RimWaist2')); F = G['g']['f']; F = F[m[F].all(1)]; q = G['V'][F]; pts = np.concatenate([q[:, 0] * a + q[:, 1] * b + q[:, 2] * (1 - a - b) for a, b in ((1, 0), (0, 1), (0, 0), (.33, .33), (.6, .2), (.2, .6), (.2, .2), (.5, .5), (.5, 0), (0, .5))]); RG = np.zeros((24, 36)); i = ((pts[:, 2] - 1.0) / .02).round().astype(int); a = np.arctan2(pts[:, 0], -(pts[:, 1] - C0[1])); k = (a / (2 * np.pi) * 36).round().astype(int) % 36; ok = (i >= 0) & (i < 24); np.maximum.at(RG, (i[ok], k[ok]), np.hypot(pts[ok, 0], pts[ok, 1] - C0[1])); s.RG = np.maximum(RG, maximum_filter(RG, (3, 3), mode=('nearest', 'wrap')) * (RG == 0))      # the cuirass as radius by height and direction
    def plate_r(s, q): return map_coordinates(np.pad(s.RG, ((0, 0), (0, 1)), mode='wrap'), [np.clip((q[..., 2] - 1.0) / .02, 0, 23), (np.arctan2(q[..., 0], -(q[..., 1] - C0[1])) / (2 * np.pi) * 36) % 36], order=1) * ((q[..., 2] > .985) & (q[..., 2] < 1.44))
    def run(s, c, warm=2.0):
        G = s.G; ix, Bp, BR = s.ix, G['Bp'], G['BR']; p = c.pos(); n = c.n; S = 6; dt = 1 / 30 / S; g = np.array([0, 0, -14.]) * dt * dt; loop = c.loop; dead = getattr(c, 'death', False); order = list(range(n - 1)) * (2 if n > 60 else 4) + [n - 1] if loop else list(range(n)); steps = []
        if loop or s.state is None: steps += [(order[0], order[0], 0)] * int((warm if s.state is None else .3) * 30 * S)
        for a, b in zip(order[:-1], order[1:]): b_ = n - 1 if loop and b == 0 else b; steps += [(a, b_, (k + 1) / S) for k in range(S)]
        need = sorted({'B_Pelvis', 'B_Spine', 'B_Head', *(f'B_{o}_{x}' for o in 'LR' for x in ('UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0'))}); RT = {k: np.einsum('nab,cb->nac', c.R[:, ix[k]], BR[ix[k]]) for k in need}
        def frame(f0, f1, u):
            Q, R = {}, {}
            for k in need:
                j = ix[k]; Q[k] = p[f0, j] * (1 - u) + p[f1, j] * u; A, B = RT[k][f0], RT[k][f1]
                if u and f0 != f1: M = A * (1 - u) + B * u; U_, _, V_ = np.linalg.svd(M); M = U_ @ V_
                else: M = A
                R[k] = M
            return Q, R
        Q, R = frame(order[0], order[0], 0); at = lambda X, k: (X - Bp[ix[k]]) @ R[k].T + Q[k]
        if s.state is None: sk = at(s.SK, 'B_Pelvis'); st = {k: at(v, s.par[k]) for k, v in s.S.items()}
        else: sk, st = s.state[0].copy(), {k: v.copy() for k, v in s.state[1].items()}
        vs, vt = sk.copy(), {k: v.copy() for k, v in st.items()}; Lv, Lh = np.linalg.norm(np.diff(s.SK, axis=0), axis=2), np.linalg.norm(np.roll(s.SK, -1, 1) - s.SK, axis=2); out = {'sk': [], **{k: [] for k in STR}}; kp = np.array([1, .30, .10, .055, .035, .024, .016] if not dead else [1, .30, .020, .006, .002, .001, .0005])[:, None, None]; rec = len(steps) - (n - 1) * S; wind = np.array([0, getattr(c, 'wind', 0.) * dt, 0]); dk = getattr(c, 'drag', .970); OUT = np.c_[np.sin(np.radians(s.an)), -np.cos(np.radians(s.an)), np.zeros(20)]
        def tent(X, C, o):
            """Skirt nodes stay outside the legs along their own outward direction, however far a leg swings."""
            for A, B, r in C: ab = B - A; w0 = X - A; b_ = o @ ab; d_ = (w0 * o[None]).sum(-1); e_ = w0 @ ab; cc = ab @ ab; t = np.clip((e_ - b_[None] * d_) / np.maximum(cc - b_ ** 2, 1e-6)[None], 0, 1); rel = X - A - ab * t[..., None]; al = (rel * o[None]).sum(-1); lat = np.linalg.norm(rel - al[..., None] * o[None], axis=-1); nd = np.where(lat < r, np.sqrt(np.maximum(r * r - lat * lat, 0)) - al, 0); X += np.minimum(np.maximum(nd, 0), .5)[..., None] * o[None]
        HI = np.array([1.05, 1.05, 1.08, 1.12, 1.18, 1.24, 1.30])
        def pairs(X, a, b, L0, lo, hi, wa=.5): d = X[b] - X[a]; l = np.linalg.norm(d, axis=-1); t = np.clip(l, lo * L0, hi * L0); d *= ((l - t) / np.maximum(l, 1e-9))[..., None]; X[a] += d * wa; X[b] -= d * (1 - wa)
        def record(): out['sk'].append(sk.copy()); [out[k].append(v.copy()) for k, v in st.items()]
        def outside(x, off):
            """Points stay `off` outside the skirt sheet (pelvis frame) and the cuirass (chest frame)."""
            op, Rp = Q['B_Pelvis'], R['B_Pelvis']; q = (x - op) @ Rp + Bp[0]; ls = (sk - op) @ Rp + Bp[0]; m = q[:, 2] < .985
            if m.any():
                a = np.arctan2(q[m, 0], -(q[m, 1] - C0[1])); sa = np.arctan2(ls[..., 0], -(ls[..., 1] - C0[1])).ravel(); d2 = ((a[:, None] - sa[None] + np.pi) % (2 * np.pi) - np.pi) ** 2 * .06 + (q[m, 2][:, None] - ls[..., 2].ravel()[None]) ** 2; nn = np.argsort(d2, 1)[:, :4]; w = 1 / (np.take_along_axis(d2, nn, 1) + 1e-4); w /= w.sum(1)[:, None]; rs = (np.hypot(ls[..., 0], ls[..., 1] - C0[1]).ravel()[nn] * w).sum(1); r = np.hypot(q[m, 0], q[m, 1] - C0[1]); e = np.clip(rs + off[m] - r, 0, .05); u = np.c_[q[m, 0], q[m, 1] - C0[1]] / np.maximum(r, 1e-6)[:, None]; x[m] += np.c_[u * e[:, None], 0 * e] @ Rp.T
            q = (x - Q['B_Spine']) @ R['B_Spine'] + Bp[ix['B_Spine']]; r = np.hypot(q[:, 0], q[:, 1] - C0[1]); rp = s.plate_r(q); e = np.where(rp > 0, np.clip(rp + off - r, 0, .05), 0)
            if e.any(): x += np.c_[q[:, 0] / np.maximum(r, 1e-6) * e, (q[:, 1] - C0[1]) / np.maximum(r, 1e-6) * e, 0 * e] @ R['B_Spine'].T
        for k, (f0, f1, u) in enumerate(steps):
            if k == rec: record()
            Q, R = frame(f0, f1, u); T = at(s.SK, 'B_Pelvis'); big = 1.25 if dead else 1; legs = [(Q[f'B_{o}_Thigh'], Q[f'B_{o}_Calf'], .068 * big) for o in 'LR'] + [(Q[f'B_{o}_Calf'], Q[f'B_{o}_Foot'], .078 * big) for o in 'LR'] + [(Q[f'B_{o}_Foot'] * 1.25 - Q[f'B_{o}_Toe0'] * .25, Q[f'B_{o}_Toe0'] * 1.5 - Q[f'B_{o}_Foot'] * .5, .082 * big) for o in 'LR']
            x = sk + (sk - vs) * dk + (1 - dk) * wind * .6 + g; vs = sk; x += (T - x) * kp; sk = x
            for it in range(5):
                tent(sk[1:], legs, OUT @ R['B_Pelvis'].T)
                for a in (0, 1): i = np.arange(a, 6, 2); pairs(sk, i, i + 1, Lv[i], .97, 1.0, .35 if it < 4 else .0)
                for a in (0, 1): i = np.arange(a, 20, 2); xt = sk.transpose(1, 0, 2).copy(); pairs(xt, i, (i + 1) % 20, Lh.T[i], .62, HI); sk = xt.transpose(1, 0, 2)
                sk[..., 2] = np.maximum(sk[..., 2], .016); sk[0] = T[0]
            for nme, n_ in STR.items():
                pr = s.par[nme]; T_ = at(s.S[nme], pr); X = st[nme]; kind = nme[:4]; T_ = np.vstack([T_[:2], T_[2:] * .25 + at(s.S[nme], 'B_Spine')[2:] * .75]) if kind == 'Hair' and not dead else T_; dm, stiff, gg = {'Slee': (.82, .0030, 9.0), 'Cord': (.93, .0045, 1.3), 'Hair': (.88, .10, 1.0)}[kind]; dm = min(dm, .92) if dead else dm; x = X + (X - vt[nme]) * dm + (1 - dm) * wind * .5 + g * gg; vt[nme] = X
                x += (T_ - x) * (stiff * (.4 if dead and kind == 'Hair' else .40 if dead else 1)); ln = np.linalg.norm(np.diff(s.S[nme], axis=0), axis=1); off = {'Slee': np.array([0, .055, .040]), 'Cord': np.array([.017] * n_ + [.026]), 'Hair': np.array([.012] * (n_ + 1))}[kind]
                for it in range(4):
                    x[0] = T_[0]
                    for j in range(1, n_ + 1):
                        e = unit(x[j] - x[j - 1])
                        if kind == 'Slee':                 # a bell cannot fold back along its own forearm: it stays at least 38 degrees off it
                            F_ = unit(Q[pr[:4] + 'Hand'] - Q[pr]); bk = e @ -F_; lim = .79
                            if bk > lim: lat = e + F_ * bk; dn = unit(T_[1] - T_[0]); dn = dn - F_ * (dn @ F_); lat = unit(unit(lat) * min(1, np.linalg.norm(lat) * 4) + unit(dn) * .35); e = unit(-F_ * lim + lat * math.sqrt(1 - lim * lim))
                        x[j] = x[j - 1] + e * ln[j - 1]
                    if kind != 'Hair' or nme == 'HairB': y = x[1:].copy(); outside(y, off[1:]); x[1:] = y
                    if kind == 'Slee' and 0: pass
                    x[:, 2] = np.maximum(x[:, 2], .016)
                st[nme] = x
            if k >= rec and (k - rec + 1) % S == 0: record()
        s.last = (sk, st); return p, {k: np.array(v) for k, v in out.items()}
    def fit(s, c, p, o):
        G = s.G; ix, BR, Bp = s.ix, G['BR'], G['Bp']; mr = G['minrot']; n = c.n; dead = getattr(c, 'death', False)
        def sm(x, sg=.8): return gaussian_filter1d(x[:-1], sg, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if c.loop else gaussian_filter1d(x, sg, axis=0, mode='nearest')
        def chain(pre, k, X, par):
            low = (.05 if pre.startswith('Sleeve') else .045) if dead else .020; Xs = sm(X); prev = ix[par]; at = p[:, prev]      # every bone aims at its target from where its joint really is
            for i in range(k):
                j = ix[f'{pre}{i + 1}']; at = at + np.einsum('nab,b->na', c.R[:, prev], G['loc'][j]); base = c.R[:, prev] @ (BR[prev].T @ BR[j]); d = Xs[:, i + 1] - at; e_ = Bp[ix[f'{pre}{i + 2}']] if i < k - 1 else G['g']['tip'][j]; ln = float(np.linalg.norm(e_ - Bp[j])); d[:, 2] = np.maximum(d[:, 2], np.maximum(low - at[:, 2], -ln)); h_ = np.linalg.norm(d[:, :2], axis=1); need = np.sqrt(np.maximum(ln ** 2 - d[:, 2] ** 2, 0)); on = at[:, 2] - ln < low
                if dead or not pre.startswith('Hair'): d[on, :2] *= (np.maximum(need, h_) / np.maximum(h_, 1e-4))[on, None]
                c.R[:, j] = mr(-base[:, :, 0], d) @ base; prev = j
        K = o['sk'][:, [0, 2, 4, 6]].copy(); ctr = K.mean(2, keepdims=True)      # where the sheet bulges between two chains, both give way
        for j in range(20):
            if j not in s.skc: a, b = (j - 1) % 20, (j + 1) % 20; f = abs((s.an[j] - s.an[a] + 180) % 360 - 180); f = f / (f + abs((s.an[b] - s.an[j] + 180) % 360 - 180)); ch_ = K[:, :, a] * (1 - f) + K[:, :, b] * f; ou = unit(K[:, :, j] - ctr[:, :, 0]); dv = np.maximum(((K[:, :, j] - ch_) * ou).sum(-1), 0)[..., None] * ou; K[:, :, a] += dv * .75; K[:, :, b] += dv * .75
        for i in range(10): chain(f'Skirt{i}_', 3, K[:, :, s.skc[i]], 'B_Pelvis')
        for k, n_ in STR.items(): chain(k, n_, o[k], s.par[k])
def clear_mesh(c, G, name, w, passes=5, only=''):
    """Last correction on the real mesh, frame by frame and smooth in time: what still sits inside its neighbour turns out of it at its own joint. Hair tips leave the plate,
    cord ends the robe, bells plate and robe; the robe's lower chains give way to the shoes."""
    import fast
    from scipy.ndimage import maximum_filter1d
    ix, NM, W, V, F, base = G['ix'], G['NM'], G['W'], G['V'], G['g']['f'], G['base_']; fp = base[F[:, 0]]; md = 'wrap' if c.loop else 'nearest'; tip = G['g']['tip']
    def border(f): u = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel()[f]; e = np.sort(np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1); q, k = np.unique(e, axis=0, return_counts=True); return np.isin(u, np.unique(q[k == 1])).any(1)
    PL = F[np.isin(fp, ('Cuirass', 'RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2'))]; SK = F[fp == 'Skirt']; plO = border(PL); skO = border(SK) & (V[SK][:, :, 2].min(1) > .9); BO = np.vstack([PL, SK]); boO = np.r_[plO, skO]; J = []; pT = np.isin(fp[np.isin(fp, ('Cuirass', 'RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2'))], ('RimNeck', 'RimArm')); tube = {id(PL): pT, id(BO): np.r_[pT, np.zeros(len(SK), bool)], id(SK): np.zeros(len(SK), bool)}      # nothing sits deeper in a rim than it is thick
    for k, n_ in STR.items():
        for i in range(n_ if k.startswith(only) else 0):
            j = ix[f'{k}{i + 1}']; own = W[:, [ix[f'{k}{q + 1}'] for q in range(i, n_)]].sum(1); sel = np.flatnonzero((W[:, j] > .45) & (~np.isin(base, ('Hair',)) | (own > .90)) & (~np.isin(base, ('Sleeve',)) | (W[:, j] > .60)) & ~(np.isin(base, ('CordL', 'CordR')) & (V[:, 2] > .93))); J.append((j, k, sel))
    SHO = np.flatnonzero(base == 'Shoe'); part = G['part']; tot = {}; used = np.zeros((len(J), c.n)); CAP = np.array([(.30 if name == 'Death' else .17) if k == 'HairB' else .04 if k.startswith('Hair') else 9. for _, k, _ in J])      # hair: what the head holds inside the metal is not the lock's to solve (per call, four calls)
    def sm(a): return gaussian_filter1d(maximum_filter1d(a, 5, mode=md), 1.2, mode=md) * w
    def turn(j, o, a):
        b = -c.R[:, j][:, :, 0]; q = G['minrot'](b, b + o * np.minimum(a, .5)[:, None])
        for i in range(len(NM)):
            if G['under'](i, j): c.R[:, i] = q @ c.R[:, i]
    ax = lambda p, X: np.concatenate([(X - p[:, ix['B_Spine']])[:, None], ], 1)[:, 0]
    for it in range(passes):
        p = c.pos(); X = G['skin'](c.R, p); need = np.zeros((len(J), c.n)); sh = np.zeros((10, c.n)); RS = c.R[:, ix['B_Spine']] @ G['BR'][ix['B_Spine']].T; RP = c.R[:, ix['B_Pelvis']] @ G['BR'][ix['B_Pelvis']].T; out = [None] * len(J)
        for m, (j, k, sel) in enumerate(J):
            if not len(sel): out[m] = RS @ np.array([0, 1., 0]); continue
            hair = k.startswith('Hair'); f_, o_ = (PL, plO) if hair else (BO, boO) if k[0] == 'S' else (SK, skO); mg = .004
            for f in range(c.n):
                Y = X[f, sel]; d, h = fast.nearest(Y, X[f], f_, .07); e = np.where((h >= 0) & ~o_[np.maximum(h, 0)] & ~(tube[id(f_)][np.maximum(h, 0)] & (d < -.014)), -d, -1)
                if hair: q = (Y - p[f, ix['B_Spine']]) @ RS[f] + G['Bp'][ix['B_Spine']]; e[(np.hypot(q[:, 0], q[:, 1] + .025) < .085) & (q[:, 2] > 1.36)] = -1      # inside the collar
                if e.max() > .0005: l = np.maximum(np.linalg.norm(Y - p[f, j], axis=1), .11); need[m, f] = ((e + mg) / l * (e > 0)).max()
            if k == 'HairB': out[m] = RS @ np.array([0, 1., 0])
            elif k.startswith('Cord'): out[m] = RP @ np.array([0, -1., 0])
            else: q = np.einsum('nba,nb->na', RS, X[:, sel].mean(1) - p[:, ix['B_Spine']]) - [0, C0[1], 0]; q[:, 2] = 0; out[m] = np.einsum('nab,nb->na', RS, unit(q))
            if k.startswith('Hair') and k != 'HairB': out[m] = unit(out[m] + RS @ np.array([0, -.8, 0]))
        for f in range(c.n):                               # shoes against the robe
            Y = X[f, SHO]; k = len(Y); Q = Y * 0
            for s in 'LR': m = np.char.endswith(part[SHO].astype(str), s); a, z = p[f, ix[f'B_{s}_Calf']], p[f, ix[f'B_{s}_Foot']]; t = np.clip((Y[m] - a) @ (z - a) / ((z - a) @ (z - a)), 0, 1); Q[m] = a + t[:, None] * (z - a)
            fl = fast.pierce(np.vstack([Y, Q]), np.c_[np.arange(k), np.arange(k) + k], X[f], SK)
            if fl.any() and not only:
                d = np.abs(fast.nearest(Y[fl], X[f], SK, .25)[0]); q = (Y[fl] - p[f, ix['B_Pelvis']]) @ RP[f] + G['Bp'][0]; a = np.degrees(np.arctan2(q[:, 0] - C0[0], -(q[:, 1] - C0[1])))
                for i in range(10): sh[i, f] = (np.exp(-(((a - ANG[i] + 180) % 360 - 180) / 34) ** 2) * (d + .006)).max()
        tot[it] = (round(float(need.max()), 3), round(float(sh.max() * 1000)))
        if need.max() < 1e-3 and sh.max() < 1e-3: break
        for m, (j, k, sel) in enumerate(J):
            if need[m].max() > 1e-3: a = np.minimum(sm(need[m]) * .8, CAP[m] - used[m]); used[m] += a; turn(j, out[m], a)
        for i in range(10):
            if sh[i].max() > 1e-3: o = RP @ np.array([math.sin(math.radians(ANG[i])), -math.cos(math.radians(ANG[i])), 0]); a = sm(sh[i]); turn(ix[f'Skirt{i}_2'], o, a / .55 * .5); turn(ix[f'Skirt{i}_3'], o, a / .25 * .4)
    print('   clear', name, 'worst angle rad, shoe mm per pass', list(tot.values()))
def lie(c, G, clear=.004, what=('Skirt', 'Sleeve', 'Cord', 'Hair'), say=True):
    """Death: whatever part of a hanging chain's own cloth still sinks into the floor lifts its bone, from the root of the chain to the tip."""
    from scipy.ndimage import maximum_filter1d
    ix, NM, W = G['ix'], G['NM'], G['W']; hang = [n for n in NM if n.startswith(what)]; sel = {n: np.flatnonzero(W[:, ix[n]] > .30) for n in hang}
    for it in range(12):
        X = G['skin'](c.R, c.pos()); worst = 0.
        for n in hang:
            if not len(sel[n]): continue
            d = np.maximum(clear - X[:, sel[n], 2].min(1), 0); worst = max(worst, d.max()); d = gaussian_filter1d(maximum_filter1d(d, 3, mode='wrap' if c.loop else 'nearest'), 1.0, mode='wrap' if c.loop else 'nearest') * .55
            if d.max() < 1e-4: continue
            j = ix[n]; b = -c.R[:, j][:, :, 0]; ln = max(float(np.linalg.norm(G['g']['tip'][j] - G['Bp'][j])), .10); t = b * ln; t[:, 2] = np.minimum(t[:, 2] + d, np.maximum(.97 * ln, t[:, 2])); h = np.linalg.norm(t[:, :2], axis=1); t[:, :2] *= (np.sqrt(np.maximum(ln ** 2 - t[:, 2] ** 2, 0)) / np.maximum(h, 1e-4))[:, None]; c.R[:, j] = G['minrot'](b, t) @ c.R[:, j]
    if say: print('floor lift: deepest before the last pass mm', round(worst * 1000))
def rest_sleeves(c, G):
    """Death: as he comes to the ground the bells fall back beside the forearms, flat, as they hang on them; their ends sink to the floor."""
    ix, BR = G['ix'], G['BR']; w = ss(.68, 1.12, c.t)
    for s in 'LR':
        F_ = c.R[:, ix[f'B_{s}_Forearm']] @ BR[ix[f'B_{s}_Forearm']].T
        for k in 'ab':
            p = c.pos(); j1, j2 = ix[f'Sleeve{s}{k}1'], ix[f'Sleeve{s}{k}2']; ln = np.linalg.norm(G['g']['tip'][j2] - G['Bp'][j1])
            for j in (j1, j2):
                B = np.einsum('nab,bc->nac', F_, BR[j]); d = -B[:, :, 0].copy(); z = np.clip((.030 - p[:, j1, 2]) / ln, -.6, 0); d[:, 2] = d[:, 2] * (1 - w) + z * w; B = G['minrot'](-B[:, :, 0], unit(d)) @ B; a, b = Ro.from_matrix(c.R[:, j]), Ro.from_matrix(B); c.R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
def rest_cords(c, G):
    """Death: the cords' ends sink until they lie on the robe or the ground; solved on the last frame, bone by bone from the knot, and reached between .95 and 1.45 s."""
    import fast
    ix, W, V, base, F = G['ix'], G['W'], G['V'], G['base_'], G['g']['f']; SK = F[base[F[:, 0]] == 'Skirt']; w = ss(.95, 1.45, c.t); E = c.R[-1:].copy(); pos = c.pos()[-1:]
    class One: pass
    o = One(); o.n = 1
    for s, n_ in (('L', 3), ('R', 3)):
        js = [ix[f'Cord{s}{i + 1}'] for i in range(n_)]
        for _ in range(3):
            for i, j in enumerate(js):
                own = np.flatnonzero((W[:, js[i:]].sum(1) > .9) & (np.isin(base, (f'Cord{s}', f'Skull{s}')))); mine = own[W[own][:, js[i]] > .3]
                for _ in range(60):
                    b = -E[0, j][:, 0]; h = np.r_[b[:2], 0]; h = h / max(np.linalg.norm(h), 1e-6); ax = np.cross(b, [0, 0, -1.]); ax /= max(np.linalg.norm(ax), 1e-6); q = Ro.from_rotvec(ax * .03).as_matrix(); T = E.copy()
                    for k in js[i:]: T[0, k] = q @ E[0, k]
                    X = G['skin'](np.repeat(T, c.n, 0) if False else T, chainpos(T, pos, js, G))[0]; t = mine if i < n_ - 1 else own; d, hit = fast.nearest(X[t], X, SK, .06)
                    if X[t][:, 2].min() < .004 or (np.where(hit >= 0, d, 1) < .002).any() or b[2] < -.97: break
                    E = T
    for s, n_ in (('L', 3), ('R', 3)):
        for i in range(n_): j = ix[f'Cord{s}{i + 1}']; a = Ro.from_matrix(c.R[:, j]); b = Ro.from_matrix(np.repeat(E[:, j], c.n, 0)); c.R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
def chainpos(R, pos, js, G):
    p = pos.copy()
    for a, b in zip(js[:-1], js[1:]): p[0, b] = p[0, a] + R[0, a] @ G['loc'][b]
    return p
def settle(c, NM, pre, a, b):
    """Fallen cloth comes to rest: from frame a on its movement runs out and ends in the shape of frame b."""
    f = np.arange(c.n); u = np.clip((f - a) / (c.n - 1 - a), 0, 1); tau = np.where(f < a, f, a + (b - a) * (1 - (1 - u) ** 2)); i = np.minimum(tau.astype(int), c.n - 2)
    for j in [j for j, n in enumerate(NM) if n.startswith(pre)]: A, B = Ro.from_matrix(c.R[i, j]), Ro.from_matrix(c.R[i + 1, j]); c.R[:, j] = (A * Ro.from_rotvec((A.inv() * B).as_rotvec() * (tau - i)[:, None])).as_matrix()
def finish(CL, S0, G, only=()):
    s = Sim(G); NM = G['NM']; ix = G['ix']; hang = [i for i, n in enumerate(NM) if n.startswith(('Skirt', 'Sleeve', 'Cord', 'Hair'))]; out = {}; c = CL['Standing']; p, o = s.run(c); s.fit(c, p, o); stand = (o['sk'][0], {k: o[k][0] for k in STR}); c.R[-1] = c.R[0]; clear_mesh(c, G, 'Standing', np.ones(c.n)); R0 = c.R[0, hang].copy(); c.R[-1] = c.R[0]
    if only and (P / 'work/clips.npz').exists(): out = dict(np.load(P / 'work/clips.npz'))
    def one(name):
        c = CL[name]
        if name != 'Standing':
            s.state = stand; p, o = s.run(c); s.fit(c, p, o)
            if c.loop: c.R[-1] = c.R[0]
            else:
                w = 1 - ss(0, .10, c.t)
                if name != 'Death': w = np.maximum(w, ss(c.t[-1] - .30, c.t[-1], c.t))
                for k, j in enumerate(hang): a = Ro.from_matrix(c.R[:, j]); b = Ro.from_matrix(np.repeat(R0[k][None], c.n, 0)); c.R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
        if name != 'Standing':
            w = np.ones(c.n) if c.loop else ss(0, .10, c.t) * (1 if name == 'Death' else ss(c.t[-1], c.t[-1] - .10, c.t))
            for k_ in (4, 3, 3): clear_mesh(c, G, name, w, k_); lie(c, G, *((.004,) if name == 'Death' else (.006, ('Skirt',), False)))
            if name != 'Death': clear_mesh(c, G, name, w, 4 if c.loop else 3)
            else: rest_sleeves(c, G); lie(c, G, .004, ('Sleeve', 'Hair')); rest_cords(c, G); lie(c, G, .004, ('Cord',)); clear_mesh(c, G, name, w, 14, 'Cord'); lie(c, G, .004, ('Cord',))
            if c.loop: c.R[-1] = c.R[0]
        ONE_OUT[name] = (c.R, c.pos(), c.t[-1]); print(name.ljust(9), 'n', c.n, 's', round(float(c.t[-1]), 3), c.info, flush=True); return name, ONE_OUT[name]
    global _ONE; _ONE = one; todo = sorted((n for n in CL if not only or n in only), key=lambda n: -CL[n].n)
    with multiprocessing.get_context('fork').Pool(5) as pool:
        for name, (R_, p_, t_) in pool.imap_unordered(_call, todo): out[name + '|R'], out[name + '|p'], out[name + '|s'] = R_, p_, t_
    if 'Death|R' in out: out['Dead|R'], out['Dead|p'], out['Dead|s'] = np.repeat(out['Death|R'][-1:], 31, 0), np.repeat(out['Death|p'][-1:], 31, 0), 1.0
    np.savez_compressed(P / 'work/clips.npz', **out); print('CLIPS written')
