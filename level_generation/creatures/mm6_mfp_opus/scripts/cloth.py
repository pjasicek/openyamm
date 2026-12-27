"""Step 3: skirt, braid and earrings on the finished body motion. work/clips_body.npz -> work/clips.npz. cloth.py [clips].
Skirt: the nodes of the twelve chains form one open cloth sheet (u = 0 is the outer edge in front, the last columns lie under it). Lengths down the cloth are kept, around it only a little stretch; test points between the nodes keep it off the legs.
Braid and earrings: hanging chains that keep off the posed mesh."""
import os, sys
from anim import *
import skel
d = dict(np.load(P / 'work/clips_body.npz')); OUT = P / 'work/clips.npz'; ALL = [c for c in sorted({k.split('|')[0] for k in d}) if c != 'Dead']; only = sys.argv[1:] or ALL; import os; ENV = lambda k, v: float(os.environ.get(k, v)); SUB, IT = int(ENV('CL_SUB', 18 if only[0] in ('Walk2', 'Jog', 'Sprint') else 10)), int(ENV('CL_IT', 24 if only == ['Death'] else 14)); DT = 1 / 30 / SUB; SUBB = 10; DTB = 1 / 30 / SUBB
CH = [(n, par, np.asarray(q, float)) for n, par, q in skel.chains()]; SK = np.stack([q for n, _, q in CH if 'Skirt' in n]); C, NP = SK.shape[:2]; PEL = ix['B_Pelvis']; UC = np.array(skel.UC)
LV = np.linalg.norm(np.diff(SK, axis=1), axis=2); LH = np.linalg.norm(np.diff(SK, axis=0), axis=2); LD1 = np.linalg.norm(SK[1:, 1:] - SK[:-1, :-1], axis=2); LD2 = np.linalg.norm(SK[:-1, 1:] - SK[1:, :-1], axis=2)
SA_, SB_ = np.meshgrid([0, .2, .4, .6, .8], [.25, .5, .75, 1.], indexing='ij'); SA_, SB_ = SA_.ravel(), SB_.ravel()      # test points of a cell: along the row, down the column
LAPO, LAPI = [0, 1, 2], [9, 10, 11]                            # the outer edge and the columns under it
def legcaps():
    """capsules of the legs: radius at both ends, from the modelled skin and no larger than the cloth leaves room for"""
    o = []; V = r.V; sk = np.char.startswith(PT, 'Leg')
    for s in 'LR':
        k = np.nonzero(PT == 'Leg.' + s)[0]; hip, kn, an = (Bp[ix[f'B_{s}_{x}']] for x in ('Thigh', 'Calf', 'Foot')); q = V[k]; ab = an - kn; h = (q - kn) @ ab / (ab @ ab); e = np.linalg.norm(q - kn - np.clip(h, 0, 1)[:, None] * ab, axis=1); z = lambda a, b: float(np.percentile(e[(h > a) & (h < b)], 88)) if ((h > a) & (h < b)).sum() > 3 else .05
        rs = [(0, z(-.1, .12)), (.33, z(.22, .42)), (.62, z(.5, .72)), (1., z(.9, 1.02))]; o += [(s, 'Calf', 'Foot', a, b, ra, rb) for (a, ra), (b, rb) in zip(rs[:-1], rs[1:])]; o += [(s, 'Thigh', 'Calf', a, b, ra, rb) for a, b, ra, rb in ((0, .3, .085, .082), (.3, .62, .082, .070), (.62, 1., .070, rs[0][1]))]
    return o
