"""Step 1g: the white hair: broad strands swept back from the forehead over the crown, the ears free; behind them they hang to the shoulders and end in uneven blunt tongues. One surface function gives the detailed mesh (with fine locks) and the
game mesh: columns are circles about an axis through both ears (beta: how far to the side, phi: from the forehead over the crown to the back), then they hang down and lie on the armour. (Method of ../mm8_m424_opus, here without Blender.)
And the white moustache whose ends hang down beside the mouth. Parts Hair, Moustache."""
from nb import *
from scipy.spatial import ConvexHull
EAR = np.load(W / 'ear_w.npy'); d_ = np.load(W / 'skin_cage.npz'); ids = np.load(W / 'cage_order.npz')['ids']; co = d_['X']; EAR = EAR[ids]; EZ, Y0 = float(d_['EZ']), float(d_['Y0']); SKP = load('Skin'); SK = SKP.tree()
F_ = [tuple(int(i) for i in f if i >= 0) for f in d_['F']]; fs = [f for f in F_ if max(EAR[list(f)]) < .85 and co[list(f)][:, 2].mean() > 1.30]; S = Tree(co, fs); hd = co[(co[:, 2] > EZ + .03) & (EAR < .1)]; CY = (hd[:, 1].min() + hd[:, 1].max()) / 2; ear = co[(EAR > .6) & (co[:, 0] > 0)]; ear = ear[ear[:, 0] < np.percentile(ear[:, 0], 40)]
C = np.array([0, ear[:, 1].mean() + .006, EZ - .004]); print('axis', C.round(3), 'ear root', ear.min(0).round(3), ear.max(0).round(3), 'eye z', round(EZ, 3))
def az_of(p): return np.degrees(np.arctan2(np.abs(p[0]), -(p[1] - CY)))
HL = ([0, 7, 16, 26, 36, 46, 54, 62, 70, 80, 88, 104, 180], [.052, .056, .066, .074, .072, .058, .040, .024, .012, .004, 0, -.01, -.02])      # hairline height over the eyes: a slight point in front
def hz(a): return EZ + np.interp(a, *HL)
BM = math.radians(72); NB, NP, NH = 141, 90, 80; beta = np.linspace(-BM, BM, NB)
hv = co[(EAR < .1) & (co[:, 2] > EZ - .045)]; HU = Tree(hv, ConvexHull(hv).simplices)
def ray(b, f, w=0.0):                                      # the scalp at the hairline, further back the skull's convex hull: smooth, and closed where the ears are
    d = np.array([math.sin(b), -math.cos(b) * math.cos(f), math.cos(b) * math.sin(f)]); q = HU.cast(C + d * .3, -d); q = q[3]; h = S.cast(C + d * .3, -d); h = h[3] if h else None; h = q if h is None or h > q + .010 else h; return C + d * (.3 - h * (1 - w) - q * w)
PHI1 = math.radians(176); f0 = np.empty(NB)
for i, b in enumerate(beta): f0[i] = next(f for f in np.radians(np.arange(28, 160, .5)) if (lambda p: p[2] > hz(az_of(p)))(ray(b, f)))
f0 = (f0 + f0[::-1]) / 2
for _ in range(30): f0[1:-1] = (f0[:-2] + 2 * f0[1:-1] + f0[2:]) / 4
f0 += np.radians(1.1 * np.sin(beta * 23 + 1) + .8 * np.sin(beta * 41 + 2) + .5 * np.sin(beta * 67))      # an uneven hairline
print('hairline phi', np.degrees(f0[::20]).round()); G = np.empty((NB, NP + NH, 3)); TOP = np.empty((NB, NP))
for i, b in enumerate(beta):
    for j, f in enumerate(np.linspace(f0[i], PHI1, NP)): G[i, j] = ray(b, f, float(ss(0, .3, j / NP)))
