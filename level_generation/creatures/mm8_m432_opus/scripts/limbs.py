"""Step 1f: arms and legs. Arm: polished steel under the shoulder, tier-coloured cloth wound in bands, steel at the elbow between them, black forearm plate, black gauntlet. Legs: tight black leather in one piece from the hips down with
wrapped folds and large metal eyelets, boots to below the knee with a rolled edge, laced in front, three gold straps outside, thick sole with a heel. Parts Arm.*, Fore.*, Hand.*, Legs, Rings, Boot.*, Sole.*, LimbStuds."""
from nb import *
B = np.load(W / 'body.npz'); J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((W / 'body_joints.json').read_text()).items()}; co, F = B['v'], B['f']; lab = np.array(B['names'].tolist())[B['w'].argmax(1)]; arm = np.array([l.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')) for l in lab]); T_all, T_tor = Tree(co, F), Tree(co, F[~arm[F].all(1)]); T_arm = {s: Tree(co, F[(arm[F].any(1)) & (co[F].mean(1)[:, 0] * k > 0)]) for s, k in (('L', 1), ('R', -1))}; only = [a for a in sys.argv[1:] if a[0] != '-']
hi, lo = Cage(), Cage()
def stud(p, n, r, h=.62, m='stud', side=4):
    t, u, w = frame(n, [0, 0, 1] if abs(n[2]) < .9 else [0, 1, 0]); a = np.arange(14) / 14 * TAU; i = hi.grid([p + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r * s + t * k * r * h for s, k in ((1.06, -.5), (1.0, .10), (.90, .46), (.70, .76), (.38, .95))], m); hi.cap(i[-1], m, tip=p + t * r * h)
    a = np.arange(side) / side * TAU; i = lo.add(p + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r * 1.10 - t * .0010); lo.cap(np.arange(i, i + side), m, tip=p + t * r * h * 1.04)
def limb(tree, pts, ts, n, off, up, far=.14, cap=None):
    """Rings round a polyline of joints: ts counts joints (1.5 = halfway from the second to the third); t may differ round the ring (array). Returns rows, centres, tangents."""
    pts = np.asarray(pts, float); out, cs, tg = [], [], []; a = np.arange(n) / n * TAU
    def at(t):
        i = max(0, min(int(math.floor(t)), len(pts) - 2)); f = t - i; dj = unit(pts[i + 1] - pts[i])
        for j in range(1, len(pts) - 1): w = np.clip(1 - abs(t - j) / .25, 0, 1); dj = unit(dj * (1 - w) + unit(unit(pts[j + 1] - pts[j]) + unit(pts[j] - pts[j - 1])) * w)
        return pts[i] * (1 - f) + pts[i + 1] * f, frame(dj, up)
    for t in ts:
        tt = np.broadcast_to(np.asarray(t, float), n); r, C_, D_ = [], [], []
        for b, t_ in zip(a, tt): c, (t0, x, y) = at(float(t_)); d = x * math.cos(b) + y * math.sin(b); h = last(tree, c, d, far, .05); r.append(np.linalg.norm(h - c)); C_.append(c); D_.append(d)
        r = np.array(r); r = np.minimum(r, cap(float(tt.mean()))) if cap else r; r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4; o_ = off(float(tt.mean()), a) if callable(off) else off; out.append(np.array(C_) + np.array(D_) * (r + o_)[:, None]); c, (t0, _, _) = at(float(tt.mean())); cs.append(c); tg.append(t0)
    return np.array(out), np.array(cs), np.array(tg)
def along(v, cs, tg): L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cs, axis=0), axis=1))]; d = np.linalg.norm(v[:, None] - cs[None], axis=2); i = d.argmin(1); return L[i] + ((v - cs[i]) * tg[i]).sum(1), d.min(1), i
grain = lambda v, sd, a=1.: a * (.0005 * noise(v[:, 0] * 50 + v[:, 1] * 40, v[:, 2] * 55, sd, 7) + .00016 * noise(v[:, 0] * 240, v[:, 1] * 230 + v[:, 2] * 240, sd + 1, 8))
for s, k in (('L', 1), ('R', -1)):
    A = [J['upperarm01.' + s][0], J['lowerarm01.' + s][0], J['wrist.' + s][0]]; up = [0, -1, 0]; TA = T_arm[s]; N = 10; an = np.arange(N) / N * TAU; inn = k * np.sin(an); TX = unit(A[1] - A[0]); FX = unit(A[2] - A[1])
    WCAP = lambda t: float(np.interp(t, [0, .3, 1.3, 1.5, 1.7, 1.85, 1.95, 2.0], [.068, .066, .08, .052, .042, .038, .036, .0355]))
    # ---- the whole sleeve: cloth stands off, steel lies closer; each band is one winding with a round face
    ku = .82 if s == 'L' else 1.12; rw = [(.02, .0120 if s == 'R' else -.0150, 'mail'), (.16, .0045 if s == 'R' else -.0110, 'steel'), (.315, .0070 if s == 'R' else -.0030, 'dark')]
    def band(a, b, off=.0150): return [(a, .0070, 'cloth'), (a + .012, off, 'cloth'), (b - .012, off, 'dark')]
    rw += band(.330, .475); rw += [(.482, .0075, 'steel'), (.545, .0092, 'steel'), (.615, .0075, 'dark')]; rw += band(.625, .735) + band(.745, .855)
    rw += [(.865, .0070, 'steel'), (.93, .0095, 'steel'), (1.0, .0100, 'steel'), (1.075, .0090, 'steel'), (1.135, .0065, 'dark')]; rw += band(1.145, 1.245, .0145) + band(1.255, 1.355, .0140); rw += [(1.365, .0055, 'dark'), (1.50, .0030, None)]
    q, cs, tg = limb(TA, A, [r[0] + (.06 * ss(-.5, .7, inn) if r[0] < .2 else 0) for r in rw], N, lambda t, a, it=iter([r[1] for r in rw]): next(it), up, .10, WCAP); C = Cage(); c0 = q[0].mean(0); r0 = np.linalg.norm(q[0] - c0, axis=1).mean(); ball = [c0 + (q[0] - c0) * math.cos(f) * 1.04 * ku ** .5 - TX * r0 * ku * math.sin(f) for f in np.radians([68, 36])]      # the shoulder itself: a round cap of mail that fills the arm hole when the arm is lifted
    q = np.concatenate([np.array(ball), np.array(q)]); i = C.grid(q, 'cloth', mats=['mail', 'mail'] + [r[2] for r in rw[:-1]]); C.cap(i[0], 'mail', flip=True, tip=c0 - TX * r0 * ku)
    for j in range(len(rw) - 1):
        if rw[j][2] != rw[max(j - 1, 0)][2]: C.crease(i[j + 2], .55)
    np.save(W / 'arm_rows.npy', np.array([0., 0.] + [r[0] for r in rw] + [0.]))
    def sleeve(v, n, cs=cs, tg=tg, k=k, rw=rw):
        e = np.where(((v - A[1]) @ FX) > 0, 1 + ((v - A[1]) @ FX) / np.linalg.norm(A[2] - A[1]), ((v - A[0]) @ TX) / np.linalg.norm(A[1] - A[0])); g = np.arctan2((v - A[1]) @ np.cross(TX, [0, -1, 0]) * k, -(v - A[1])[:, 1]); cl = np.zeros(len(v))
        for a, b in ((.330, .475), (.625, .735), (.745, .855), (1.145, 1.245), (1.255, 1.355)): cl = np.maximum(cl, ss(a - .002, a + .012, e) * ss(b + .002, b - .012, e))
        fold = .0016 * np.sin(e * 95 + 1.6 * np.sin(g + 1.3) + 2.2 * np.sin(g * 2 + k)) + .0011 * noise(e * 55, g * 3.2, 71 + k, 7) + .0004 * noise(e * 260, g * 9, 73, 8); st = .0012 * np.exp(-((e - .545) / .012) ** 2) + .0016 * np.exp(-((np.abs(e - 1.0) - .062) / .008) ** 2) - .0012 * np.exp(-((np.abs(e - 1.0) - .046) / .005) ** 2)
        return v + n * (cl * fold + (1 - cl) * (st + grain(v, 81 + k)))[:, None]
    part('Arm.' + s, C, 3, sleeve, ref=A[1])
    # ---- couter: a small steel dome on the point of the elbow, about the joint itself
    e = unit(np.array([k * .62, .78, 0])); ax = unit(TX + FX); e = unit(e - ax * (e @ ax)); sd_ = np.cross(ax, e); c = A[1]; M = 8; az = np.arange(M) / M * TAU; hh = np.linalg.norm(last(TA, c, e, .12, .05) - c); dm = lambda r_, h_: c + np.outer(np.cos(az), ax) * r_ * .92 + np.outer(np.sin(az), sd_) * r_ + e * (hh + h_); C = Cage(); i = C.grid([dm(.018, .0215), dm(.032, .0140), dm(.0375, .0035), dm(.0390, -.0100)], 'steel', mats=['steel', 'steel', 'dark']); C.cap(i[0], 'steel', flip=True, tip=c + e * (hh + .0235)); C.crease(i[2], .6); part('Couter.' + s, C, 3, lambda v, n: v + n * grain(v, 91)[:, None], ref=A[1] - e * .05)
    # ---- forearm: black plate with a raised edge, a ridge outside, then the flared cuff of the gauntlet, which grows into the glove
    rw = [(1.395, .0050, 'dark'), (1.372, .0120, 'edge'), (1.390, .0150, 'edge'), (1.415, .0125, 'black'), (1.60, .0105, 'black'), (1.80, .0088, 'edge'), (1.815, .0118, 'edge'), (1.835, .0092, 'glove'), (1.93, .0075, 'glove'), (1.985, .0055, 'glove'), (2.015, .0010, None)]
    q, cs, tg = limb(TA, A, [r[0] for r in rw], N, lambda t, a, it=iter([r[1] for r in rw]): next(it), up, .085, WCAP); C = Cage(); i = C.grid(q, 'black', mats=[r[2] for r in rw[:-1]]); [C.crease(i[j], w_) for j, w_ in ((1, .6), (2, .4), (3, .5), (5, .5), (6, .3), (7, .5))]
    def fore(v, n, k=k):
        y = (v - A[1]) @ FX / np.linalg.norm(A[2] - A[1]); g = np.arctan2((v - A[2]) @ np.cross(FX, [0, -1, 0]) * k, -(v - A[2])[:, 1]); r_ = np.abs(np.angle(np.exp(1j * (g - 1.7)))); sm = np.abs(np.angle(np.exp(1j * (g + 1.5)))); m = ss(.43, .46, y) * ss(.80, .77, y)
        return v + n * (grain(v, 95 + k) + m * (.0020 * np.exp(-(r_ / .12) ** 2) - .0018 * np.exp(-(sm / .035) ** 2)) + .0014 * np.sin((y - .84) * 150 + 1.2 * np.sin(g)) * np.exp(-((y - .91) / .05) ** 2))[:, None]
    fp = part('Fore.' + s, C, 3, fore, ref=(A[1] + A[2] * 3) / 4)
    # ---- the hand in its glove
    keep = [f for f in F.tolist() if all(co[j][0] * k > .3 for j in f) and any(lab[j].startswith(('finger', 'metacarpal', 'wrist')) or lab[j].startswith('lowerarm02') and (co[j] - A[2]) @ FX > -.034 for j in f)]; us = sorted({j for f in keep for j in f}); ix = {a: b for b, a in enumerate(us)}; V0 = co[us]; F0 = np.array([[ix[j] for j in f] for f in keep]); K = {f: (J[f'finger{f}-1.' + s][0], J[f'finger{f}-2.' + s][0], J[f'finger{f}-3.' + s][0], J[f'finger{f}-3.' + s][1]) for f in range(1, 6)}
    pn = unit(np.cross(K[2][0] - A[2], K[5][0] - A[2])); pn = pn * np.sign(pn @ (K[1][3] - A[2])); back = -pn; fd = unit(np.mean([K[f][0] for f in range(2, 6)], 0) - A[2]); E_ = edges(F0); tip = np.max([ss(.016, .010, np.linalg.norm(V0 - K[f][3], axis=1)) for f in range(1, 6)], axis=0); V1 = lap(V0, E_, 6, .5, tip * .8) if tip.any() else V0      # no nails through the leather
    def glove(v, n):
        h = .0017 + .0006 * noise((v @ fd) * 90, (v @ back) * 70 + (v @ np.cross(fd, back)) * 60, 31) + .0003 * noise((v @ fd) * 300, (v @ back) * 280 + (v @ np.cross(fd, back)) * 290, 32, 8)
        for f in range(1, 6):
            for j in (1, 2): d = np.linalg.norm(v - K[f][j], axis=1); al = (v - K[f][j]) @ unit(K[f][j + 1] - K[f][j - 1]); h += -.0008 * np.exp(-(al / .0013) ** 2) * (d < .014) - .0005 * np.exp(-((np.abs(al) - .0045) / .0012) ** 2) * (d < .014)
        for f in (2, 3, 4): a_, b_ = A[2] + (K[f][0] - A[2]) * .45 + back * .012, K[f][0] * .97 + A[2] * .03 + back * .013; t = np.clip((v - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); d = np.linalg.norm(v - a_ - np.outer(t, b_ - a_), axis=1); h += .0012 * np.exp(-(d / .0016) ** 2) * ((n @ back) > .2)
        return v + n * (h + .0014 * np.sin(((v - A[2]) @ fd) * 420) * np.exp(-((((v - A[2]) @ fd) + .004) / .016) ** 2))[:, None]
    C = Cage(); C.add(V1); C.face(F0, 'glove'); p = part('Hand.' + s, C, 2, glove, ref=V1.mean(0), save=False)
    def dens(v): d = np.full(len(v), .15); ds = [np.exp(-(np.linalg.norm(v - K[f][j], axis=1) / .010) ** 2) for f in range(1, 6) for j in (1, 2)]; return np.clip(d + .55 * np.max(ds, axis=0) + .5 * np.exp(-(np.linalg.norm(v - K[1][0], axis=1) / .016) ** 2), 0, 1)
    u_, t_, sr = thin(p.lv, p.lf, 540, dens); p.lv, p.lf, p.lm = p.lv[u_], pad([tuple(x) for x in t_]), np.full(len(t_), 'glove'); np.savez(W / f'hand_{s}.npz', body=np.array(us)[u_], high=np.array(us)); p.save(); print('hand', s, 'game', len(t_)); ht = p.tree()
    for f in (2, 3, 4, 5):
        for t in (.88,): c_ = A[2] + (K[f][0] - A[2]) * t; h = ht.cast(c_ + back * .06, -back, .08); h and hi.cap(hi.add([h[0] + (np.cos(x) * fd + np.sin(x) * np.cross(fd, back)) * .0052 - back * .0006 for x in np.arange(10) / 10 * TAU]) + np.arange(10), 'steel', tip=h[0] + back * .0036, flip=np.cross(fd, np.cross(fd, back)) @ back < 0)
# ==== legs in one piece: hips under the girdle, a saddle between the legs, tight leather down into the boots
H, KN, AN = ({s: J[n + s][0] for s in 'LR'} for n in ('upperleg01.', 'lowerleg01.', 'foot.')); M = 24; th = np.arange(M) / M * TAU; D = np.c_[np.sin(th), -np.cos(th), 0 * th]; C = Cage(); rows = []; ZC = .806
for z, off in ((.948, .0004), (.930, .0016), (.895, .0045), (.850, .0055)):
    o = np.array([0, -.030, z]); r = np.array([np.linalg.norm(last(T_tor, o, d, .3, .12) - o) for d in D]); r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4; rows.append(o + D * (r + off)[:, None])
rows[3][0, 1] += .006; i = C.grid(rows, 'pants'); fm, bm = rows[3][0], rows[3][M // 2]; cr_ = C.add([[0, fm[1] + .018, .822], [0, -.030, ZC - .008], [0, bm[1] - .020, .826]])      # three points along the crotch
legs = {}
for s, k in (('L', 1), ('R', -1)):
    lp = [int(i[3][(k * j) % M]) for j in range(M // 2 + 1)] + [cr_ + 2, cr_ + 1, cr_]; n_ = len(lp); LG = [H[s], KN[s], AN[s] + [0, .006, 0]]; zt = lambda z: (H[s][2] - z) / (H[s][2] - KN[s][2]) if z > KN[s][2] else 1 + (KN[s][2] - z) / (KN[s][2] - AN[s][2])
    Z = [.770, .715, .655, .600, .555, .520, .490, .455, .415, .395]; oo = [.0050, .0060, .0060, .0062, .0065, .0055, .0055, .0050, .0050, .0020]
    up = [0, -1, 0]; q, cs, tg = limb(T_tor, LG, [zt(z) for z in Z], n_, lambda t, a, it=iter(oo): float(next(it)), up, .15, lambda t: .112 if t < .3 else .2)      # columns: front, outside (his left: +), behind, inside
    top = np.array([C.v[x] for x in lp]); c0 = top.mean(0); 
    if k < 0: q = q[:, np.r_[0, np.arange(n_ - 1, 0, -1)]]
    # the loop above has 13 columns round the outside and 3 along the crotch: turn the rings below so the columns follow it
    out = []
    for r, c_ in zip(q, cs):
        ang = np.unwrap(np.arctan2((top - c0)[:, 0] * k, -(top - c0)[:, 1])); a_ = np.unwrap(np.arctan2((r - c_)[:, 0] * k, -(r - c_)[:, 1])); f_ = np.clip((.80 - c_[2]) / .22, 0, 1); want = ang * (1 - f_) + (ang[0] * (1 - f_) + np.arange(n_) / n_ * TAU) * f_; o_ = np.argsort(a_ % TAU); out.append(np.array([[np.interp(w_ % TAU, a_[o_] % TAU, r[o_, x], period=TAU) for x in range(3)] for w_ in want]))
    for r in out[:2]: r[:, 0] = np.where(r[:, 0] * k < .004, k * .004, r[:, 0])
    j = C.grid(out, 'pants', flip=k < 0); C.strip(lp, j[0], 'pants', flip=k < 0); legs[s] = (LG, cs)
BASE = []
def leather(v, n):
    BASE[:] = [v.copy(), n.copy()]
    h = np.zeros(len(v)); z = v[:, 2]
    for s, k in (('L', 1), ('R', -1)):
        cs = legs[s][1]; m = (v[:, 0] * k > 0) * ss(.835, .80, z); ax_ = np.c_[np.interp(z, cs[::-1, 2], cs[::-1, 0]), np.interp(z, cs[::-1, 2], cs[::-1, 1])]; g = np.arctan2((v[:, 0] - ax_[:, 0]) * k, -(v[:, 1] - ax_[:, 1]))
        w_ = np.zeros(len(v))                              # bands of leather wound round the thigh, each a little over the next, slanting one way and then the other
        for i in range(8):
            c_ = .778 - .0355 * i + (-1) ** i * .0150 * np.sin(g + .5 + .35 * i) + .003 * np.sin(2 * g + i); u = (z - c_) / .0215; e_ = ss(0, 1, (1 - np.abs(u)) * .0215 / .0022); w_ = np.maximum(w_, e_ * (.0040 + .0014 * (i % 2) - .0016 * u + .0012 * np.exp(-((np.abs(u) - .82) / .10) ** 2) - .0005 * np.exp(-((np.abs(u) - .62) / .05) ** 2) + .0003 * np.sin(u * 7 + 2 * np.sin(3 * g + i)) + .0004 * noise(g * 6, u * 1.5, 120 + i + k, 6)))      # thicker at the lower edge, both edges turned in and sewn
        h += m * w_ + m * ss(.52, .49, z) * ss(.43, .47, z) * .0020 * np.sin(z * 230 + 2.2 * np.cos(g))      # wrinkles at the knee
    hip = ss(.80, .84, z); h += hip * (.0020 * noise(v[:, 0] * 30, z * 60 - np.abs(v[:, 0]) * 40, 111, 8) - .0018 * np.exp(-(v[:, 0] / .0018) ** 2) * (v[:, 1] < -.03)); return v + n * (h + .00018 * noise(v[:, 0] * 250 + v[:, 1] * 230, z * 260, 113, 8))[:, None]
lp_ = part('Legs', C, 5, leather, ref=[0, -.03, .90], orient=True, save=False); z_ = lp_.lv[:, 2]; m_ = len(lp_.lv); lp_.lv = BASE[0][:m_] + BASE[1][:m_] * (.0040 * ss(.835, .80, z_) * ss(.50, .53, z_))[:, None]; [x.__isub__(np.r_['1', x[:, :2] - [0, -.03], 0 * x[:, :1]] * (.055 * ss(.872, .905, x[:, 2]))[:, None]) for x in (lp_.v, lp_.lv)]; lp_.save(); LT = lp_.tree()      # the game mesh goes evenly through the bands
RH, RL = Cage(), Cage(); KEEP_ = []
for s, k in (('L', 1), ('R', -1)):
    LG, cs = legs[s]
    for z0, dz in ((.738, .010), (.628, .004)):
        for g in (18, 92, -62):                            # front, outside, inside (front)
            a = math.radians(g); z = z0 + dz * math.cos(a) - (.018 if g < 0 else 0); c = np.array([np.interp(z, cs[::-1, 2], cs[::-1, 0]), np.interp(z, cs[::-1, 2], cs[::-1, 1]), z]); d = np.array([k * math.sin(a), -math.cos(a), 0]); h = LT.cast(c + d * .16, -d, .16)
            if not h or (h[0] - c) @ d < .02: print('ring lost', s, g); continue
            n = unit((h[1] if h[1] @ d > 0 else -h[1]) + d * 1.2); t, u, w = frame(n, [0, 0, 1]); p = h[0] + n * .0044; KEEP_.append((s, *p, *n))
            for G, m_ in ((RH, 24), (RL, 8)):
                if G is RL and g != 92: continue            # in the mesh only the ones that break the outline, the others in the bake
                b = np.arange(m_) / m_ * TAU; ci = lambda r, y: p + (np.outer(np.cos(b), u) + np.outer(np.sin(b), w)) * r + n * y
                i = G.grid([ci(.0172, -.0070), ci(.0170, .0006), ci(.0148, .0018), ci(.0126, .0008), ci(.0122, -.0014)] if m_ == 24 else [ci(.0180, -.0085), ci(.0172, .0018), ci(.0122, .0004)], 'ring'); G.cap(i[-1], 'dark')
def outward(G):                                            # every ring faces away from its leg
    v = np.array(G.v); f = pad(G.f); q = np.where(f < 0, f[:, :1], f); c = v[q].mean(1); no = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); best = np.array([min(KEEP_, key=lambda r: np.linalg.norm(np.array(r[1:4]) - x))[4:] for x in c]); s_ = (no * best).sum(1); cap = np.array(G.m) == 'dark'; return flip(f) if s_[cap].sum() < 0 else f
Part('Rings', RH.v, outward(RH), RH.m, RL.v, outward(RL), RL.m).save(); print('rings game', int((pad(RL.f)[:, 3] >= 0).sum() + len(RL.f)), len(KEEP_))
for s, k in (('L', 1), ('R', -1)):
    HH, KN_, AN_ = H[s], KN[s], AN[s]; LG = [HH, KN_, AN_ + [0, .006, 0]]; zt = lambda z: (HH[2] - z) / (HH[2] - KN_[2]) if z > KN_[2] else 1 + (KN_[2] - z) / (KN_[2] - AN_[2]); H_, AN_, KN_ = HH, AN_, KN_
    # ---- boot: shaft with a rolled edge and shoe in one skin
    zq = np.linspace(0, 1, 2001); lower = lambda z: z - .0115 * ss(.215, .115, z); higher = lambda z: np.interp(z, lower(zq), zq)
    N = 12; an = np.arange(N) / N * TAU; Zs = [.400, .425, .431, .420, .402, .396, .330, .250, .190, .140]; TW = [.0060, .0120, .0190, .0225, .0190, .0125, .0105, .0095, .0090, .0085]; ms = ['dark', 'cuff', 'cuff', 'cuff', 'cuff'] + ['boot'] * 20; q, cs, tg = limb(T_tor, LG, [zt(z) for z in Zs], N, lambda t, a, it=iter(TW): float(next(it)), [0, -1, 0], .13); slope = (.012 * np.maximum(0, np.cos(an)) - .006 * np.maximum(0, -np.cos(an))); q[:6, :, 2] += slope; q[6, :, 2] += slope * .4
    yaw = k * .06; fw = np.array([math.sin(yaw), -math.cos(yaw), 0]); sw = np.array([math.cos(yaw), math.sin(yaw), 0]); o0 = np.array([AN_[0], AN_[1], 0])
    SEC = [((.050, .127), (-.055, .126), .0425, 0), ((.060, .110), (-.062, .092), .0405, 0), ((.075, .096), (-.068, .058), .0400, 0), ((.094, .085), (-.062, .030), .0395, 0), ((.114, .075), (.008, .028), .0430, .002), ((.142, .064), (.078, .019), .0490, .006), ((.172, .059), (.138, .016), .0480, .006), ((.199, .053), (.182, .017), .0390, .002), ((.215, .043), (.209, .020), .0235, -.003)]; sh = []
    for (tf, tz), (bf, bz), w_, sx in SEC: tf, bf = (x if x < .08 else .08 + (x - .08) * .90 for x in (tf, bf)); T_, B_ = o0 + fw * tf + [0, 0, tz], o0 + fw * bf + [0, 0, bz]; pw = lambda x: np.sign(x) * np.abs(x) ** .86; sh.append((T_ + B_) / 2 + sw * sx * k + np.outer(pw(np.cos(an)), (T_ - B_) / 2) + np.outer(-pw(np.sin(an)), sw) * w_)
    rows = np.vstack([q, np.array(sh)]); d0, d1 = q[-1] - q[-1].mean(0), sh[0] - sh[0].mean(0); print(s, 'columns agree', round(float((unit(d0) * unit(d1)).sum(1).min()), 2)); rows[:, :, 2] = lower(rows[:, :, 2]); C = Cage(); i = C.grid(rows, 'boot', mats=ms[:len(rows) - 1]); C.cap(i[-1], 'boot'); C.crease(i[1], .4); C.crease(i[5], .6)
    def hide(v, n, o0=o0, fw=fw, sw=sw, k=k, KN_=KN_, AN_=AN_):
        z_ = higher(v[:, 2]); t = np.clip((z_ - AN_[2]) / (KN_[2] - AN_[2]), 0, 1)[:, None]; ax_ = o0 * [1, 1, 0] + (KN_ * [1, 1, 0] - o0 * [1, 1, 0]) * t; w = (v - ax_) * [1, 1, 0]; g = np.arctan2(w @ sw * k, w @ fw); shaft = ss(.118, .128, z_) * ss(.402, .392, z_); fo, la = (v - o0) @ fw, (v - o0) @ sw
        h = shaft * (.0020 * np.sin((z_ - .118) * 210 + 1.3 * np.sin(g + .6) + .8 * np.sin(2 * g)) * np.exp(-((z_ - .165) / .035) ** 2) * (.6 + .4 * np.cos(g + .8)) + .0014 * noise(z_ * 30, g * 1.9, 161 + k)) + .0004 * noise(z_ * 160, g * 14, 163, 8)
        x = g * .055; fr_ = np.abs(x) < .020; h += shaft * (fr_ * (-.0022 * ss(.0085, .0070, np.abs(x))) + .0014 * np.exp(-((np.abs(x) - .0100) / .0022) ** 2)); q = (z_ / .0200) % 2; l_ = np.minimum(np.abs(x / .0105 - (q - 1)), np.abs(x / .0105 + (q - 1))); h += shaft * ss(.0120, .0105, np.abs(x)) * .0030 * np.exp(-(l_ / .20) ** 2)      # laces crossing in the open front
        se = np.abs(np.angle(np.exp(1j * (g - math.pi)))); h += shaft * (.0014 * np.exp(-((se - .085) / .040) ** 2) - .0018 * np.exp(-(se / .022) ** 2))
        for zb in (.352, .290, .228): h += .0026 * ss(.0100, .0080, np.abs(z_ - zb + .004 * np.sin(g))) * ss(.55, .72, g) * ss(2.75, 2.55, g) * shaft      # the three straps outside
        h += (z_ < .118) * (fo < .035) * (-.0014 * np.exp(-((fo - .012 + .25 * (z_ - .06)) / .0014) ** 2) + .0010 * ss(.012, .004, fo)) * (np.abs(la) > .018) + (z_ < .118) * (.0012 * np.sin(fo * 230 + 14 * la + 1.2 * np.sin(la * 60)) * np.exp(-((fo - .135) / .022) ** 2) * ss(.030, .046, z_)); return v + n * h[:, None]
    bo = part('Boot.' + s, C, 4, hide, ref=None); bt = bo.tree()
    for zb in (.352, .290, .228):                          # gold buckles on the outer straps
        for g_, wd in ((1.35, .0215),):
            zz = zb - .004 * math.sin(g_); ax_ = o0 * [1, 1, 0] + (KN_ * [1, 1, 0] - o0 * [1, 1, 0]) * np.clip((zz - AN_[2]) / (KN_[2] - AN_[2]), 0, 1) + [0, 0, float(lower(zz))]; d = fw * math.cos(g_) + sw * k * math.sin(g_); h = bt.cast(ax_ + d * .16, -d, .16); n = unit((h[1] if h[1] @ d > 0 else -h[1]) + d); t, u, w = frame(n, [0, 0, 1]); p = h[0]
            sq = lambda a, b, y: [p + w * a * x_ + u * b * y_ + n * y for x_, y_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for G in (hi, lo):
                i = G.grid([sq(wd, .0105, -.004), sq(wd, .0105, .0040), sq(wd * .78, .0068, .0046), sq(wd * .74, .0062, .0010)] if G is hi else [sq(wd * 1.04, .0110, -.0065), sq(wd * .88, .0088, .0050)], 'stud'); G.face([tuple(i[-1])], 'strap' if G is hi else 'stud')
                nn = np.cross(G.v[i[-1][1]] - G.v[i[-1][0]], G.v[i[-1][2]] - G.v[i[-1][0]]) @ n; cnt = (4 * (len(i) - 1)) + 1
                if nn < 0: G.f[-cnt:] = [f_[::-1] for f_ in G.f[-cnt:]]
    # ---- sole: the shoe's own outline, 2.5 mm wider, thin; arch free, low heel with a straight breast
    ZT = lambda f: np.interp(f, [-.070, -.02, .03, .080, .16, .22], [.0180, .0178, .0160, .0115, .0105, .0135]); fv = bo.v[bo.v[:, 2] < .10]; fv = fv[fv[:, 2] < ZT((fv - o0) @ fw) + .009]; pq = sorted({(round(float((x - o0) @ fw), 4), round(float((x - o0) @ sw), 4)) for x in fv})
    def half_(p_):
        o_ = []
        for x in p_:
            while len(o_) > 1 and (o_[-1][0] - o_[-2][0]) * (x[1] - o_[-2][1]) - (o_[-1][1] - o_[-2][1]) * (x[0] - o_[-2][0]) <= 0: o_.pop()
            o_.append(x)
        return np.array(o_)
    l0, h0 = half_(pq), half_(pq[::-1])[::-1]; f0, f1 = pq[0][0] - .0025, pq[-1][0] + .0030; ST = np.array([f1, f1 - .010, f1 - .030, .150, .112, .070, .034, .0135, .0095, -.022, f0 + .012, f0]); arch = lambda f: 1 - .10 * np.exp(-((f - .045) / .035) ** 2); wid = lambda f, L: np.interp(np.clip(f, pq[0][0] + .001, pq[-1][0] - .001), L[:, 0], L[:, 1])
    e_ = np.where((ST > f1 - .001) | (ST < f0 + .001), .45, np.where((ST > f1 - .011) | (ST < f0 + .013), .88, 1.)); a_, b_ = (wid(ST, l0) - .0025) * e_ * arch(ST), (wid(ST, h0) + .0025) * e_ * arch(ST); n_ = len(ST); zt_ = ZT(ST); zb_ = np.where(ST < .011, 0., np.interp(ST, [.0135, .034, .070, .095, .19, .222], [.0095, .0085, .0040, .0008, .0, .0035]))
    mk = lambda A_, B_, z_, g_=1., q_=1.: np.array([o0 * [1, 1, 0] + fw * ((f - .07) * q_ + .07) + sw * l * g_ + [0, 0, z] for f, l, z in list(zip(ST, A_, z_)) + list(zip(ST[::-1], B_[::-1], z_[::-1]))]); C = Cage()
    i = C.grid([mk(a_ * .86, b_ * .86, zt_ + .0040, 1., .955), mk(a_, b_, zt_ + .0014, 1.), mk(a_, b_, zt_, 1.) * [1, 1, 0] + [0, 0, 1] * np.r_[zb_ + .0012, zb_[::-1] + .0012][:, None], mk(a_, b_, zb_, .97)], 'sole'); L_ = 2 * n_; C.face([(int(i[-1][q_]), int(i[-1][q_ + 1]), int(i[-1][L_ - 2 - q_]), int(i[-1][L_ - 1 - q_])) for q_ in range(n_ - 1)], 'sole'); [C.crease(i[r], .9) for r in (1, 2, 3)]
    for q_ in (7, 8): C.cr.update({(min(x, y), max(x, y)): 1. for x, y in ((int(i[2][q_]), int(i[3][q_])), (int(i[2][L_ - 1 - q_]), int(i[3][L_ - 1 - q_])), (int(i[3][q_]), int(i[3][L_ - 1 - q_])))})
    part('Sole.' + s, C, 2, ref=o0 * [1, 1, 0] + fw * .06 + [0, 0, .012])
f_ = pad(lo.f); Part('LimbStuds', hi.v, pad(hi.f), hi.m, lo.v, f_, lo.m).save(); print('limb studs game', int((f_[:, 3] >= 0).sum() + len(f_)))
if '--pic' in sys.argv:
    import shot; n = [f.stem for f in sorted((W / 'parts').glob('*.npz'))]
    for l in (0, 1): shot.save(shot.hcat([shot.small(shot.view(shot.parts(n, l), shot.DIR[d], box=(-.55, .55, -.02, 1.66) if d in ('front', 'back') else (-.4, .4, -.02, 1.66), h=2200)) for d in ('front', 'qr', 'left', 'back')]), W / f'tmp/all{l}.png')