GAP = .0065
def cells(x): return x[:-1, :-1], x[1:, :-1], x[:-1, 1:], x[1:, 1:]
def points(x): A, B, C_, D_ = cells(x); a, b = SA_[:, None, None, None], SB_[:, None, None, None]; return (A * (1 - a) + B * a) * (1 - b) + (C_ * (1 - a) + D_ * a) * b
def normals(x): A, B, C_, D_ = cells(x); g = np.cross((B + D_ - A - C_), (C_ + D_ - A - B)); return g / np.maximum(np.linalg.norm(g, axis=2), 1e-9)[..., None]
def bulge():
    """how far the modelled round cloth stands out of the flat cell at every test point: the skin of the cloth is rounder than its net of joints"""
    import sari as SA
    Zs = np.array([np.r_[skel.ZJ, float(SA.hem(np.array(u)))] for u in UC]); U = UC[:-1, None] + (UC[1:] - UC[:-1])[:, None] * SA_[None]; o = np.zeros((len(SA_), C - 1, NP - 1)); q = points(SK); n_ = normals(SK); mid = np.array([0, -.005, 0]); sgn = np.sign((n_ * (q.mean(0) - mid) * [1, 1, 0]).sum(-1)); f = float(np.median(sgn))
    for i in range(len(SA_)):
        for k in range(NP - 1): z = (Zs[:-1, k] * (1 - SA_[i]) + Zs[1:, k] * SA_[i]) * (1 - SB_[i]) + (Zs[:-1, k + 1] * (1 - SA_[i]) + Zs[1:, k + 1] * SA_[i]) * SB_[i]; o[i, :, k] = ((SA.skirt(U[:, i], z, 0., 0.) - q[i, :, k]) * n_[:, k] * f).sum(1)
    return np.clip(o, -.004, .03), f
SAG, SGN = bulge(); CAPS = legcaps()
def fitted(caps):
    """no leg volume larger than the modelled cloth leaves room for"""
    q = points(SK) + SAG[..., None] * normals(SK)[None] * SGN; o = []
    for s, a, b, h0, h1, ra, rb in caps:
        A, B = (Bp[ix[f'B_{s}_{a}']] * (1 - h) + Bp[ix[f'B_{s}_{b}']] * h for h in (h0, h1)); ab = B - A; t = ((q - A) @ ab / (ab @ ab)); l = np.linalg.norm(q - A - np.clip(t, 0, 1)[..., None] * ab, axis=-1); room = lambda lo, hi: float(l[(t > lo) & (t < hi)].min()) - GAP - .0005 if ((t > lo) & (t < hi)).any() else 9.; o.append((s, a, b, h0, h1, min(ra, room(-.3, .5)), min(rb, room(.5, 1.3))))
    return o
