"""Step 1g: arms and legs. Arm: dark shirt at the armpit and the elbow, olive upper-arm tube with a copper edge and steel below it, elbow disc with copper ring and five spikes (round about the elbow joint), steel forearm,
studded gauntlet with a black edge, gloved hand. Leg: trousers with folds, fur cuff with a wavy edge, wrinkled boot, row of brass studs at the ankle, thin sole with a low heel."""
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
for s, k in (('L', 1), ('R', -1)):
    A = [J['upperarm01.' + s][0], J['lowerarm01.' + s][0], J['wrist.' + s][0]]; up = [0, -1, 0]; TA = T_arm[s]; N = 14; an = np.arange(N) / N * TAU; inn = k * np.sin(an)      # +1 on the side of the body
    TX = unit(A[1] - A[0]); FX = unit(A[2] - A[1]); hurt = lambda v, sd: .0005 * noise(v[:, 0] * 70 + v[:, 1] * 50, v[:, 2] * 70, sd, 8) + .00018 * noise(v[:, 0] * 260, v[:, 1] * 250 + v[:, 2] * 240, sd + 1, 8)
    WCAP = lambda t: float(np.interp(t, [1.3, 1.5, 1.7, 1.85, 1.95, 2.0], [.08, .052, .042, .038, .036, .0355]))
    # ---- shirt at the shoulder: from inside the armhole over the armpit into the tube
    rows = []
    for x, z, off, cp in ((.118, 1.245, .0030, .150), (.146, 1.262, .0050, .108)):
        c = np.array([k * x, A[0][1] + .002, z]); t0, x0, y0 = frame([k, 0, -.35], up); r = np.array([min(np.linalg.norm(last(T_all, c, x0 * math.cos(b) + y0 * math.sin(b), .16, .07) - c), cp) for b in an]); r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4; rows.append(c + (np.outer(np.cos(an), x0) + np.outer(np.sin(an), y0)) * (r + off)[:, None])
    q, cs, tg = limb(TA, A, [.14, .30, .46], N, lambda t, a: .0050, up, .10, lambda t: .066); q[0] = q[0] * .75 + rows[1] * .25 + np.outer(np.maximum(0, inn), [0, 0, -.006]); C = Cage(); C.grid(np.vstack([np.array(rows), q]), 'shirt')
    def crush(v, n): x = np.abs(v[:, 0]); a = np.arctan2(v[:, 2] - 1.25, v[:, 1] + .02); return v + n * (.0022 * np.sin(x * 330 + 2 * np.sin(2 * a + 1)) + .0012 * noise(x * 60, a * 3, 11 + k, 7))[:, None]
    part('Shirt.' + s, C, 2, crush, ref=[k * .17, A[0][1], 1.27])
    # ---- shirt at the elbow: pushed together in the crook
    q, cs, tg = limb(TA, A, [.85, .96, 1.04, 1.15], N, lambda t, a: .0045 + (.0030 if abs(t - 1) < .05 else 0) * (a * 0 + 1), up, .085); C = Cage(); C.grid(q, 'shirt')
    def crook(v, n, cs=cs, tg=tg): x, d, i = along(v, cs, tg); f = ss(-.4, .8, (n * [0, -1, 0]).sum(1)); return v + n * (.0026 * np.sin(x * 420 + 3 * f) * (.35 + .65 * f) + .0010 * noise(x * 60, v[:, 1] * 60, 13 + k, 6))[:, None]
    part('Crook.' + s, C, 2, crook, ref=A[1])
    # ---- upper arm: olive tube, copper edge, steel tube under it
    t0 = .10 + .24 * ss(-.5, .7, inn); rw = [(t0, .0110, 'plate'), (.560, .0135, 'copper'), (.565, .0170, 'copper'), (.600, .0170, 'copper'), (.609, .0088, 'steel'), (.74, .0085, 'steel'), (.905, .0100, 'steel'), (.915, .0085, 'dark'), (.890, .0045, None)]
    q, cs, tg = limb(TA, A, [r[0] if np.ndim(r[0]) else r[0] + (.03 * (inn < -.3) if r[0] > .5 and r[0] < .62 else 0) for r in rw], N, lambda t, a, it=iter([r[1] for r in rw]): next(it), up, .085, lambda t: .064); C = Cage(); i = C.grid(q, 'steel', mats=[r[2] for r in rw[:-1]]); [C.crease(i[j], w_) for j, w_ in ((1, .7), (2, .5), (3, .5), (4, .8), (6, .5), (7, .7))]
    def upper(v, n, cs=cs, tg=tg, k=k):
        x, d, i = along(v, cs, tg); e = ((v - A[0]) @ TX) / np.linalg.norm(A[1] - A[0]); g = np.arctan2((v - A[0]) @ np.cross(TX, [0, -1, 0]) * k, -(v - A[0])[:, 1]); h = hurt(v, 101 + k); h += (e < .54) * (.0011 * np.exp(-((e - .31) / .010) ** 2) - .0008 * np.exp(-((e - .335) / .006) ** 2)); h += (e > .64) * (.0012 * np.exp(-((np.abs(e - .80)) / .008) ** 2)); sm = np.abs(np.angle(np.exp(1j * (g - 2.2)))); h += (e < .54) * (.0012 * ss(.16, .12, sm) - .0014 * np.exp(-((sm - .15) / .02) ** 2)); return v + n * h[:, None]
    up_ = part('UpperArm.' + s, C, 3, upper, ref=(A[0] + A[1]) / 2)
    ut = up_.tree()
    # ---- elbow disc: a dome round the joint itself, so it turns in place
    e = unit(np.array([k * .62, .78, 0])); ax = unit(TX + FX); e = unit(e - ax * (e @ ax)); sd_ = np.cross(ax, e); c = A[1] + e * .002; M = 10; az = np.arange(M) / M * TAU; R_ = (.0585, .0560, .0610)
    dome = lambda f, g=0.: c + (np.outer(np.cos(az), ax) * R_[0] + np.outer(np.sin(az), sd_) * R_[1]) * math.sin(math.radians(f)) * (1 + g) + e * R_[2] * math.cos(math.radians(f)) * (1 + g)
    C = Cage(); i = C.grid([dome(16), dome(38), dome(58), dome(60, .085), dome(72, .095), c + (dome(77) - c - e * R_[2] * math.cos(math.radians(77))) * .68 + e * R_[2] * .20], 'plate', mats=['plate', 'plate', 'copper', 'copper', 'copper']); C.cap(i[0], 'plate', flip=True, tip=c + e * R_[2]); [C.crease(i[j], w_) for j, w_ in ((2, .8), (3, .5), (4, .5))]; el = part('Elbow.' + s, C, 3, lambda v, n: v + n * hurt(v, 111 + k)[:, None], ref=A[1]); et = el.tree()
    C = Cage()
    for f, g, L_, r in ((4, 0, .046, .0098), (36, 20, .038, .0088), (37, 95, .036, .0084), (37, 200, .038, .0088), (36, 275, .036, .0084)):
        f, g = math.radians(f), math.radians(g); d = unit((ax * math.cos(g) + sd_ * math.sin(g)) * math.sin(f) + e * math.cos(f)); b_ = et.cast(c + d * .2, -d, .2)[0] - d * .003; bend = -ax * .55 + d * .1; path = [b_, b_ + d * L_ * .42, b_ + d * L_ * .80 + bend * L_ * .20]; tip = b_ + d * L_ * 1.02 + bend * L_ * .50; a5 = np.arange(4) / 4 * TAU; rr = []
        for j, q_ in enumerate(path): t_ = unit((path + [tip])[j + 1] - path[max(j - 1, 0)]); _, u, w = frame(t_, sd_); rr.append(q_ + (np.outer(np.cos(a5), u) + np.outer(np.sin(a5), w)) * r * (1.12, .80, .44)[j])
        i = C.grid(rr, 'copper'); C.cap(i[-1], 'copper', tip=tip)
    sp = part('Spikes.' + s, C, 3, orient=False)
    cv = np.array(C.v); 
    if ((normals(cv, C.f)[:4] * (cv[:4] - cv[:4].mean(0))).sum(1)).mean() < 0: sp.f, sp.lf = flip(sp.f), flip(sp.lf); sp.save()
    # ---- forearm: steel
    rw = [(1.120, .0040, 'dark'), (1.100, .0085, 'steel'), (1.110, .0112, 'steel'), (1.30, .0085, 'steel'), (1.50, .0060, None)]; q, cs, tg = limb(TA, A, [r[0] for r in rw], N, lambda t, a, it=iter([r[1] for r in rw]): next(it), up, .085, WCAP); C = Cage(); i = C.grid(q, 'steel', mats=[r[2] for r in rw[:-1]]); C.crease(i[1], .7); C.crease(i[2], .6)
    def fore(v, n, cs=cs, tg=tg): x, d, i = along(v, cs, tg); return v + n * (hurt(v, 121 + k) + .0010 * np.exp(-((x - .020) / .0020) ** 2) + .0010 * np.exp(-((x - .055) / .0016) ** 2))[:, None]
    part('Forearm.' + s, C, 3, fore, ref=(A[1] + A[2]) / 2)
    # ---- gauntlet: long studded cuff with a black edge, grows into the glove
    ov = lambda t, a: float(np.interp(t, [1.42, 1.5, 1.6, 1.75, 1.9, 1.99], [.0185, .0150, .0115, .0088, .0068, .0056]))
    ts = [1.985, 1.86, 1.70, 1.525, 1.518, 1.455]; ad = [0, 0, 0, 0, .0030, .0032]; q, cs, tg = limb(TA, A, ts, N, lambda t, a, it=iter(ad): ov(t, a) + next(it), up, .085, WCAP); q = np.vstack([(cs[0] + (q[0] - cs[0]) * .80 + tg[0] * .004)[None], q, (cs[-1] + (q[-1] - cs[-1]) * .64 + tg[-1] * .020)[None]]); C = Cage(); i = C.grid(q, 'glove', mats=['glove'] * 4 + ['strap'] * 2 + ['dark']); [C.crease(i[j], w_) for j, w_ in ((1, .4), (4, .8), (5, .6), (6, .7))]
    def cuff(v, n, cs=cs[::-1], tg=-tg[::-1]):
        x, d, i = along(v, cs, tg); g = np.arctan2((v - A[2]) @ np.cross(FX, [0, -1, 0]) * k, -(v - A[2])[:, 1]); sm = np.abs(np.angle(np.exp(1j * (g - 1.7)))); h = .0011 * noise(x * 40, g * 2, 131 + k) + .0005 * noise(v[:, 0] * 190 + v[:, 1] * 150, v[:, 2] * 200, 133, 9) + .0016 * np.sin(x * 330 + 2 * np.sin(g)) * np.exp(-((x + .118) / .022) ** 2) * 0 + (-.0014 * np.exp(-(sm / .045) ** 2) + .0010 * np.exp(-((sm - .12) / .05) ** 2)); y = (v - A[2]) @ FX; h += .0021 * np.sin(y * 380 + 2 * np.sin(g)) * np.exp(-((y + .022) / .020) ** 2); return v + n * (h * (d > .028))[:, None]
    cf = part('Cuff.' + s, C, 3, cuff, ref=(A[1] + A[2] * 3) / 4); ct = cf.tree()
    for t_, m_, a0 in ((1.60, 6, 0), (1.72, 6, .5), (1.84, 5, 0)):
        c_ = A[1] + (A[2] - A[1]) * (t_ - 1); _, x0, y0 = frame(FX, up)
        for j in range(m_):
            b = (j + a0) / m_ * TAU; d = x0 * math.cos(b) + y0 * math.sin(b); h = ct.cast(c_ + d * .2, -d, .2); h and stud(h[0], h[1] if h[1] @ d > 0 else -h[1], .0058)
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
    u_, t_, sr = thin(p.lv, p.lf, 520, dens); p.lv, p.lf, p.lm = p.lv[u_], pad([tuple(x) for x in t_]), np.full(len(t_), 'glove'); np.savez(W / f'hand_{s}.npz', body=np.array(us)[u_], high=np.array(us)); p.save(); print('hand', s, 'game', len(t_)); ht = p.tree()
    for f, t in ((2, .82), (3, .86), (4, .84), (5, .78)): c_ = A[2] + (K[f][0] - A[2]) * t; h = ht.cast(c_ + back * .06, -back, .08); h and f in (3, 4) and stud(h[0], back, .0052)
    # ==== leg
    H, KN, AN = J['upperleg01.' + s][0], J['lowerleg01.' + s][0], J['foot.' + s][0]; LG = [H, KN, AN + [0, .006, 0]]; zt = lambda z: (H[2] - z) / (H[2] - KN[2]) if z > KN[2] else 1 + (KN[2] - z) / (KN[2] - AN[2])
    # ---- trousers: close, straight, a little fuller at the thigh; the ends go into the fur cuff
    Z = [.872, .815, .755, .695, .635, .580, .530, .490, .450, .412, .382]; tw = [0, 0, .001, -.001, .001, .0005, .0025, -.0010, .0020, .0040, -.0020]; oo = [.0050, .0050, .0050, .0060, .0072, .0080, .0085, .0085, .0095, .0095, .0060]
    q, cs, tg = limb(T_tor, LG, [zt(z) for z in Z], N, lambda t, a, it=iter(np.add(tw, oo)): float(next(it)), up, .15, lambda t: .110 if t < .3 else .2)
    for r_ in range(2): q[r_][:, 0] = np.where(q[r_][:, 0] * k < -.010, -k * .010, q[r_][:, 0])      # both legs meet a little past the middle
    C = Cage(); C.grid(q, 'pants'); kn = KN[2]
    def folds(v, n, cs=cs, k=k):
        z = v[:, 2]; ax_ = np.c_[np.interp(z, cs[::-1, 2], cs[::-1, 0]), np.interp(z, cs[::-1, 2], cs[::-1, 1])]; g = np.arctan2((v[:, 0] - ax_[:, 0]) * k, -(v[:, 1] - ax_[:, 1])); h = np.zeros(len(v))      # 0 = front, pi/2 = outside
        def fold(g0, z0, g1, z1, amp, w): p_ = np.array([g1 - g0, (z1 - z0) / .075]); l = np.hypot(*p_); d_ = p_ / l; a_ = np.angle(np.exp(1j * (g - g0 - p_[0] / 2))) + p_[0] / 2; b_ = (z - z0) / .075; u = (a_ * d_[0] + b_ * d_[1]) / l; e = (a_ * d_[1] - b_ * d_[0]) - .10 * np.sin(np.clip(u, 0, 1) * math.pi); ww = w / .075; return amp * ss(-.05, .25, u) * ss(1.05, .55, u) * (np.exp(-(e / ww) ** 2) - .5 * np.exp(-((e - 1.8 * ww) / (1.1 * ww)) ** 2))
        for f in ((-1.1, .735, .9, .690, .0040, .010), (1.6, .700, .2, .640, .0036, .009), (-2.2, .690, -1.0, .610, .0036, .009), (2.6, .650, 1.4, .585, .0034, .009), (-.8, .600, .7, .565, .0034, .008), (2.2, .545, 3.6, .525, .0046, .008), (2.0, .515, 3.4, .490, .0052, .008), (2.3, .480, 3.9, .462, .0046, .008), (1.9, .512, .5, .540, .0036, .007), (-1.9, .512, -.5, .545, .0036, .007), (-1.4, .470, .8, .444, .0044, .008), (.6, .450, 2.8, .428, .0044, .007), (-2.9, .446, -.9, .424, .0044, .007), (-.7, .430, 1.3, .414, .0038, .006)): h += fold(*f)
        for g0 in (1.62, -1.62): se = np.angle(np.exp(1j * (g - g0))); h += -.0014 * np.exp(-(se / .030) ** 2) + .0008 * np.exp(-((np.abs(se) - .085) / .045) ** 2)
        return v + n * (h + .0012 * noise(z * 24, g * 1.6, 141 + k) + .00022 * noise(z * 420, g * 40, 143, 9))[:, None]
    pt = part('Trousers.' + s, C, 3, folds, ref=[KN[0], 0, .62])
    # ---- fur cuff with a wavy lower edge
    NF = 12; a = np.arange(NF) / NF * TAU; wv = .0095 * np.sin(3 * a + .6 + k) + .0030 * np.sin(4 * a + 2); q, cs, tg = limb(T_tor, LG, [zt(z) for z in (.392, .408, .400, .365, .335, .333)], NF, lambda t, a, it=iter((.0060, .0150, .0255, .0265, .0230, .0110)): float(next(it)), up, .13); q[3:, :, 2] += wv * np.array([.5, 1, 1])[:, None]; q[1:3, :, 2] += (.004 * np.sin(4 * a + 1))[None]; C = Cage(); i = C.grid(q, 'fur'); C.crease(i[4], .4)
    def fur(v, n): g = np.arctan2(v[:, 0] - cs[3][0], -(v[:, 1] - cs[3][1])); z = v[:, 2]; return v + n * (ss(.036, .045, np.hypot(v[:, 0] - cs[3][0], v[:, 1] - cs[3][1])) * (.0020 * noise(g * 26, z * 60, 151, 8, 1, 2.2) + .0012 * noise(g * 60, z * 110, 152, 8, 1, 2.2) + .0016 * noise(g * 5, z * 50, 153, 6)))[:, None]
    part('Fur.' + s, C, 4, fur, ref=cs[3])
    # ---- boot: shaft and shoe in one skin
    zq = np.linspace(0, 1, 2001); lower = lambda z: z - .0115 * ss(.215, .115, z); higher = lambda z: np.interp(z, lower(zq), zq)
    N = 12; an = np.arange(N) / N * TAU; Zs = [.372, .300, .238, .190, .140]; TW = [0, .0030, .0030, .0030, -.0012]; q, cs, tg = limb(T_tor, LG, [zt(z) for z in Zs], N, lambda t, a, it=iter(TW): .0115 + next(it), up, .13); q[3:, :, 2] += .006 * np.sin(an + np.arange(2)[:, None] * 1.9 + k)      # uneven rolls at the ankle
    yaw = k * .06; fw = np.array([math.sin(yaw), -math.cos(yaw), 0]); sw = np.array([math.cos(yaw), math.sin(yaw), 0]); o0 = np.array([AN[0], AN[1], 0])
    SEC = [((.050, .127), (-.055, .126), .0425, 0), ((.060, .110), (-.062, .092), .0405, 0), ((.075, .096), (-.068, .058), .0400, 0), ((.094, .085), (-.062, .030), .0395, 0), ((.114, .075), (.008, .028), .0430, .002), ((.142, .064), (.078, .019), .0490, .006), ((.172, .059), (.138, .016), .0480, .006), ((.199, .053), (.182, .017), .0390, .002), ((.215, .043), (.209, .020), .0235, -.003)]; sh = []
    for (tf, tz), (bf, bz), w_, sx in SEC: tf, bf = (x if x < .08 else .08 + (x - .08) * .90 for x in (tf, bf)); T_, B_ = o0 + fw * tf + [0, 0, tz], o0 + fw * bf + [0, 0, bz]; pw = lambda x: np.sign(x) * np.abs(x) ** .86; sh.append((T_ + B_) / 2 + sw * sx * k + np.outer(pw(np.cos(an)), (T_ - B_) / 2) + np.outer(-pw(np.sin(an)), sw) * w_)
    rows = np.vstack([q, np.array(sh)]); d0, d1 = q[-1] - q[-1].mean(0), sh[0] - sh[0].mean(0); print(s, 'columns agree', round(float((unit(d0) * unit(d1)).sum(1).min()), 2)); rows[:, :, 2] = lower(rows[:, :, 2]); C = Cage(); i = C.grid(rows, 'boot'); C.cap(i[-1], 'boot')
    def leather(v, n, o0=o0, fw=fw, sw=sw, k=k):
        z_ = higher(v[:, 2]); t = np.clip((z_ - AN[2]) / (KN[2] - AN[2]), 0, 1)[:, None]; ax_ = o0 * [1, 1, 0] + (KN * [1, 1, 0] - o0 * [1, 1, 0]) * t; w = (v - ax_) * [1, 1, 0]; g = np.arctan2(w @ sw * k, w @ fw); shaft = z_ > .120; h = shaft * .0034 * np.sin((z_ - .118) * 240 + 1.3 * np.sin(g + .6) + .8 * np.sin(2 * g)) * np.exp(-((z_ - .185) / .042) ** 2) * (.6 + .4 * np.cos(g + .8))
        h += shaft * (.0024 * np.sin(z_ * 130 + 2.4 * np.sin(g + 1) + k) * np.exp(-((z_ - .275) / .035) ** 2) * ss(-.7, .6, np.cos(g - 2.2)) + .0022 * noise(z_ * 30, g * 1.9, 161 + k)) + .0005 * noise(z_ * 160, g * 14, 163, 8)
        for g0 in (math.pi, 1.5): se = np.abs(np.angle(np.exp(1j * (g - g0)))); h += shaft * (.0014 * np.exp(-((se - .085) / .040) ** 2) - .0018 * np.exp(-(se / .022) ** 2))
        fo, la = (v - o0) @ fw, (v - o0) @ sw; h += .0030 * ss(.0085, .0065, np.abs(z_ - .128 - .10 * np.clip(fo, 0, .06))) * (z_ > .10)      # the strap that carries the studs
        h += (z_ < .118) * (fo < .035) * (-.0014 * np.exp(-((fo - .012 + .25 * (z_ - .06)) / .0014) ** 2) + .0010 * ss(.012, .004, fo)) * (np.abs(la) > .018) + (z_ < .118) * (.0014 * np.sin(fo * 230 + 14 * la + 1.2 * np.sin(la * 60)) * np.exp(-((fo - .135) / .022) ** 2) * ss(.030, .046, z_)); return v + n * h[:, None]
    bo = part('Boot.' + s, C, 3, leather, ref=None); bt = bo.tree()
    for j in range(8):                                     # brass studs round the ankle
        b = (j + .5) / 8 * TAU; d = fw * math.cos(b) + sw * math.sin(b); fo = .045 * max(0, math.cos(b)); z = float(lower(.128 + .10 * fo)); h = bt.cast(np.array([AN[0], AN[1] - .004, z]) + d * .16, -d, .16); h and stud(h[0], unit(h[1] * np.sign(h[1] @ d) * .5 + d * .5), .0062, side=3)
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
Part('LimbStuds', hi.v, pad(hi.f), hi.m, lo.v, pad(lo.f), lo.m).save(); print('limb studs game', len(lo.f))
if '--pic' in sys.argv:
    import shot; n = [f.stem for f in sorted((W / 'parts').glob('*.npz')) if f.stem != 'Skin_all']
    for l in (0, 1): shot.save(shot.hcat([shot.small(shot.view(shot.parts(n, l), shot.DIR[d], box=(-.55, .55, -.02, 1.72) if d in ('front', 'back') else (-.4, .4, -.02, 1.72), h=2200)) for d in ('front', 'q', 'left', 'back')]), W / f'tmp/all{l}.png')
