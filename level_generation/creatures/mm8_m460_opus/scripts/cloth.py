"""Hanging cloth, offline: the skirt as a closed ring of nodes, the front cloth as a narrow sheet over it, both front locks as strings; the chains' bones are turned to follow them.
Colliders: legs under the robe, the staff, chest and top (rigid, from their own mesh), the moving skirt, the floor."""
import math, multiprocessing, os
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates, maximum_filter, maximum_filter1d
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; C0 = np.array([0, -.012]); ANG = np.array([-162, -125, -85, -45, -13, 13, 45, 85, 125, 162.]); STR = {'LockL': 2, 'LockR': 2}; HANG = ('Skirt', 'Front', 'Lock')
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
ONE_OUT = {}
# calm cloth: smoothing of the cloth in its body's space and its delay (frames), reach and smoothing of the corrections, smoothing of the bones, start and end blend (s). Loops follow the legs more closely; the front cloth's bones always get FRONT
LOOP, ONCE = dict(sg=1.2, cm=5, cg=1.5, sr=1.5), dict(sg=1.4, cm=5, cg=1.6, sr=1.4); LATE, FRONT, T0, T1 = 2, 2.0, .36, .30; calm_ = lambda c: LOOP if c.loop else ONCE
def _call(n): return _ONE(n)
def pairs(X, a, b, L0, lo, hi, wa=.5): d = X[b] - X[a]; l = np.linalg.norm(d, axis=-1); t = np.clip(l, lo * L0, hi * L0); d *= ((l - t) / np.maximum(l, 1e-9))[..., None]; X[a] += d * wa; X[b] -= d * (1 - wa)
def across(X, i, k, L0, lo, hi): xt = X.transpose(1, 0, 2).copy(); pairs(xt, i, k, L0, lo, hi); return xt.transpose(1, 0, 2)
def support(q, C):
    """Height of what lies under the points q (n,2): the tops of the capsules C, else the ground."""
    h = np.zeros(len(q))
    for A, B, r in C: ab = (B - A)[:2]; u = np.clip(((q - A[:2]) @ ab) / max(ab @ ab, 1e-6), 0, 1); d = np.linalg.norm(q - A[:2] - ab * u[:, None], axis=1); h = np.maximum(h, np.where(d < r, A[2] + (B[2] - A[2]) * u + np.sqrt(np.maximum(r * r - d * d, 0)), 0))
    return h