CAPS = fitted(CAPS)
def spread(x, add, cnt):
    """moves the nodes so that the test points move by add; row 0 is sewn to the waist"""
    a, b = SA_[:, None, None, None], SB_[:, None, None, None]; W = ((1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b); o = np.zeros_like(x); w_ = np.zeros(x.shape[:2]); hit = (cnt > 0)[..., None]
    for W_, sl in zip(W, ((slice(None, -1), slice(None, -1)), (slice(1, None), slice(None, -1)), (slice(None, -1), slice(1, None)), (slice(1, None), slice(1, None)))): m = W_ * hit; o[sl] += (add * m).sum(0); w_[sl] += (m ** 2 / np.maximum(sum((q * hit) ** 2 for q in W), 1e-9))[..., 0].sum(0)
    return o / np.maximum(w_, 1.)[..., None]
def link(x, i, j, lo, hi, L, k=1., wi=.5):
    e = x[j] - x[i]; l = np.maximum(np.linalg.norm(e, axis=-1), 1e-9); t_ = np.clip(l, lo * L, hi * L); q = e * ((l - t_) / l)[..., None] * k; x[i] += q * wi; x[j] -= q * (1 - wi)
ALLC = np.arange(C); CALM = ('Standing', 'Fidget', 'Hit')      # the legs hardly leave the bind pose: the cloth keeps the modelled folds
LEGS = {'Walk2': (ENV('CL_K', .2), ENV('CL_C', 1.)), 'Jog': (ENV('CL_K', .2), ENV('CL_C', 1.)), 'Sprint': (ENV('CL_K', .2), ENV('CL_C', 1.)), 'Death': (ENV('CL_KD', .3), 1.)}
HOLD = np.array([.008, .014, .022, .032]); HOLD_ATTACK = np.array([.012, .030, .075, .130]); HOLD_WALK = np.array([.008, .020, .065, .170]); HOLD_RUN = np.array([.010, .026, .085, .19]); HOLD_DEATH = np.array([.010, .024, .055, .085]) * ENV('CL_HD', .25); HOLD_SPRINT = np.array([.012, .040, .140, .280])
def skirt(name, R, p, loop, v, floor=.010):
    n = len(R); M = R[:, PEL] @ BR[PEL].T; hang = np.einsum('nab,ckb->ncka', M, SK - Bp[PEL]) + p[:, PEL][:, None, None]; J = {(s, x): p[:, ix[f'B_{s}_{x}']] for s in 'LR' for x in ('Thigh', 'Calf', 'Foot')}
    if name in CALM:                                           # it hangs plumb from the waist, whatever the hips do
        yaw = np.arctan2(M[:, 1, 0], M[:, 0, 0]); Y = Ro.from_rotvec(np.outer(yaw, [0, 0, 1])).as_matrix(); hang = hang[:, :, :1] + np.einsum('nab,ckb->ncka', Y, SK - SK[:, :1])
    if name in LEGS:                                           # drawn along by the legs: thighs above, shins below, the two sides melt into each other in the middle
        def by(b): i = ix[b]; return np.einsum('nab,ckb->ncka', R[:, i] @ BR[i].T, SK - Bp[i]) + p[:, i][:, None, None]
        z_ = SK[..., 2]; wl = ss(-.075, .075, SK[..., 0])[None, ..., None]; wc = (ss(.56, .37, z_) * LEGS[name][1])[None, ..., None]; wp = ss(.68, .885, z_)[None, ..., None]; q = {s: by(f'B_{s}_Thigh') * (1 - wc) + by(f'B_{s}_Calf') * wc for s in 'LR'}; lb = (q['L'] * wl + q['R'] * (1 - wl)) * (1 - wp) + hang * wp; lb = behind(name, M, hang, lb, n); m_ = 1. if loop else ss(.20, .45, np.arange(n) / 30)[:, None, None, None]; hang = hang * (1 - m_) + lb * m_
    up = M[:, :, 2]; order = ([*range(n - 1)] * 3 + [n - 1]) if loop else [*range(n)]; x = hang[0].copy(); xo = x.copy(); out = np.zeros((n, C, NP, 3)); worst = 0
    def step(f0, f1, u, x, xo, relax=0):
        m = lambda A: A[f0] * (1 - u) + A[f1] * u; h = m(hang); vel = (x - xo) / DT; sp = np.linalg.norm(vel, axis=2)[..., None]; vel = vel * np.minimum(1, 6 / np.maximum(sp, 1e-6)); acc = np.array([0, 0, -9.8]) - 7. * (vel - np.array([0, v * .12, 0])); xn = x + vel * DT + acc * DT * DT
        lie = float(np.clip((.8 - m(up)[2]) / .5, 0, 1)); keep = np.array([1, .40, .36, .30, .26]) if name in CALM else np.ones(5) * (ENV('CL_KE', .95) if name == 'Death' and 11 <= f0 < ENV('CL_KF', 22) else LEGS[name][0]) if name in LEGS else np.array([1, .05, .022, .012, .008]) * (1 - .8 * lie); xn += (h - xn) * np.r_[1., keep[1:]][None, :, None]; caps = [(m(J[s, a]) * (1 - h0) + m(J[s, b]) * h0, m(J[s, a]) * (1 - h1) + m(J[s, b]) * h1, ra, rb) for s, a, b, h0, h1, ra, rb in CAPS]
        for it in range(IT):
            for q in (0, 1): link(xn, (slice(q, C - 1, 2),), (slice(q + 1, C, 2),), .70, 1.03, LH[q::2], .9)
            link(xn, (slice(0, -2),), (slice(2, None),), .74, 9., LH[1:] + LH[:-1], .6)
            link(xn, (slice(0, -1), slice(0, -1)), (slice(1, None), slice(1, None)), .72, 1.05, LD1, .4); link(xn, (slice(1, None), slice(0, -1)), (slice(0, -1), slice(1, None)), .72, 1.05, LD2, .4)
            for k in range(NP - 1): link(xn, (ALLC, np.full(C, k)), (ALLC, np.full(C, k + 1)), 1., 1., LV[:, k], 1., 0. if k == 0 else .3)
            NO = np.broadcast_to(normals(xn)[None] * SGN, (len(SA_), C - 1, NP - 1, 3)); q = points(xn) + SAG[..., None] * NO; add = np.zeros_like(q); cnt = np.zeros(q.shape[:3])
            for A, B, ra, rb in caps:
                ab = B - A; t = np.clip((q + add - A) @ ab / (ab @ ab), 0, 1); e = q + add - A - t[..., None] * ab; l = np.maximum(np.linalg.norm(e, axis=-1), 1e-6); rr = ra + (rb - ra) * t + GAP; en = (e * NO).sum(-1); back = (en < -(ENV('CL_BL', 2.) if name == 'Death' and f0 >= ENV('CL_BF', 11) else ENV('CL_BACK', .45)) * l) & (l < ENV('CL_FAR', 1.5) * rr); pen = np.where(back, rr - en, np.maximum(rr - l, 0)); dr = np.where(back[..., None], NO, e / l[..., None]); add += dr * np.minimum(pen, .05)[..., None]; cnt += pen > 0      # back: the leg has come through, the cloth goes round to its own side again
            fl = np.maximum(floor - (q + add)[..., 2], 0); add[..., 2] += fl; cnt += fl > 0; xn += spread(xn, add, cnt) * 1.25; xn[:, 0] = h[:, 0]
            u_ = xn[9, 1:] * .213 + xn[10, 1:] * .787; e = xn[0, 1:] - u_; l = np.linalg.norm(e, axis=1); g = e * (np.maximum(l - (HOLD_SPRINT if name == 'Sprint' else HOLD_RUN if name == 'Jog' else HOLD_DEATH if name == 'Death' else HOLD_WALK if name == 'Walk2' else HOLD_ATTACK if name == 'Attack' else HOLD), 0) / np.maximum(l, 1e-9))[:, None] * .5; xn[0, 1:] -= g; xn[9, 1:] += g * .213; xn[10, 1:] += g * .787      # tucked in at the waist, the edge slides on the cloth under it only so far
            if it % 2:                                         # the edge lies outside the cloth under it
                T_ = xn[2:C - 1] if 0 else None
                for i, js in ((9, (0, 1)), (10, (0, 1)), (11, (1, 2))):
                    for j in js[:1]:
                        a, b = xn[j, 1:], xn[j + 1, 1:]; ab = b - a; t = ((xn[i, 1:] - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9); on = (t > -.35) & (t < 1.25); tc = np.clip(t, 0, 1)[:, None]; dn = np.r_[xn[j, 2:], xn[j, -1:]] - xn[j, :-1]; nn = np.cross(ab, dn); nn = nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]
                        nn *= np.sign((nn * (np.einsum('ab,b->a', m(M), np.array([0, -1., 0])))).sum(1) + 1e-9)[:, None]; g = ((a + ab * tc - xn[i, 1:]) * nn).sum(1); s_ = np.where(on, np.clip(.005 - g, 0, .03), 0)[:, None] * nn * .5; xn[i, 1:] -= s_; xn[j, 1:] += s_ * (1 - tc); xn[j + 1, 1:] += s_ * tc
        fl = xn[..., 2] < floor + .012; x2 = x.copy(); x2[fl, :2] = x2[fl, :2] * .5 + xn[fl, :2] * .5; return xn, x2
    for _ in range(40 * SUB // 4): x, xo = step(0, 0, 0, x, xo)
    if not loop and name != 'Standing' and START: x = START[0].copy(); xo = x.copy()
    for c, f in enumerate(order):
        if c:
            f0 = order[c - 1]
            for q in range(SUB): x, xo = step(f0, f if f > f0 else n - 1, (q + 1) / SUB, x, xo)
        out[f] = x
    if name == 'Death' and ENV('CL_SM', 1.6): m_ = (ss(4, 8, np.arange(n)) * (1 - ss(33, 38, np.arange(n))))[:, None, None, None]; pr = p[:, PEL][:, None, None]; out = out * (1 - m_) + (gaussian_filter1d(out - pr, ENV('CL_SM', 1.6), axis=0, mode='nearest') + pr) * m_; out[:, :, 0] = hang[:, :, 0]
    if loop: gp = out[-1] - out[0]; print('  ', name, 'skirt loop gap mm', round(1000 * float(np.linalg.norm(gp, axis=2).max()), 1)); out -= np.linspace(0, 1, n)[:, None, None, None] * gp[None]
    return out
def behind(name, M, hang, lb, n):
    """in the death the cloth behind her legs hangs plumb from the seat and falls over the calves instead of going up with them"""
    if name != 'Death': return lb
    yaw = np.arctan2(M[:, 1, 0], M[:, 0, 0]); Y = Ro.from_rotvec(np.outer(yaw, [0, 0, 1])).as_matrix(); pl = hang[:, :, :1] + np.einsum('nab,ckb->ncka', Y, SK - SK[:, :1]); w = ENV('CL_BH', 0.) * ss(.0, .06, SK[..., 1] + .02)[None, ..., None] * ((ss(8, 11, np.arange(n)) * (1 - ss(21, 30, np.arange(n))))[:, None, None, None]); return lb * (1 - w) + pl * w
START = []
def frames_of(x, t): """columns: down the chain, round the cloth, out"""; a = unit(x); b = unit(t - a * (t * a).sum(-1)[..., None]); return np.stack([a, b, np.cross(a, b)], -1)
def tang(x): t = np.empty_like(x[..., :-1, :]); y = (x[..., 1:, :] + x[..., :-1, :]) / 2; t[..., 1:-1, :, :] = y[..., 2:, :, :] - y[..., :-2, :, :]; t[..., 0, :, :] = y[..., 1, :, :] - y[..., 0, :, :]; t[..., -1, :, :] = y[..., -1, :, :] - y[..., -2, :, :]; return t
F0 = frames_of(np.diff(SK, axis=1), tang(SK))
def bind_skirt(R, X):
    Fn = frames_of(np.diff(X, axis=2), tang(X)); G = Fn @ np.swapaxes(F0, -1, -2)[None]
    for c in range(C):
        for k in range(NP - 1): i = ix[f"B_Skirt{'ABCDEFGHIJKL'[c]}{k + 1}"]; R[:, i] = G[:, c, k] @ BR[i]
    return R
SKF = F[(BASE[F[:, 0]] == 'Skirt') & ~np.char.endswith(PT[F[:, 0]], 'lining')]; LGF = F[np.char.startswith(PT[F[:, 0]], 'Leg')]; LINF = F[(BASE[F[:, 0]] == 'Skirt') & np.char.endswith(PT[F[:, 0]], 'lining')]
_seg = np.stack([[r.W[:, ix[f"B_Skirt{'ABCDEFGHIJKL'[c]}{k + 1}"]] for k in range(NP - 1)] for c in range(C)], 0).transpose(2, 0, 1); NW = np.zeros((len(r.V), C, NP)); NW[..., 1:] += _seg * .6; NW[..., :-1] += _seg * .4; NW[..., 0] = 0
def clear(R, root, X, loop, gap=.004, rounds=int(ENV('CL_RD', 50 if only == ['Death'] else 24)), w=1.):
    """the drawn cloth against the drawn legs: what still lies in a leg moves out, with its neighbours and the frames before and after"""
    FC = np.concatenate([SKF, LINF]); bc = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.34, .33, .33), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)]); W = np.einsum('bk,fkcj->bfcj', bc, NW[FC]).reshape(-1, C, NP); W2 = W ** 2; X = X.copy(); n = len(X)
    for it in range(rounds + 5):                               # the last rounds only lift what the legs pressed into the floor
        R = bind_skirt(R, X); p = r.fk(R, root); V_ = r.skin(R, p); add = np.zeros_like(X); w_ = np.zeros(X.shape[:3]); wst = np.zeros(n)
        for f in range(n):
            T = Tree(V_[f], LGF); q = np.einsum('bk,fkc->bfc', bc, V_[f][FC]).reshape(-1, 3); d_, i_, qn, bw, nn = T.near(q, .05); h_ = ((q - qn) * nn).sum(1); so = np.where((i_ < 0) | (np.abs(h_) < .6 * d_), 9, np.where(h_ < 0, -d_, d_)); so = np.where((i_ >= 0) & (d_ < 1e-5), 0, so); so = so if it < rounds else np.full(len(so), 9.); lowz = q[:, 2] < .003; push = nn * (gap - so)[:, None]; push = np.where(so[:, None] < gap, push, 0); push[:, 2] = np.where(lowz, np.maximum(push[:, 2], .003 - q[:, 2]), push[:, 2]); on = np.nonzero((so < gap) | lowz)[0]
            if len(on): dv = push[on]; add[f] = np.einsum('mcj,mk->cjk', W[on], dv); w_[f] = np.maximum(W2[on].sum(0), .25 * W[on].max(0)); wst[f] = 1000 * np.linalg.norm(dv, axis=1).max()
        g = add / np.maximum(w_, .05)[..., None]; g *= np.minimum(1, .02 / np.maximum(np.linalg.norm(g, axis=3), 1e-9))[..., None]; g = gaussian_filter1d(g, .7, axis=0, mode='wrap' if loop else 'nearest') * 1.25 * np.broadcast_to(w, n)[:, None, None, None]; X = X + g; X[:, :, 0] -= g[:, :, 0]
        for _ in range(4):
            e = X[:, 1:] - X[:, :-1]; l = np.maximum(np.linalg.norm(e, axis=3), 1e-9); q = e * (np.maximum(l - ENV('CL_ST', 1.2 if only == ['Death'] else 1.14) * LH[None], 0) / l)[..., None] * .4; q[:, :, 0] = 0; X[:, :-1] += q; X[:, 1:] -= q
            for k in range(NP - 1): e = X[:, :, k + 1] - X[:, :, k]; X[:, :, k + 1] = X[:, :, k] + e / np.maximum(np.linalg.norm(e, axis=2), 1e-9)[..., None] * LV[:, k][None, :, None]
        if loop: X[-1] = X[0]
        if only == ['Death']: q = ss(1.17, 1.34, np.arange(n) / 30)[:, None, None, None]; h_ = root[:, None, None] - root[-1]; X = X * (1 - q) + (X[-1:] + h_) * q      # she lies: the cloth lies still
        if it < rounds: legs_ = wst
        if wst.max() < 1: break
    return X, legs_