# --- hanging part: down from the back of the head, kept off the neck, then lying on the collar and the plates
def outside(nm, mats):                                     # only the faces one sees: a lock never slips behind the collar's lip
    p = load(nm); c = p.v[p.f[:, :3]].mean(1); n = np.cross(p.v[p.f[:, 1]] - p.v[p.f[:, 0]], p.v[p.f[:, 2]] - p.v[p.f[:, 0]]); r = c - [0, -.03, 1.25]; k = np.isin(p.m, mats) & ((n * r).sum(1) > 0); return Tree(p.v, p.f[k])
cl = [(outside('Breast', ['black']), .0070), (outside('Collar', ['gold']), .0150), (outside('Pauldron.L', ['black']), .0050), (outside('Pauldron.R', ['gold']), .0050)]
def off(p, neck):
    for _ in range(3):
        for t, c in [(S, neck)] + cl:
            h = t.nearest(p, .06)
            if h is None: continue
            q, n = h[0], h[1]; d = p - q; k = d @ n
            if np.linalg.norm(d - n * k) < .012 and k < c: p = p + n * (c - k)
    return p
LEN = np.interp(np.abs(beta) / BM, [0, .35, .7, 1], [.200, .195, .165, .118]); XE = np.sin(beta) / math.sin(BM) * .089
for i in range(NB):
    p = G[i, NP - 1].copy(); st = LEN[i] / NH; v = np.array([0, .1, -1.])
    for j in range(NH):
        u = (j + 1) / NH; w = np.array([(XE[i] - p[0]) * 9, (.10 if abs(beta[i]) < .5 else .22) * (1 - u), -1.]); v = .7 * v + .3 * w / np.linalg.norm(w); v /= np.linalg.norm(v); q = off(p + v * st, .002 + .013 * float(ss(0, .40, u))); d = q - p; q = p + d / np.linalg.norm(d) * st; v = .5 * v + .5 * d / np.linalg.norm(d); G[i, NP + j] = p = q