class Sim:
    def __init__(s, G):
        s.G = G; ix, Bp = G['ix'], G['Bp']; tip = G['g']['tip']; s.ix = ix; ch = lambda pre, n: np.array([Bp[ix[f'{pre}{q}']] for q in range(1, n + 1)] + [tip[ix[f'{pre}{n}']]])
        A = [ch(f'Skirt{i}_', 3) for i in range(10)]; an = np.array([0, 13, 28, 45, 65, 85, 105, 125, 143, 162, 180, -162, -143, -125, -105, -85, -65, -45, -28, -13.]); s.an = an; pol = np.array([[np.hypot(*(q[:2] - C0)) for q in a] for a in A]); zz = A[0][:, 2]; fr = np.linspace(0, 3, 7); X = np.zeros((7, 20, 3)); e = np.r_[ANG[-1] - 360, ANG, ANG[0] + 360]
        for r, f in enumerate(fr):
            rad = np.array([np.interp(f, range(4), q) for q in pol]); rad = np.interp(an, e, np.r_[rad[-1], rad, rad[0]]); a = np.radians(an); X[r] = np.c_[C0[0] + np.sin(a) * rad, C0[1] - np.cos(a) * rad, np.full(20, np.interp(f, range(4), zz))]
        s.SK = X; s.skc = [int(np.where(an == a)[0][0]) for a in ANG]; s.S = {k: ch(k, n) for k, n in STR.items()}; s.state = None
        B = np.array([ch(f'Front{i}_', 3) for i in range(3)]); s.FR = np.array([[[np.interp(f, range(4), B[i, :, c]) for c in range(3)] for i in range(3)] for f in fr])
        m = np.isin(G['base_'], ('Top', 'Skin')) & (G['armw'] < .3) & (G['V'][:, 2] < 1.49); F = G['g']['f']; F = F[m[F].all(1)]; q = G['V'][F]; pts = np.concatenate([q[:, 0] * a + q[:, 1] * b + q[:, 2] * (1 - a - b) for a, b in ((1, 0), (0, 1), (0, 0), (.33, .33), (.6, .2), (.2, .6), (.2, .2), (.5, .5), (.5, 0), (0, .5))]); RG = np.zeros((26, 48)); i = ((pts[:, 2] - 1.0) / .02).round().astype(int); a = np.arctan2(pts[:, 0], -(pts[:, 1] - C0[1])); k = (a / (2 * np.pi) * 48).round().astype(int) % 48; ok = (i >= 0) & (i < 26); np.maximum.at(RG, (i[ok], k[ok]), np.hypot(pts[ok, 0], pts[ok, 1] - C0[1])); s.RG = np.maximum(RG, maximum_filter(RG, (3, 3), mode=('nearest', 'wrap')) * (RG == 0))      # the chest as radius by height and direction
    def chest_r(s, q): return map_coordinates(np.pad(s.RG, ((0, 0), (0, 1)), mode='wrap'), [np.clip((q[..., 2] - 1.0) / .02, 0, 25), (np.arctan2(q[..., 0], -(q[..., 1] - C0[1])) / (2 * np.pi) * 48) % 48], order=1) * ((q[..., 2] > 1.05) & (q[..., 2] < 1.49))
    def run(s, c, warm=2.0):
        G = s.G; ix, Bp, BR = s.ix, G['Bp'], G['BR']; p = c.pos(); n = c.n; S = 6; dt = 1 / 30 / S; g = np.array([0, 0, -14.]) * dt * dt; loop = c.loop; dead = getattr(c, 'death', False); order = list(range(n - 1)) * (2 if n > 60 else 4) + [n - 1] if loop else list(range(n)); steps = []
        if loop or s.state is None: steps += [(order[0], order[0], 0)] * int((warm if s.state is None else .3) * 30 * S)
        for a, b in zip(order[:-1], order[1:]): b_ = n - 1 if loop and b == 0 else b; steps += [(a, b_, (k + 1) / S) for k in range(S)]
        need = sorted({'B_Pelvis', 'B_Spine2', 'B_Neck', 'B_Head', 'Staff', *(f'B_{o}_{x}' for o in 'LR' for x in ('UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0'))}); RT = {k: np.einsum('nab,cb->nac', c.R[:, ix[k]], BR[ix[k]]) for k in need}
        def frame(f0, f1, u):
            Q, R = {}, {}
            for k in need:
                j = ix[k]; Q[k] = p[f0, j] * (1 - u) + p[f1, j] * u; A, B = RT[k][f0], RT[k][f1]
                if u and f0 != f1: M = A * (1 - u) + B * u; U_, _, V_ = np.linalg.svd(M); M = U_ @ V_
                else: M = A
                R[k] = M
            return Q, R
        Q, R = frame(order[0], order[0], 0); at = lambda X, k: (X - Bp[ix[k]]) @ R[k].T + Q[k]
        if s.state is None: sk = at(s.SK, 'B_Pelvis'); fr = at(s.FR, 'B_Pelvis'); st = {k: at(v, 'B_Spine2') for k, v in s.S.items()}
        else: sk, fr, st = s.state[0].copy(), s.state[1].copy(), {k: v.copy() for k, v in s.state[2].items()}
        vs, vf, vt = sk.copy(), fr.copy(), {k: v.copy() for k, v in st.items()}; Lv, Lh = np.linalg.norm(np.diff(s.SK, axis=0), axis=2), np.linalg.norm(np.roll(s.SK, -1, 1) - s.SK, axis=2); Fv, Fh = np.linalg.norm(np.diff(s.FR, axis=0), axis=2), np.linalg.norm(np.diff(s.FR, axis=1), axis=2); out = {'sk': [], 'fr': [], **{k: [] for k in STR}}
        kp = np.array([1, .32, .065, .038, .025, .019, .015] if not dead else [1, .30, .020, .006, .002, .001, .0005])[:, None, None]; kf = np.array([1, .20, .020, .010, .006, .004, .003] if not dead else [1, .20, .010, .003, .001, .0005, .0003])[:, None, None]; rec = len(steps) - (n - 1) * S; wind = np.array([0, getattr(c, 'wind', 0.) * dt, 0]); dk = getattr(c, 'drag', .955) if dead or s.state is None or loop else .972; OUT = np.c_[np.sin(np.radians(s.an)), -np.cos(np.radians(s.an)), np.zeros(20)]; HI = np.array([1.05, 1.05, 1.06, 1.08, 1.10, 1.12, 1.14]); ZF = np.full(20, -.020 if dead else .010)
        def tent(X, C, o):
            """Skirt nodes stay outside the legs along their own outward direction, however far a leg swings."""
            for A, B, r in C: ab = B - A; w0 = X - A; b_ = o @ ab; d_ = (w0 * o[None]).sum(-1); e_ = w0 @ ab; cc = ab @ ab; t = np.clip((e_ - b_[None] * d_) / np.maximum(cc - b_ ** 2, 1e-6)[None], 0, 1); rel = X - A - ab * t[..., None]; al = (rel * o[None]).sum(-1); lat = np.linalg.norm(rel - al[..., None] * o[None], axis=-1); nd = np.where(lat < r, np.sqrt(np.maximum(r * r - lat * lat, 0)) - al, 0); nd = np.minimum(np.maximum(nd, 0), .5)[..., None] * o[None]; X += nd; vs[1:] += .75 * (nd if X.shape[1] == 20 else 0)      # a pushed panel does not fly on
        def caps(X, C):
            for A, B, r in C:
                ab = B - A; t = np.clip(((X - A) @ ab) / (ab @ ab), 0, 1); e = X - A - ab * t[..., None]; l = np.linalg.norm(e, axis=-1); m = l < r
                if m.any(): X[m] += (e[m] / np.maximum(l[m], 1e-6)[:, None]) * (r - l[m])[:, None]
        def record(): out['sk'].append(sk.copy()); out['fr'].append(fr.copy()); [out[k].append(v.copy()) for k, v in st.items()]
        def over(x, off, sk):
            """Points of the front cloth stay `off` outside the skirt sheet and cling to it (pelvis frame); off None: how far they are outside."""
            op, Rp = (Bp[0], np.eye(3)) if off is None else (Q['B_Pelvis'], R['B_Pelvis']); q = (x - op) @ Rp + Bp[0]; ls = (sk - op) @ Rp + Bp[0]; a = np.arctan2(q[:, 0], -(q[:, 1] - C0[1])); sa = np.arctan2(ls[..., 0], -(ls[..., 1] - C0[1])).ravel(); r = np.hypot(q[:, 0], q[:, 1] - C0[1])
            d2 = ((a[:, None] - sa[None] + np.pi) % (2 * np.pi) - np.pi) ** 2 * .06 + (q[:, 2][:, None] - ls[..., 2].ravel()[None]) ** 2; nn = np.argsort(d2, 1)[:, :4]; w = 1 / (np.take_along_axis(d2, nn, 1) + 1e-4); w /= w.sum(1)[:, None]; rs = (np.hypot(ls[..., 0], ls[..., 1] - C0[1]).ravel()[nn] * w).sum(1); 
            if off is None: return r - rs
            e = np.clip(rs + off - r, 0 if dead else -.012, .05); u = np.c_[q[:, 0], q[:, 1] - C0[1]] / np.maximum(r, 1e-6)[:, None]; return x + np.c_[u * e[:, None], 0 * e] @ Rp.T
        OFF = np.maximum(over(s.FR[1:].reshape(-1, 3), None, s.SK), .016) + .004
        for k, (f0, f1, u) in enumerate(steps):
            if k == rec: record()
            Q, R = frame(f0, f1, u); T = at(s.SK, 'B_Pelvis'); big = .87; Y_ = R['Staff'] @ BR[ix['Staff']][:, 1]
            legs = [(Q[f'B_{o}_Thigh'] * .55 + Q[f'B_{o}_Calf'] * .45, Q[f'B_{o}_Calf'], .062) for o in 'LR'] + [(Q[f'B_{o}_Calf'], Q[f'B_{o}_Foot'], .064) for o in 'LR'] + [(Q[f'B_{o}_Foot'] * 1.25 - Q[f'B_{o}_Toe0'] * .25, Q[f'B_{o}_Toe0'] * (1.25 if dead else .62) + Q[f'B_{o}_Foot'] * (-.25 if dead else .38), .070 * big) for o in 'LR']; staff = [(Q['Staff'] - Y_ * 1.28, Q['Staff'] + Y_ * .47, .043)]
            x = sk + (sk - vs) * dk + (1 - dk) * wind * .6 + g; vs = sk; x += (T - x) * kp; sk = x; TF = at(s.FR, 'B_Pelvis'); y = fr + (fr - vf) * dk + (1 - dk) * wind * .4 + g; vf = fr; y += (TF - y) * kf; fr = y
            for it in range(5):
                if dead:
                    tent(sk[1:], legs, OUT @ R['B_Pelvis'].T)
                else: tent(sk[1:], legs, OUT @ R['B_Pelvis'].T)
                if it % 2 == 0 and not dead: caps(sk[1:], staff)
                for a in (0, 1): i = np.arange(a, 6, 2); pairs(sk, i, i + 1, Lv[i], .97, 1.0, .35 if it < 4 else .0)
                for a in (0, 1): i = np.arange(a, 20, 2); sk = across(sk, i, (i + 1) % 20, Lh.T[i], .62, HI)
                sk[..., 2] = np.maximum(sk[..., 2], ZF); sk[0] = T[0]
                fr[1:] = over(fr[1:].reshape(-1, 3), OFF, sk).reshape(-1, 3, 3)
                for a in (0, 1): i = np.arange(a, 6, 2); pairs(fr, i, i + 1, Fv[i], .97, 1.0, .35 if it < 4 else .0)
                for a in (0, 1): i = np.arange(a, 2, 2); fr = across(fr, i, i + 1, Fh.T[i], .90, 1.06)
                fr[..., 2] = np.maximum(fr[..., 2], .000 if dead else .016); fr[0] = TF[0]
            for nme, n_ in STR.items():
                T_ = at(s.S[nme], 'B_Spine2'); X = st[nme]; dm = .90; x = X + (X - vt[nme]) * dm + (1 - dm) * wind * .5 + g; vt[nme] = X; x += (T_ - x) * (.010 if dead else .11); ln = np.linalg.norm(np.diff(s.S[nme], axis=0), axis=1); k_ = 1 if nme[-1] == 'L' else -1
                for it in range(4):
                    x[0] = T_[0]
                    for j in range(1, n_ + 1): e = unit(x[j] - x[j - 1]); x[j] = x[j - 1] + e * ln[j - 1]
                    q = (x - Q['B_Spine2']) @ R['B_Spine2'] + Bp[ix['B_Spine2']]; r = np.hypot(q[:, 0], q[:, 1] - C0[1]); rp = s.chest_r(q); e = np.where(rp > 0, np.clip(rp + .013 - r, 0, .05), 0); e[0] = 0; q[:, 0] += q[:, 0] / np.maximum(r, 1e-6) * e; q[:, 1] += (q[:, 1] - C0[1]) / np.maximum(r, 1e-6) * e; lim = s.S[nme][:, 0] * k_; q[:, 1] = np.minimum(q[:, 1], s.S[nme][:, 1] + .012); q[:, 0] = k_ * np.clip(q[:, 0] * k_, lim - .030, lim + .010); x = (q - Bp[ix['B_Spine2']]) @ R['B_Spine2'].T + Q['B_Spine2']; x[:, 2] = np.maximum(x[:, 2], .014)
                st[nme] = x
            if k >= rec and (k - rec + 1) % S == 0: record()
        s.last = (sk, fr, st); return p, {k: np.array(v) for k, v in out.items()}
    def fit(s, c, p, o):
        G = s.G; ix, BR, Bp = s.ix, G['BR'], G['Bp']; mr = G['minrot']; n = c.n; dead = getattr(c, 'death', False)
        old = dead or s.state is None; sg = .8 if old else calm_(c)['sg']
        def sm(x): return gaussian_filter1d(x[:-1], sg, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if c.loop else gaussian_filter1d(x, sg, axis=0, mode='nearest')
        def late(x):                                       # the smoothing looks ahead as far as back: this gives the cloth its delay again
            k = np.arange(n) - LATE; return x[k % (n - 1) if c.loop else np.maximum(k, 0)]
        def calm(X, par):                                  # smooth against the body the cloth hangs on: legs knock it about, the walk itself must not blur
            if old: return sm(X)
            j = ix[par]; M = c.R[:, j] @ BR[j].T; return late(sm((X - p[:, j][:, None]) @ M)) @ M.transpose(0, 2, 1) + p[:, j][:, None]
        def chain(pre, k, X, par, low):
            Xs = calm(X, par); prev = ix[par]; at = p[:, prev]      # every bone aims at its target from where its joint really is
            for i in range(k):
                j = ix[f'{pre}{i + 1}']; at = at + np.einsum('nab,b->na', c.R[:, prev], G['loc'][j]); base = c.R[:, prev] @ (BR[prev].T @ BR[j]); d = Xs[:, i + 1] - at; e_ = Bp[ix[f'{pre}{i + 2}']] if i < k - 1 else G['g']['tip'][j]; ln = float(np.linalg.norm(e_ - Bp[j])); d[:, 2] = np.maximum(d[:, 2], np.maximum(low - at[:, 2], -ln)); h_ = np.linalg.norm(d[:, :2], axis=1); need = np.sqrt(np.maximum(ln ** 2 - d[:, 2] ** 2, 0)); on = at[:, 2] - ln < low
                if old: d[on, :2] *= (np.maximum(need, h_) / np.maximum(h_, 1e-4))[on, None]
                else:
                    a_ = c.R[:, ix[par]] @ BR[ix[par]].T @ (Bp[j] - Bp[ix[par]] - [0, C0[1] - Bp[ix[par]][1], 0]); a_ = unit(a_ * [1, 1, 0])[:, :2]; h = at[:, 2] - low; n_ = np.sqrt(np.maximum(ln ** 2 - np.minimum(h, ln) ** 2, 0)); dt_ = (d[:, :2] * a_).sum(1); tg = np.linalg.norm(d[:, :2] - a_ * dt_[:, None], axis=1); nn = np.sqrt(np.maximum(n_ ** 2 - tg ** 2, 0)); d[:, :2] += a_ * (ss(.035, 0, h - ln) * (1 - ss(.6, 1.2, -dt_ / np.maximum(n_, .02))) * np.maximum(nn - dt_, 0))[:, None]      # near the floor the hem slides outwards, away from the body: pushed along its own short level part it flipped from side to side
                c.R[:, j] = mr(-base[:, :, 0], d) @ base; prev = j
        K = o['sk'][:, [0, 2, 4, 6]].copy(); ctr = K.mean(2, keepdims=True)      # where the sheet bulges between two chains, both give way
        for j in range(20):
            if j not in s.skc: a, b = (j - 1) % 20, (j + 1) % 20; f = abs((s.an[j] - s.an[a] + 180) % 360 - 180); f = f / (f + abs((s.an[b] - s.an[j] + 180) % 360 - 180)); ch_ = K[:, :, a] * (1 - f) + K[:, :, b] * f; ou = unit(K[:, :, j] - ctr[:, :, 0]); dv = np.maximum(((K[:, :, j] - ch_) * ou).sum(-1), 0)[..., None] * ou; K[:, :, a] += dv * .75; K[:, :, b] += dv * .75
        for i in range(10): chain(f'Skirt{i}_', 3, K[:, :, s.skc[i]], 'B_Pelvis', -.022 if dead else .010)
        for i in range(3): chain(f'Front{i}_', 3, o['fr'][:, [0, 2, 4, 6], i], 'B_Pelvis', .000 if dead else .014)
        for k, n_ in STR.items(): chain(k, n_, o[k], 'B_Spine2', .012)
def clear_mesh(c, G, name, w, passes=5):
    """Last correction on the real mesh, frame by frame and smooth in time: what still sits inside its neighbour turns out of it at its own joint. The front cloth leaves the skirt,
    the locks chest and top; the skirt's lower chains give way to the feet."""
    import fast
    from scipy.ndimage import maximum_filter1d
    ix, NM, W, V, F, base = G['ix'], G['NM'], G['W'], G['V'], G['g']['f'], G['base_']; fp = base[F[:, 0]]; md = 'wrap' if c.loop else 'nearest'; part = G['part']
    def bottom(f, q): e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel(); a = np.sort(u[np.concatenate([SK[:, [0, 1]], SK[:, [1, 2]], SK[:, [2, 0]]])], 1); k, n = np.unique(a, axis=0, return_counts=True); return np.isin(u[q], np.unique(k[n == 1]))
    def border(f): u = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel()[f]; e = np.sort(np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1); q, k = np.unique(e, axis=0, return_counts=True); return np.isin(u, np.unique(q[k == 1])).any(1)
    SK = F[fp == 'Skirt']; skO = border(SK) & (V[SK][:, :, 2].min(1) > .9); CH = F[np.isin(fp, ('Skin', 'Top')) & (V[F][:, :, 2].max(1) < 1.52) & (V[F][:, :, 1].max(1) < .02) & (G['armw'][F].max(1) < .15)]; chO = np.zeros(len(CH), bool); hemO = border(SK); J = []; FRONT = np.isin(base, ('Band', 'LongCream', 'ShortCream', 'ShortRed', 'Tab')); LK = base == 'Hair'
    for pre, n_, grp in [(f'Front{i}_', 3, FRONT) for i in range(3)] + [(k, n, LK) for k, n in STR.items()]:
        for i in range(n_): j = ix[f'{pre}{i + 1}']; J.append((j, pre, np.flatnonzero(grp & (W[:, j] > .30))))
    calm = name not in ('Death', 'Standing'); SHO = np.flatnonzero((base == 'Foot') & (((V[:, 1] > -.085) & (V[:, 2] > .055)) | (name == 'Death') | calm)); HEM = np.unique(SK[hemO]); HEM = HEM[bottom(SK[hemO], HEM) & (V[HEM, 2] < .2)] if calm else HEM[:0]; tot = {}; given = np.zeros((10, c.n)); used = np.zeros((len(J), c.n))      # the toes look out under the hem
    cm, cg = (5, 1.2) if name in ('Death', 'Standing') else (calm_(c)['cm'], calm_(c)['cg'])
    def sm(a): a = a[:-1] if c.loop else a; a = gaussian_filter1d(maximum_filter1d(a, cm, mode=md), cg, mode=md); return (np.r_[a, a[:1]] if c.loop else a) * w      # a loop's last frame is its first
    def turn(j, o, a):
        b = -c.R[:, j][:, :, 0]; q = G['minrot'](b, b + o * np.clip(a, -.5, .5)[:, None])
        for i in range(len(NM)):
            if G['Clip'].under(i, j): c.R[:, i] = q @ c.R[:, i]
    for it in range(passes):
        p = c.pos(); X = G['skin'](c.R, p); need = np.zeros((len(J), c.n)); sh = np.zeros((10, c.n)); RS = c.R[:, ix['B_Spine2']] @ G['BR'][ix['B_Spine2']].T; RP = c.R[:, ix['B_Pelvis']] @ G['BR'][ix['B_Pelvis']].T; out = [None] * len(J)
        for m, (j, k, sel) in enumerate(J):
            front = k[0] == 'F'; f_, o_ = (SK, skO) if front else (CH, chO); mg = .004 if front else .003; out[m] = (RP if front else RS) @ np.array([0, -1., 0])
            for f in range(c.n):
                Y = X[f, sel]; d, h = fast.nearest(Y, X[f], f_, .06); e = np.where((h >= 0) & ~o_[np.maximum(h, 0)] & (front | (d > -.022)), mg - d, -1)
                if front: e = np.where(V[sel, 2] > 1.02, -1, e)
                if e.max() > .0005: need[m, f] = (e / np.maximum(np.linalg.norm(Y - p[f, j], axis=1), .09) * (e > 0)).max()
        for f in range(c.n):                               # feet against the skirt
            Y = X[f, SHO]; d, h = fast.nearest(Y, X[f], SK, .25); fl = (h >= 0) & ~hemO[np.maximum(h, 0)] & (d > -.005)
            if len(HEM):                                   # a lifted foot: toes go through the last row of the cloth too; what is above the hem line there counts, what looks out under it does not
                qa = lambda x: (lambda q: np.degrees(np.arctan2(q[:, 0] - C0[0], -(q[:, 1] - C0[1]))))((x - p[f, ix['B_Pelvis']]) @ RP[f] + G['Bp'][0]); ah = qa(X[f, HEM]); fl |= (h >= 0) & (d > -.004) & (Y[:, 2] > np.interp(qa(Y), ah[np.argsort(ah)], X[f, HEM][np.argsort(ah), 2], period=360) + .006)
            if fl.any():
                d = d[fl]; q = (Y[fl] - p[f, ix['B_Pelvis']]) @ RP[f] + G['Bp'][0]; a = np.degrees(np.arctan2(q[:, 0] - C0[0], -(q[:, 1] - C0[1])))
                for i in range(10): sh[i, f] = (np.exp(-(((a - ANG[i] + 180) % 360 - 180) / 58) ** 2) * (d + .007)).max()
        if calm and not c.loop: sh = np.maximum(sh - sh[:, :1], 0)      # what the standing pose shows stays: else the hem moves out at the start and back at the very end
        tot[it] = (round(float(need.max()), 3), round(float(sh.max() * 1000)))
        if need.max() < 1e-3 and sh.max() < 1e-3: break
        for i in range(10):
            if sh[i].max() > 1e-3: o = RP @ np.array([math.sin(math.radians(ANG[i])), -math.cos(math.radians(ANG[i])), 0]); a = np.minimum(sm(sh[i]) * .8 * (1 if name != 'Death' else ss(.36, .26, c.t)), .10 - given[i]); given[i] += a; turn(ix[f'Skirt{i}_2'], o, a / .55); turn(ix[f'Skirt{i}_3'], o, a / .55 * .35)      # at most 10 cm in all: more would only lift the hem
        for m in range(3): need[[m, m + 3, m + 6]] = need[[m, m + 3, m + 6]].max(0)      # the front cloth gives way as one sheet
        for m, (j, k, sel) in enumerate(J):
            if need[m].max() > 1e-3:
                a = np.minimum(sm(need[m]) * .8, .22 + .3 * (k[0] == 'L') - used[m]); used[m] += a; turn(j, out[m], a)
                if m + 1 < len(J) and J[m + 1][1] == k: turn(J[m + 1][0], out[m], -a * .95)      # and hangs on as before below the bend
    print('   clear', name, 'worst angle rad, foot mm per pass', list(tot.values()))
def lie(c, G, clear=.004, what=HANG, say=True, wide=(3, 1.0), w=None):
    """Death: whatever part of a hanging chain's own cloth still sinks into the floor lifts its bone, from the root of the chain to the tip."""
    from scipy.ndimage import maximum_filter1d
    ix, NM, W = G['ix'], G['NM'], G['W']; hang = [n for n in NM if n.startswith(what)]; sel = {n: np.flatnonzero(W[:, ix[n]] > .30) for n in hang}
    for it in range(12):
        X = G['skin'](c.R, c.pos()); worst = 0.
        for n in hang:
            if not len(sel[n]): continue
            d = np.maximum(clear - X[:, sel[n], 2].min(1), 0); worst = max(worst, d.max()); md = 'wrap' if c.loop else 'nearest'; d = d[:-1] if c.loop else d; d = (gaussian_filter1d(maximum_filter1d(d, wide[0], mode=md), wide[1], mode=md) * (1 if w is None or c.loop else w) + d * (0 if w is None or c.loop else 1 - w)) * .55; d = np.r_[d, d[:1]] if c.loop else d
            if d.max() < 1e-4: continue
            j = ix[n]; b = -c.R[:, j][:, :, 0]; ln = max(float(np.linalg.norm(G['g']['tip'][j] - G['Bp'][j])), .10); t = b * ln; t[:, 2] = np.minimum(t[:, 2] + d, np.maximum(.97 * ln, t[:, 2])); h = np.linalg.norm(t[:, :2], axis=1); t[:, :2] *= (np.sqrt(np.maximum(ln ** 2 - t[:, 2] ** 2, 0)) / np.maximum(h, 1e-4))[:, None]; c.R[:, j] = G['minrot'](b, t) @ c.R[:, j]
    if say: print('floor lift: deepest before the last pass mm', round(worst * 1000))
def fall(c, G):
    """Death: as he goes down gravity lays the robe. Every bone of it falls like a stick from where it hangs, in the direction the cloth spreads, until it rests on calves, feet (their real mesh) or the ground;
    the front runs under the shins, the back over them. Bone after bone, so nothing stands up and nothing sinks in."""
    ix, V, base, BR, Bp, mr = G['ix'], G['V'], G['base_'], G['BR'], G['Bp'], G['minrot']; feet = np.flatnonzero(base == 'Foot'); p = c.pos(); X = G['skin'](c.R, p); n = c.n; pz = p[:, ix['B_Pelvis'], 2]; DR = {True: ss(.93, .80, pz), False: ss(.84, .68, pz)}; RP = c.R[:, ix['B_Pelvis']] @ BR[ix['B_Pelvis']].T; flat = lambda x: unit(x * [1, 1, 0]); dn = RP @ np.array([0, 0, -1.]); bk = flat(RP @ np.array([0, 1., 0]) + dn * 1.5); lg = np.mean([p[:, ix[f'B_{o}_Foot']] for o in 'LR'], 0) - p[:, ix['B_Pelvis']]; k_ = ss(.10, .28, np.linalg.norm(lg[:, :2], axis=1))[:, None]; bk = flat(bk * (1 - k_) + flat(lg) * k_)      # along the legs
    TH = np.radians(np.arange(-78, 23, 2.)); U = np.linspace(.15, 1, 9); old = c.R.copy()
    def ground(q, f):
        a, b, t = ({o: p[f, ix[f'B_{o}_{x}']] for o in 'LR'} for x in ('Calf', 'Foot', 'Thigh')); a = {o: np.maximum(a[o], [-9, -9, .045]) for o in 'LR'}; C = [(a[o], b[o], .058) for o in 'LR']
        for o in 'LR':
            r = .078 * float(ss(.75, .45, abs(t[o][2] - a[o][2]) / np.linalg.norm(t[o] - a[o])))
            if r > .02: C.append((t[o], a[o], r))
        s = q.shape[:-1]; q = q.reshape(-1, 3); h = support(q[:, :2], C); Y = X[f, feet]; d2 = ((q[:, None, :2] - Y[None, :, :2]) ** 2).sum(-1); return np.maximum(h, np.where(d2 < .030 ** 2, Y[None, :, 2], 0).max(1)).reshape(s)
    S = [dict(pre=f'Skirt{i}_', a=ANG[i], over=abs(ANG[i]) > 66, clear=(.012, .030, .018) if abs(ANG[i]) > 66 else ((.048, .036, .012) if abs(ANG[i]) < 20 else (.010, .002, .000))) for i in range(10)] + [dict(pre=f'Front{i}_', a=x, over=False, clear=(.004, .002, .002)) for i, x in enumerate((-8, 0, 8))]; RING = [6, 7, 8, 9, 0, 1, 2, 3]
    for s in S: a = s['a']; o_ = RP @ np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); s['H'] = flat(bk + flat(o_) * ({85: .42, 125: .30, 162: .08}[int(abs(a))] if s['over'] else .22) * (s['pre'][0] == 'S')); s['side'] = np.cross([0, 0, 1.], s['H']); s['prev'] = ix['B_Pelvis']; s['at'] = p[:, ix['B_Pelvis']].copy()
    for i in range(3):
        for s in S:
            pre, a, over, clear, H, side, prev = (s[k] for k in ('pre', 'a', 'over', 'clear', 'H', 'side', 'prev')); j = s['j'] = ix[f'{pre}{i + 1}']; at = s['at'] = s['at'] + np.einsum('nab,b->na', c.R[:, prev], G['loc'][j]); e_ = Bp[ix[f'{pre}{i + 2}']] if i < 2 else G['g']['tip'][j]; ln = float(np.linalg.norm(e_ - Bp[j])); th = np.zeros(n)
            for f in range(n):
                D = np.cos(TH)[:, None] * H[f] + np.sin(TH)[:, None] * np.array([0, 0, 1.]); q = at[f] + D[:, None] * ((U if i else .5 + .5 * U) * ln)[None, :, None]; g = np.maximum.reduce([ground(q + side[f] * w, f) for w in ((-.085, -.045, 0, .045, .085) if abs(a) > 150 else (-.030, 0, .030))]) if abs(a) > 100 else np.zeros(q.shape[:2]); free = q[..., 2] - np.where(g > .001, g + clear[i], clear[i] if abs(a) < 66 else {85: .022, 125: .044, 162: .044}[int(abs(a))]); ok = (free >= 0).all(1)
                th[f] = TH[np.flatnonzero(ok)[0]] if ok.any() else TH[free.min(1).argmax()]
            s['th'] = gaussian_filter1d(np.maximum(maximum_filter1d(th, 5 if over else 1, mode='nearest'), gaussian_filter1d(th, 1.5, mode='nearest')), 1.0, mode='nearest')
        lim = math.radians((9, 8, 6)[i])                   # the back is one sheet: a chain hangs at most a little lower than its neighbours, so that the edge comes down in waves and not in steps
        for _ in range(3):
            t = {k: S[k]['th'].copy() for k in RING}
            for l, k, r in zip(RING, RING[1:], RING[2:]):
                if int(abs(S[k]['a'])) in (85, 125): S[k]['th'] = np.maximum(t[k], np.maximum(t[l], t[r]) - 3.2 * lim); continue      # these lie on the ground beside the feet
                S[k]['th'] = np.maximum.reduce([t[k], np.maximum(t[l], t[r]) - lim, .25 * t[l] + .5 * t[k] + .25 * t[r]])
        for s in S: H, prev, j, th = s['H'], s['prev'], s['j'], s['th']; d = np.cos(th)[:, None] * H + np.sin(th)[:, None] * np.array([0, 0, 1.]); b_ = c.R[:, prev] @ (BR[prev].T @ BR[j]); new = mr(-b_[:, :, 0], d) @ b_; A, B = Ro.from_matrix(BR[prev] @ np.swapaxes(old[:, prev], 1, 2) @ old[:, j]), Ro.from_matrix(BR[prev] @ np.swapaxes(c.R[:, prev], 1, 2) @ new); c.R[:, j] = c.R[:, prev] @ BR[prev].T @ (A * Ro.from_rotvec((A.inv() * B).as_rotvec() * DR[s['over']][:, None])).as_matrix(); s['prev'] = j