def settle(R, root, X, wst, w):
    """the knees give way within three frames and the cloth threw a corner on one of them: smooth over time there, then once more off the legs"""
    n = len(X); m_ = (ss(8.5, 10.5, np.arange(n)) * (1 - ss(14, 17, np.arange(n))))[:, None, None, None]
    for sg, rd in ((ENV('CL_PS', 1.2), 20), (.6, 14)):
        pr = root[:, None, None]; X = X * (1 - m_) + (gaussian_filter1d(X - pr, sg, axis=0, mode='nearest') + pr) * m_
        for k in range(NP - 1): e = X[:, :, k + 1] - X[:, :, k]; X[:, :, k + 1] = X[:, :, k] + e / np.maximum(np.linalg.norm(e, axis=2), 1e-9)[..., None] * LV[:, k][None, :, None]
        X, wst = clear(R, root, X, False, w=w, rounds=rd)
    return X, wst
def hanging(name, R, p, pre, par, rad, loop, v, grav, drag, bendk, faces, own, nseg):
    """a chain of rigid links that swings and keeps off the posed mesh `faces`"""
    q = next(np.asarray(c[2], float) for c in CH if c[0] == pre); L = np.linalg.norm(np.diff(q, axis=0), axis=1); m_ = len(q); n = len(R); M = R[:, ix[par]] @ BR[ix[par]].T; hang = np.einsum('nab,kb->nka', M, q - Bp[ix[par]]) + p[:, ix[par]][:, None]; Xs = r.skin(R, p); trees = [Tree(Xs[f], faces) for f in range(n)]; order = ([*range(n - 1)] * 3 + [n - 1]) if loop else [*range(n)]; x = hang[0].copy(); xo = x.copy(); out = np.zeros((n, m_, 3)); a_ = np.array([.34, .67, 1.])[:, None, None]; r_ = np.asarray(rad)
    sv = Xs[1:] - Xs[:-1]
    TGT = STH.get(pre) if not loop and name != 'Death' else None; tn = np.arange(n) / 30
    def step(f0, f1, u, x, xo, T):
        h = hang[f0] * (1 - u) + hang[f1] * u; vel = (x - xo) / DTB; vel = vel * np.minimum(1, 2.4 / np.maximum(np.linalg.norm(vel, axis=1), 1e-6))[:, None] if name == 'Death' else vel; acc = np.array([0, 0, -grav]) - drag * (vel - np.array([0, v * .3, 0])); xn = x + vel * DTB + acc * DTB * DTB; xn[0] = h[0]; hm = float(ss(tn[-1] - .42, tn[-1] - .03, f0 / 30 + u / 30)) if TGT is not None else 0.
        if hm: xn += (TGT - xn) * min(.16 * hm + (hm > .97), 1); xn[0] = h[0]      # home before the clip ends
        for it in range(10):
            s0 = xn[1] - xn[0]; d0 = h[1] - h[0]; xn[1] += (xn[0] + d0 - xn[1]) * bendk[0]                        # it leaves the head the way it is plaited
            for k in range(m_ - 2): e = xn[k + 2] - xn[k]; l = np.linalg.norm(e); need = max(bendk[1] * (L[k] + L[k + 1]) - l, 0); g = e / max(l, 1e-9) * need * .5; xn[k + 2] += g; xn[k + 1] -= g * .5
            for k in range(m_ - 1): e = xn[k + 1] - xn[k]; l = max(np.linalg.norm(e), 1e-9); g = e * ((l - L[k]) / l); xn[k + 1] -= g * (1. if k == 0 else .7); xn[k] += g * (0. if k == 0 else .3)
            if it % 3 == 2 or it == 9:
                y = xn[:-1] * (1 - a_) + xn[1:] * a_; rr = (r_[:-1] * (1 - a_[..., 0]) + r_[1:] * a_[..., 0]); z = y.reshape(-1, 3); d_, i_, qn, _, nn = T.near(z, .07); so = np.where(i_ < 0, 9, np.where(((z - qn) * nn).sum(1) < 0, -d_, d_)); pen = np.maximum(rr.ravel() + .003 - so, 0); push = np.where((so > .004)[:, None], (z - qn) / np.maximum(d_, 1e-6)[:, None], nn) * np.minimum(pen, .02)[:, None]; fl = np.maximum(rr.ravel() + .002 - z[:, 2], 0); push[:, 2] += fl; push = push.reshape(3, m_ - 1, 3)
                for a, g in zip(a_[:, 0, 0], push): xn[1:] += g * a * .8; xn[1:-1] += g[1:] * (1 - a) * .8
        for k in range(m_ - 1): e = xn[k + 1] - xn[k]; xn[k + 1] = xn[k] + e / max(np.linalg.norm(e), 1e-9) * L[k]
        x2 = x.copy(); fl = xn[:, 2] < r_ + .012; x2[fl] = x2[fl] * .4 + xn[fl] * .6; return xn, x2
    for _ in range(30 * SUBB): x, xo = step(0, 0, 0, x, xo, trees[0])
    if not loop and name != 'Standing' and pre in STH: x = STH[pre].copy(); xo = x.copy()
    for c, f in enumerate(order):
        if c:
            f0 = order[c - 1]; f1 = f if f > f0 else n - 1
            for s_ in range(SUBB): x, xo = step(f0, f1, (s_ + 1) / SUBB, x, xo, trees[f1] if s_ >= SUBB // 2 else trees[f0])
        out[f] = x
    if loop: gp = out[-1] - out[0]; print('  ', name, pre, 'loop gap mm', round(1000 * float(np.linalg.norm(gp, axis=1).max()), 1)); out -= np.linspace(0, 1, n)[:, None, None] * gp[None]
    s0 = np.diff(q, axis=0)
    prev = M.copy()
    for k in range(m_ - 1):                                    # each link turns the shortest way from the one above
        i = ix[f'{pre}{k + 1}']; a = np.einsum('nab,b->na', prev, unit(s0[k])); b = unit(out[:, k + 1] - out[:, k]); c_ = np.cross(a, b); s_ = np.linalg.norm(c_, axis=1); ang = np.arctan2(s_, (a * b).sum(1)); T_ = Ro.from_rotvec(c_ / np.maximum(s_, 1e-9)[:, None] * ang[:, None]).as_matrix() @ prev; R[:, i] = T_ @ BR[i]; prev = T_
    return R, out
STH = {}
def ST_R(): return CL['Standing|R'][0] if 'Standing|R' in CL else np.load(P / 'work/cloth_Standing.npz')['Standing|R'][0]
B0F = F[~np.isin(BASE[F[:, 0]], ('Braid', 'BraidRings', 'Earrings', 'Eye', 'Drops', 'Chain', 'Coins', 'Necklace', 'NoseRing', 'Sandal', 'Pendant', 'PendantDrop', 'Hair', 'Parting', 'Head')) & ~np.char.endswith(PT[F[:, 0]], 'lining') & ~np.char.endswith(PT[F[:, 0]], 'edge')]
EF = F[np.isin(BASE[F[:, 0]], ('Head', 'Blouse', 'Sash', 'Necklace', 'Arm'))]; CL = {}
if __name__ == '__main__':
    old = np.load(OUT) if OUT.exists() else None
    print('leg capsules', [(s, a, round(ra, 3), round(rb, 3)) for s, a, b, h0, h1, ra, rb in CAPS])
    CF = P / 'work/cloth_start.npz'
    if 'Standing' not in only and CF.exists(): q = np.load(CF); START.append(q['X']); STH.update({k: q[k] for k in q.files if k != 'X'})
    for c in sorted(set(only) | (set() if START else {'Standing'}), key=lambda c: c != 'Standing'):
        R, root = d[c + '|R'].copy(), d[c + '|p'][:, 0]; p = r.fk(R, root); loop = c in ('Standing', 'Walk2', 'Jog', 'Sprint'); v = float(d[c + '|v'][0]) if c + '|v' in d else 0.; X = skirt(c, R, p, loop, v); tn = np.arange(len(R)) / 30; wH = np.zeros(len(R)) if loop else np.maximum(1 - ss(0, .10, tn), 0 if c == 'Death' else ss(tn[-1] - .20, tn[-1], tn)); X = X + ((START[0] if START else X[0]) - X) * wH[:, None, None, None]; X, wst = clear(R, root, X, loop, w=1 - wH); X, wst = settle(R, root, X, wst, 1 - wH) if c == 'Death' and ENV('CL_PS', 1.2) else (X, wst); R = bind_skirt(R, X); p = r.fk(R, root)
        lie = c == 'Death'; R, B = hanging(c, R, p, 'B_Braid', 'B_Head', [.016, .021, .022, .021, .018, .008], loop, v * .6, 22. if lie else 15., 7. if lie else 4. if c == 'Walk2' else 6. if c == 'Hit' else 2.2, (.12, .86 if lie else .93), B0F, None, 5)
        for s in 'LR': R, E = hanging(c, R, r.fk(R, root), f'B_Ear{s}1'[:-1], 'B_Head', [.004, .006], loop, v * .3, 14. if c == 'Death' else 9.8, 16., (.02, 0.), EF, None, 1)[0:2]; STH[f'B_Ear{s}'] = E[0] if c == 'Standing' else STH[f'B_Ear{s}']
        if c == 'Standing': START.append(X[0]); STH['B_Braid'] = B[0]
        if c == 'Standing': np.savez(CF, X=X[0], **STH)
        if c != 'Standing' and not loop:                       # first and last frame are the standing ones to the hair
            SR = ST_R(); w2 = np.maximum(1 - ss(0, .08, tn), 0 if c == 'Death' else ss(tn[-1] - .10, tn[-1], tn))
            for i in [j for j in range(len(NM)) if NM[j].startswith(('B_Braid', 'B_Ear', 'B_Skirt'))]: R[:, i] = mix(R[:, i], SR[i], w2)
        p = r.fk(R, root); lh = np.linalg.norm(np.diff(X, axis=1), axis=3) / LH; CL[c + '|R'], CL[c + '|p'] = R, p; [CL.__setitem__(c + '|' + k, d[c + '|' + k]) for k in ('KR', 'Kp', 'v', 'hold', 'settle') if c + '|' + k in d]
        print(f'{c}: cloth stretch round it max {lh.max():.2f}, chain ends off the sheet mm {1000 * np.linalg.norm(p[:, [ix["B_Skirt" + "ABCDEFGHIJKL"[i] + "4"] for i in range(C)]] - X[:, :, 3], axis=2).max():.1f}, cloth in a leg mm (gap 4) per frame', wst.round().astype(int).tolist(), flush=True)
        if c == 'Death': CL['Dead|R'], CL['Dead|p'], CL['Dead|KR'], CL['Dead|Kp'] = (np.repeat(CL['Death|' + k][-1:], 2, 0) for k in ('R', 'p', 'KR', 'Kp'))
    CL = {**({k: old[k] for k in old.files if k not in CL} if old is not None and len(sys.argv) > 1 else {}), **CL}; np.savez(P / f"work/{os.environ['CLIP_OUT']}.npz" if 'CLIP_OUT' in os.environ else OUT, **{k: v for k, v in CL.items() if 'CLIP_OUT' not in os.environ or k.split('|')[0] in only or (k.startswith('Dead') and 'Death' in only)})