for _ in range(10):
    G[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4; k = slice(NP - 14, NP + NH - 1); G[:, k] = (G[:, NP - 15:NP + NH - 2] + 2 * G[:, k] + G[:, NP - 13:NP + NH]) / 4; G = (G + G[::-1] * [-1, 1, 1]) / 2
for i in range(NB):
    for j in range(NP + 2, NP + NH): G[i, j] = off(G[i, j], .002 + .012 * float(ss(0, .40, (j - NP) / NH)))
for _ in range(16): G[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4; k = slice(NP - 14, NP + NH - 1); G[:, k] = (G[:, NP - 15:NP + NH - 2] + 2 * G[:, k] + G[:, NP - 13:NP + NH]) / 4
for _ in range(25): k = slice(NP - 18, NP + 22); G[:, k] = (G[:, NP - 19:NP + 21] + 2 * G[:, k] + G[:, NP - 17:NP + 23]) / 4
def nrm(G):
    n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; return n * np.sign((n * (G - [0, C[1], 0]) * [1, 1, .6]).sum())
for _ in range(12):                                        # the ends lie evenly
    k = slice(NP + 20, NP + NH - 1); G[1:-1, k] = (G[:-2, k] + 2 * G[1:-1, k] + G[2:, k]) / 4; G[:, k] = (G[:, NP + 19:NP + NH - 2] + 2 * G[:, k] + G[:, NP + 21:NP + NH]) / 4
G[..., 1] += .010 * np.exp(-((G[..., 2] - 1.425) / .045) ** 2) * np.exp(-(G[..., 0] / .06) ** 2) * (G[..., 1] > 0)      # room over the collar at the nape when the head goes back
N_ = nrm(G)
for _ in range(25): k = slice(NP + 10, NP + NH - 1); N_[1:-1, k] = (N_[:-2, k] + 2 * N_[1:-1, k] + N_[2:, k]) / 4; N_[:, k] = (N_[:, NP + 9:NP + NH - 2] + 2 * N_[:, k] + N_[:, NP + 11:NP + NH]) / 4; N_[:, -1] = N_[:, -2]
N_ /= np.linalg.norm(N_, axis=2)[..., None]; G[:, NP:] += N_[:, NP:] * (.003 * ss(0, .6, np.arange(NH) / NH))[None, :, None] * (1 + 1.3 * np.abs(np.linspace(-1, 1, NB)) ** 2)[:, None, None]
f0_ = None
L_ = np.concatenate([np.zeros((NB, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1); LS = L_[:, NP - 1]; print('scalp length', LS[NB // 2].round(3), 'ends', G[::20, -1].round(3).tolist())
def look(A, b, r):                                         # bilinear in (beta, row)
    x = np.clip((b + BM) / (2 * BM) * (NB - 1), 0, NB - 1.001); y = np.clip(r, 0, NP + NH - 1.001); i, j = x.astype(int), y.astype(int); s, t = (x - i)[..., None], (y - j)[..., None]; return A[i, j] * (1 - s) * (1 - t) + A[i + 1, j] * s * (1 - t) + A[i, j + 1] * (1 - s) * t + A[i + 1, j + 1] * s * t
K = 7; DB = 2 * BM / K; g = np.random.default_rng(424); SH = np.r_[.90, 1.02, .92, 1.0, .91, 1.03, .92]; WD = np.r_[.95, 1.22, .80, 1.12, .84, 1.2, .90]; WD = WD / WD.sum() * 2 * BM; BC = -BM + np.cumsum(WD) - WD / 2; WV = g.uniform(0, 6.28, K); FA = g.uniform(0, 6.28, (K, 12)); SPLIT = .62
# every strand ends in one broad tongue, cut a little slantwise: how much shorter it is at each column (share of the hanging length)
FT = [-1, -.66, -.33, 0, .33, .66, 1]; FE = [[0.062, 0.025, 0.006, 0.0, 0.019, 0.043, 0.081], [0.093, 0.056, 0.031, 0.012, 0.0, 0.012, 0.056], [0.062, 0.019, 0.0, 0.012, 0.031, 0.056, 0.087], [0.081, 0.043, 0.019, 0.0, 0.006, 0.025, 0.068], [0.056, 0.012, 0.0, 0.019, 0.037, 0.062, 0.093], [0.081, 0.05, 0.025, 0.006, 0.0, 0.019, 0.062], [0.074, 0.037, 0.012, 0.0, 0.012, 0.031, 0.062]]
def strand(k, t, r, fine):
    """Outside and inside of strand k at t (-1..1 across) and row r (0 hairline, NP the back of the head, NP + NH the tip)."""
    u = np.clip((r - NP) / NH, 0, 1); s = np.clip(r / NP, 0, 1); lat = 1 - .13 * ss(SPLIT, 1.04, u) ** 1.3; fork = np.interp(t, FT, FE[k]); sway_ = (.09 if k in (0, K - 1) else .20) * DB * np.sin(5.5 * u + 2.6 * (k + t / 2 * (1 - ss(SPLIT - .02, SPLIT + .16, u)))) * ss(.05, .6, u)
    edge = (k == 0) & (t < 0) | (k == K - 1) & (t > 0); b = BC[k] + t * WD[k] / 2 * lat + sway_ + .10 * DB * np.sin(math.pi * 2 * s) * np.sin(1.3 * k) * (1 - np.abs(t)) * (1 - s)
    r2 = np.where(r > NP, NP + (r - NP) * (1 + (SH[k] - 1) * ss(SPLIT, 1, u)) * (1 - fork * ss(SPLIT, 1, u)), r); p = look(G, b, r2); n = look(N_, b, r2); n /= np.linalg.norm(n, axis=-1)[..., None]
    lift = ss(0, .13, s) * (1 - .30 * ss(.55, 1.0, s)); body_ = .0120 * (1 - .60 * ss(math.radians(46), math.radians(66), np.abs(b)) * (1 - ss(0, .35, u))) * lift * (1 - .72 * ss(.55, 1, u)); bump = .0062 * ss(0, .16, s) * (1 - .55 * ss(.50, 1, u)); pr = np.clip(1 - np.abs(t) ** 2.3, 0, 1) ** .62; pr = pr * (1 + .10 * np.sin(3 * t + WV[k])); h = body_ + bump * pr + .0040 * np.sin(TAU * 1.7 * s + 1.9 * k + .9 * t) * ss(.08, .28, s) * (1 - ss(.80, 1, s)) + .0030 * np.sin(8.5 * u + 2.3 * k) * ss(.05, .3, u) * (1 - ss(.7, 1, u))      # waves
    h = np.where(edge, h * np.clip(1 - np.abs(t) ** 4 * (1 - ss(.0, .25, u)), 0, 1), h); h = h * (1 - .75 * ss(.90, 1, u)) - .0012 * (s < .02)
    if fine:
        x = (t + .10 * np.sin(7 * s + 5 * u + WV[k])) * 1.0; d = sum(a * np.sin(f * x + FA[k, i] + (2.0 + .5 * i) * np.sin(1.7 * s + 2.2 * u + FA[k, i + 6])) for i, (f, a) in enumerate(((5, .0013), (9, .0010), (17, .0006), (29, .0004), (47, .0003), (71, .0002)))); h = h + d * (1 - np.abs(t) ** 12) * ss(0, .035, s) * (1 - .6 * ss(.85, 1, u))
    h = np.where(~(edge & (np.abs(t) > .8)), np.maximum(h, -.0030 + .0052 * ss(0, .030, s)), h); h = np.where(s < 1e-6, -.0030, h)
    return p + n * h[..., None], p + n * (.0006 + .0002 * u)[..., None]
def orient(v, F):                                          # strands stay as built; only the sense of the whole is checked
    T, _ = tris(F); n = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]); c = v[T].mean(1); q = c[:, 2] > EZ + .03; return F if ((n * (c - [0, C[1], C[2]])).sum(1)[q]).sum() > 0 else [x[::-1] for x in F]
def build(name, T, TI, rows_, fine, r_in, few=None, fr=0):      # few: the columns used above row fr
    V_, F_ = [], []
    def put(a): o = len(V_); V_.extend(a.reshape(-1, 3).tolist()); return o + np.arange(a.shape[0] * a.shape[1]).reshape(a.shape[:2])
    for k in range(K):
        r, t = np.meshgrid(rows_, T, indexing='ij'); A, _ = strand(k, t, r, fine); a = put(A); ri = rows_[rows_ >= r_in]; r, t = np.meshgrid(ri, TI, indexing='ij'); _, B = strand(k, t, r, False); b = put(B); o = len(rows_) - len(ri)
        for i in range(len(rows_) - 1):
            if few is None or i >= fr: F_.extend((a[i, j], a[i + 1, j], a[i + 1, j + 1], a[i, j + 1]) for j in range(len(T) - 1))
            else: F_.extend(tuple([a[i, j]] + [a[i + 1, x] for x in (range(j, j2 + 1) if i == fr - 1 else (j, j2))] + [a[i, j2]]) for j, j2 in zip(few[:-1], few[1:]))
        for i in range(len(ri) - 1): F_.extend((b[i, j], b[i, j + 1], b[i + 1, j + 1], b[i + 1, j]) for j in range(len(TI) - 1))
        sp = NP + (SPLIT - .02) * NH
        for i in range(len(ri) - 1):                       # sides: after the strands part, and the outer edge all the way
            for j, jj, out_ in ((0, 0, k == 0), (len(T) - 1, len(TI) - 1, k == K - 1)):
                if out_ or ri[i + 1] > sp: q = (a[i + o, j], b[i, jj], b[i + 1, jj], a[i + 1 + o, j]); F_.append(q if j == 0 else q[::-1])
        for j in range(len(TI) - 1):                       # the tip
            m = (len(T) - 1) // (len(TI) - 1); w = [a[-1, x] for x in range(j * m, (j + 1) * m + 1)]; F_.append(tuple([b[-1, j], b[-1, j + 1]] + w[::-1]))
    v = np.array(V_); r_ = np.round(v / 2e-5).astype('i8'); _, i1, inv = np.unique(r_, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); v = v[i1]; o = []
    for f in F_:
        f = [int(inv[i]) for i in f]; f = [x for i, x in enumerate(f) if x != f[i - 1]]
        if len(set(f)) >= 3: o += [f] if len(f) <= 4 else [[f[0], f[i], f[i + 1]] for i in range(1, len(f) - 1)]
    o = orient(v, o); print(name, 'tris', sum(len(x) - 2 for x in o)); return v, o
hv_, hf_ = build('Hair', np.linspace(-1, 1, 49), np.linspace(-1, 1, 9), np.r_[np.linspace(0, NP, 150)[:-1], np.linspace(NP, NP + NH, 130)], True, NP * .72)
lowt = np.array(FT)[[0, 1, 3, 5, 6]]; rl = np.r_[np.array([0, .03, .11, .22, .34, .48, .63, .80]) * NP, NP + np.array([-.04, .16, .34, .52, .72, .88, 1.0]) * NH]
lv_, lf_ = build('HairPlain', lowt, np.array([-1, 1]), rl, False, NP * .75, few=[0, 1, 2, 3, 4], fr=10)
# ---- loose locks on top: they start at different places of the hairline, some a little out on the forehead, wave back over the crown and sink into the mass: no cap with one edge
HB, HB2 = Tree(hv_, pad(hf_)), Tree(lv_, pad(lf_)); LSK = load('Skin'); SK2 = Tree(LSK.lv, LSK.lf)
def on_hair(b, r):                                         # the surface under a lock and its normal; r < 0: on the skin in front of the hairline
    b, r = np.array([float(b)]), float(r); p, n = look(G, b, np.array([max(r, 0.)]))[0], look(N_, b, np.array([max(r, 0.)]))[0]; n = unit(n)
    if r < 0: d = unit(p - look(G, b, np.array([5.]))[0]); p = p + d * (-r) * .0018
    q = max([h[0] @ n for h in (t_.cast(p + n * .08, -n, .13) for t_ in (HB, HB2, SK2, SK)) if h] + [p @ n]); return p + n * (q - p @ n), n
#        beta deg, from row, to row, half width deg, height, wave deg, phase
LOCKS = [(-57, -1, 78, 7.0, .0050, 3.0, .4), (-47, 1, 62, 5.0, .0060, 4.0, 2.2), (-35, -2, 74, 6.8, .0075, 4.5, .9), (-23, 0, 56, 4.4, .0065, 4.0, 3.6), (-13, -3, 70, 6.0, .0080, 4.5, 5.2), (-2, 0, 60, 4.2, .0070, 4.0, 1.3), (8, -2, 76, 6.6, .0080, 5.0, 2.9),
         (20, 1, 58, 4.6, .0065, 4.0, 4.4), (31, -2, 72, 6.6, .0078, 4.5, .2), (45, 0, 60, 5.2, .0062, 4.0, 3.0), (56, -1, 80, 7.2, .0050, 3.0, 1.8), (-38, 70, 138, 7.5, .0060, 5.0, 1.0), (-12, 62, 146, 7.0, .0065, 5.5, 3.1), (15, 66, 136, 7.5, .0065, 5.0, 5.0), (41, 72, 144, 7.0, .0060, 5.0, 2.4)]
for q_, (b0, r0, r1, w_, top, am, ph) in enumerate(LOCKS):
    X_ = np.array([0, .10, .25, .43, .62, .81, 1.]); wd = np.array([.55, .90, 1.0, 1.0, .92, .72, .30]); hp = np.array([.12, .70, 1.0, 1.0, .85, .60, .05]) if r0 < 40 else np.array([.05, .6, 1., 1., .9, .65, .10]); rows = []
    for x, w1, h1 in zip(X_, wd, hp):
        r = r0 + (r1 - r0) * x; bm = b0 + am * math.sin(TAU * .95 * x + ph) * ss(0, .25, x); row = []
        for t_, h_ in ((-1, -.0022), (-.38, top * h1), (.42, top * h1 * .82), (1, -.0022)): p, n = on_hair(math.radians(np.clip(bm + t_ * w_ * w1, -71, 71)), r + (0 if abs(t_) < .9 else 1.5 * (x == 0))); row.append(np.r_[p + n * h_, t_, x])
        rows.append(row)
    R_ = np.array(rows)
    for _ in range(5):                                     # between two rings the straight lock would sink into the round head: lift the rings until the middle stands clear as well
        up = np.zeros((7, 4))
        for i in range(6):
            for j in (1, 2):
                for f_ in (.3, .5, .7):
                    m_ = R_[i, j, :3] * (1 - f_) + R_[i + 1, j, :3] * f_; n_ = unit(m_ - [0, C[1], C[2]]); q_n = max([h[0] @ n_ for h in (t_.cast(m_ + n_ * .06, -n_, .09) for t_ in (HB, HB2)) if h] + [-9.]); need = q_n + top * (.55 if 0 < i < 5 else .15) - m_ @ n_
                    if need > 0: up[i, j] = max(up[i, j], need * (.6 if i else .25)); up[i + 1, j] = max(up[i + 1, j], need * (.6 if i < 5 else .1))
        R_[..., :3] += unit(R_[..., :3].reshape(-1, 3) - [0, C[1], C[2]]).reshape(7, 4, 3) * up[..., None]
    V5 = R_.reshape(-1, 5); F4 = quads(7, 4, closed=False); F4 += [(3, 2, 1, 0), (24, 25, 26, 27)]; T3, _ = tris(F4); n_ = np.cross(V5[F4[7][1], :3] - V5[F4[7][0], :3], V5[F4[7][2], :3] - V5[F4[7][0], :3]); F4 = [f[::-1] for f in F4] if n_ @ (V5[5, :3] - [0, C[1], C[2]]) < 0 else F4
    vv, ff, _ = subdiv(V5, F4, ['hair'] * len(F4), None, 4); nn = normals(vv[:, :3], ff); tt, xx = vv[:, 3], vv[:, 4]; d = sum(a * np.sin(f * tt + FA[q_ % K, i] + (1.6 + .4 * i) * np.sin(3 * xx + FA[q_ % K, i + 6])) for i, (f, a) in enumerate(((4, .0008), (9, .0008), (17, .0005), (31, .0003)))); hvq = vv[:, :3] + nn * (d * np.clip(1 - np.abs(tt) ** 6, 0, 1))[:, None]
    hf_ = np.vstack([pad(hf_), np.where(pad(ff) >= 0, pad(ff) + len(hv_), -1)]); hv_ = np.vstack([hv_, hvq]); lf_ = np.vstack([pad(lf_), np.where(pad(F4) >= 0, pad(F4) + len(lv_), -1)]); lv_ = np.vstack([lv_, hvq[:28]])
from scipy.spatial import cKDTree
ET = tris(SKP.f)[0]; ET = ET[np.abs(SKP.v[ET][:, :, 0]).min(1) > .056]; ET = ET[EAR[cKDTree(co).query(SKP.v[ET].mean(1))[1]] > .45]; ES = Tree(SKP.v, ET)      # nothing of the hair stands through an ear: the ear covers it
def under_ear(v):
    v = v.copy(); m = np.nonzero((np.abs(v[:, 0]) > .058) & (v[:, 2] > EZ - .06) & (v[:, 2] < EZ + .10) & (v[:, 1] < C[1] + .03))[0]; o = v[m] * [0, 1, 1] + np.c_[.060 * np.sign(v[m, 0]), 0 * m, 0 * m]; t, i, _ = ES.rays(o, np.c_[np.sign(v[m, 0]), 0 * m, 0 * m], .06); lim = .060 + t - .0022; b = (i >= 0) & (np.abs(v[m, 0]) > lim) & (np.abs(v[m, 0]) < lim + .016); v[m[b], 0] = np.sign(v[m[b], 0]) * lim[b]; print('kept inside the ears', int(b.sum())); return v
hv_, lv_ = under_ear(hv_), under_ear(lv_)
print('hair with locks', len(tris(lf_)[0]))
Part('Hair', hv_, hf_, ['hair'] * len(hf_), lv_, lf_, ['hair'] * len(lf_)).save()
# ---- moustache: two flat halves with a parting under the nose, broad in the middle, running out thin beside the mouth to the chin
mx, lipz = float(d_['mc'][0]) / .0225, float(d_['lip']) + .0670; UZ = lambda L: [(x * mx, z + lipz) for x, z in L]
OUT, INN, TH, TIPX = UZ([(0, -.0505), (.0060, -.0445), (.0170, -.0462), (.0275, -.0560), (.0318, -.0710), (.0318, -.0870)]), UZ([(0, -.0545), (.0050, -.0610), (.0140, -.0625), (.0225, -.0680), (.0268, -.0780), (.0286, -.0895)]), [.0008, .0036, .0040, .0036, .0028, .0018], UZ([(.0300, -.1035)])[0]
skin = lambda x, z: SK.cast([x, -.5, EZ + z], [0, 1, 0]); half = []
for (xu, zu), (xl, zl), th_ in zip(OUT, INN, TH):
    row = []
    for t, h in ((0, -.25), (.12, .60), (.50, 1.), (.88, .70), (1.0, -.25), (.50, -.45)): x, z = xu + (xl - xu) * t, zu + (zl - zu) * t; q = skin(max(x, 1e-4), z); n = q[1] if q[1][1] < 0 else -q[1]; n = unit(n * [.8, 1, .25] + [0, -.35, 0]); n[0] *= x > 1e-3; row.append(q[0] + n * (th_ * h + .0004))
    row = np.array(row); row[1:4, 1] = np.minimum(row[1:4, 1], np.interp([.12, .5, .88], [0, 1], row[[0, 4], 1]) - th_ * .5); half.append(row)      # bridges the dip between the lips
half = np.array(half); half[0, :, 0] = 0; CG = Cage(); rows = np.vstack([half[:0:-1] * [-1, 1, 1], half]); i = CG.grid(rows, 'hair')
for r, s in ((0, -1), (-1, 1)): CG.cap(i[r], 'hair', flip=s < 0, tip=skin(TIPX[0] * s, TIPX[1])[0] + [0, -.0010, 0])
CO, CI = spline(np.c_[np.array(OUT + [TIPX]), np.zeros(7)], 80)[:, :2], spline(np.c_[np.array(INN + [TIPX]), np.zeros(7)], 80)[:, :2]; CM = (CO + CI) / 2; CL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(CM, axis=0), axis=1))]
def hairs(v, n):
    x = np.abs(v[:, 0]); z = v[:, 2] - EZ; i = np.hypot(x[:, None] - CM[:, 0], z[:, None] - CM[:, 1]).argmin(1); a, b = CO[i], CI[i]; q = (((np.c_[x, z] - a) * (b - a)).sum(1) / np.maximum(((b - a) ** 2).sum(1), 1e-7)); l = CL[i]; sg = np.sign(v[:, 0]); f = q * 24 - l * 90 * (q - .2); fr = ss(.1, .5, -n[:, 1])
    return v + n * (fr * (.0008 * np.sin(f + 1.2 * np.sin(l * 200 + sg)) + .0006 * noise(f * .8, l * 60, 90, 7, 1, 2) + .00035 * np.sin(f * 3.7 + 2 * np.sin(l * 300 + 2 * sg)) - .0016 * np.exp(-(x / .0016) ** 2) * ss(.1, .8, q)))[:, None]
part('Moustache', CG, 4, hairs)
# ---- the white brows: thin raised pieces on the ridge, low and broad at the nose, thin and high at the temple
LS_ = load('Skin'); LK = Tree(LS_.lv, LS_.lf); BR = d_['brow']; CB = Cage(); sk2 = lambda x, z: min((t_.cast([x, -.5, EZ + z], [0, 1, 0]) for t_ in (SK, LK)), key=lambda q: q[0][1])
for s in (1, -1):
    c_ = spline(np.c_[BR + [0, .0012], np.zeros(len(BR))], 6)[:, :2]; c_[0] += [-.0004, -.0004]; hw_ = np.array([.0034, .0044, .0042, .0036, .0028, .0014]); tk = np.array([.0020, .0036, .0036, .0034, .0032, .0022]); rows = []
    for c, w, k_ in zip(c_, hw_, tk):
        row = []
        for u, h in ((1, -.8), (.30, 1.), (-.55, .9), (-1.05, -.8)): q = sk2(c[0] + .15 * u * w, c[1] + u * w); n = q[1] if q[1][1] < 0 else -q[1]; row.append((q[0] + unit(n + [0, -.6, 0]) * k_ * h) * [s, 1, 1])
        rows.append(row)
    i = CB.grid(np.array(rows), 'brow', closed=False, flip=s < 0); CB.face([[i[0, 3], i[0, 2], i[0, 1], i[0, 0]][::-s], [i[-1, 0], i[-1, 1], i[-1, 2], i[-1, 3]][::-s]], 'brow')
def browhair(v, n): x, z = np.abs(v[:, 0]), v[:, 2] - EZ; return v + n * (.0005 * ss(.1, .5, -n[:, 1]) * (np.sin((x * .75 - z) * 2600 + 1.5 * np.sin(x * 500)) + .6 * np.sin((x * .5 - z) * 4700)))[:, None]
bp_ = part('Brows', CB, 4, browhair, orient=False, save=False); G_ = CB.v if hasattr(CB, 'v') else None; o_ = 0
for s in (1, -1):                                          # the game mesh stands as high and as broad over ITS skin as the detailed brow over its own; the subdivision had shrunk it to a wire
    for c, w, k_ in zip(c_, hw_, tk):
        for u, h in ((1.05, -.12), (.42, 1.05), (-.55, 1.05), (-1.1, -.12)): q = LK.cast([c[0] + .15 * u * w, -.5, EZ + c[1] + u * w], [0, 1, 0]); n = q[1] if q[1][1] < 0 else -q[1]; bp_.lv[o_] = (q[0] + unit(n + [0, -.6, 0]) * k_ * h) * [s, 1, 1]; o_ += 1
assert o_ == len(bp_.lv), (o_, len(bp_.lv)); bp_.save()
if '--pic' in sys.argv:
    import shot; n = ['Skin', 'Eye.L', 'Eye.R', 'Hair', 'Moustache', 'Brows', 'Collar', 'Breast', 'Pauldron.L', 'Pauldron.R', 'Bosses']
    for low in (0, 1): shot.save(shot.vcat([shot.hcat([shot.small(shot.view(shot.parts(n, low), shot.DIR[d], center=(0, -.03, 1.49), wide=.40, h=1300)) for d in q]) for q in (('front', 'q', 'left'), ('back', 'qb', 'top'))]), W / f'tmp/hair{low}.png')