def settle(c, NM, pre, a, b):
    """Fallen cloth comes to rest: from frame a on its movement runs out and ends in the shape of frame b."""
    f = np.arange(c.n); u = np.clip((f - a) / (c.n - 1 - a), 0, 1); tau = np.where(f < a, f, a + (b - a) * (1 - (1 - u) ** 2)); i = np.minimum(tau.astype(int), c.n - 2)
    for j in [j for j, n in enumerate(NM) if n.startswith(pre)]: A, B = Ro.from_matrix(c.R[i, j]), Ro.from_matrix(c.R[i + 1, j]); c.R[:, j] = (A * Ro.from_rotvec((A.inv() * B).as_rotvec() * (tau - i)[:, None])).as_matrix()
def ease(c, G, hang, sg):
    """The bones' own path against pelvis or chest, smoothed over neighbouring frames: floor and bone lengths put corners back into the smooth targets."""
    ix, NM = G['ix'], G['NM']; md = 'wrap' if c.loop else 'nearest'
    for j in hang:
        b = ix['B_Spine2' if NM[j].startswith('Lock') else 'B_Pelvis']; A = Ro.from_matrix(c.R[:, b].transpose(0, 2, 1) @ c.R[:, j]); m = A.mean() if c.loop else A[0]; v = (m.inv() * A).as_rotvec(); v = v[:-1] if c.loop else v; v = gaussian_filter1d(v, FRONT if NM[j].startswith('Front') else sg, axis=0, mode=md); v = np.concatenate([v, v[:1]]) if c.loop else v; c.R[:, j] = c.R[:, b] @ (m * Ro.from_rotvec(v)).as_matrix()
def stage(c, tag):
    if os.environ.get('STAGE'): import wob; stage.m = getattr(stage, 'm', None) or wob.M(); print(wob.text(stage.m, c.R, c.pos(), c.loop, tag), flush=True)
def finish(CL, S0, G, only=()):
    s = Sim(G); NM = G['NM']; ix = G['ix']; hang = [i for i, n in enumerate(NM) if n.startswith(HANG)]; out = {}; c = CL['Standing']; p, o = s.run(c); s.fit(c, p, o); stand = (o['sk'][0], o['fr'][0], {k: o[k][0] for k in STR}); c.R[-1] = c.R[0]; clear_mesh(c, G, 'Standing', np.ones(c.n)); R0 = c.R[0, hang].copy(); c.R[-1] = c.R[0]
    if only and (P / 'work/clips.npz').exists(): out = dict(np.load(P / 'work/clips.npz'))
    OUT = P / os.environ.get('CLIPS_OUT', 'work/clips.npz')
    def one(name):
        c = CL[name]
        if name != 'Standing':
            s.state = stand; p, o = s.run(c); s.fit(c, p, o); stage(c, name + ' fit'); name == 'Death' and fall(c, G); name != 'Death' and ease(c, G, hang, calm_(c)['sr'])
            if c.loop: c.R[-1] = c.R[0]
            elif name != 'Death':                          # the clip starts and ends in the standing pose: what the simulation differs from it at the first frame runs out slowly, the end comes to rest in it
                a0, a1 = 1 - ss(0, T0, c.t), ss(c.t[-1] - T1, c.t[-1], c.t); S_ = CL['Standing']
                for k, j in enumerate(hang):
                    b_ = ix['B_Spine2' if NM[j].startswith('Lock') else 'B_Pelvis']; A = Ro.from_matrix(c.R[:, b_].transpose(0, 2, 1) @ c.R[:, j]); r0 = Ro.from_matrix(S_.R[0, b_].T @ R0[k]); A = A * Ro.from_rotvec((A[0].inv() * r0).as_rotvec()[None] * a0[:, None]); A = A * Ro.from_rotvec((A.inv() * r0).as_rotvec() * a1[:, None]); c.R[:, j] = c.R[:, b_] @ A.as_matrix()
            else:
                w = 1 - ss(0, .10, c.t)
                if name != 'Death': w = np.maximum(w, ss(c.t[-1] - .30, c.t[-1], c.t))
                for k, j in enumerate(hang): a = Ro.from_matrix(c.R[:, j]); b = Ro.from_matrix(np.repeat(R0[k][None], c.n, 0)); c.R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
            WIDE = (calm_(c)['cm'], calm_(c)['cg']); w = np.ones(c.n) if c.loop else ss(0, .10, c.t) * ss(1.45, 1.15, c.t) if name == 'Death' else ss(0, T0 * .7, c.t) * ss(c.t[-1], c.t[-1] - T1 * .7, c.t)
            stage(c, name + ' blend')
            for k_ in (4, 3): clear_mesh(c, G, name, w, k_); stage(c, f'{name} clear{k_}'); lie(c, G, *((.004, ('Front', 'Lock')) if name == 'Death' else (.008, ('Skirt',), False, WIDE, w)))
            if name == 'Death': lie(c, G, -.016, ('Skirt',), False)      # the hem lies in the grass, at most 16 mm deep
            if name != 'Death': clear_mesh(c, G, name, w, 9); lie(c, G, .004, ('Skirt',), False, WIDE, w)
            if c.loop: c.R[-1] = c.R[0]
        ONE_OUT[name] = (c.R, c.pos(), c.t[-1]); print(name.ljust(9), 'n', c.n, 's', round(float(c.t[-1]), 3), c.info, flush=True); return name, ONE_OUT[name]
    global _ONE; _ONE = one; todo = sorted((n for n in CL if not only or n in only), key=lambda n: -CL[n].n)
    with multiprocessing.get_context('fork').Pool(5) as pool:
        for name, (R_, p_, t_) in pool.imap_unordered(_call, todo): out[name + '|R'], out[name + '|p'], out[name + '|s'] = R_, p_, t_
    if 'Death|R' in out: out['Dead|R'], out['Dead|p'], out['Dead|s'] = np.repeat(out['Death|R'][-1:], 31, 0), np.repeat(out['Death|p'][-1:], 31, 0), 1.0
    np.savez_compressed(OUT, **out); print('CLIPS written')
