"""Step 1f: arms and legs. Arm: mail sleeve from inside the armhole over the shoulder muscle past the elbow, steel forearm with a rolled gold edge, gold ring at the wrist, mail gauntlet with separate fingers.
Leg: one close steel skin over hips and both legs to below the knee, big pointed knee plates, gold ring, plain steel boot, sole."""
from nb import *
B = np.load(W / 'body.npz'); J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((W / 'body_joints.json').read_text()).items()}; co, F = B['v'], B['f']; lab = np.array(B['names'].tolist())[B['w'].argmax(1)]; arm = np.array([l.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')) for l in lab]); T_all, T_tor = Tree(co, F), Tree(co, F[~arm[F].all(1)])
T_arm = {s: Tree(co, F[(arm[F].any(1)) & (co[F].mean(1)[:, 0] * k > 0)]) for s, k in (('L', 1), ('R', -1))}; T_leg = {s: Tree(co, F[(~arm[F].any(1)) & (co[F].mean(1)[:, 0] * k > -.0005) & (co[F].mean(1)[:, 2] < 1.05)]) for s, k in (('L', 1), ('R', -1))}; only = [a for a in sys.argv[1:] if a[0] != '-'] or ['arms', 'legs']; TG = np.load(W / 'torso_grid.npz'); CU = load('Cuirass')
BELT = lambda t: 1.000 - .044 * np.clip(1 - np.abs(np.angle(np.exp(1j * t))) / .85, 0, 1) ** 1.25 - .012 * np.exp(-(np.abs(np.angle(np.exp(1j * (t - math.pi)))) / .7) ** 2)      # as in torso.py
def limb(tree, pts, ts, n, off, up, far=.14, cap=None, a=None, miss=.05):
    """Rings round a polyline of joints: ts counts joints (1.5 = halfway from the second to the third); t may differ round the ring (array). Returns rows, centres, tangents."""
    pts = np.asarray(pts, float); out, cs, tg = [], [], []; a = np.arange(n) / n * TAU if a is None else a
    def at(t):
        i = max(0, min(int(math.floor(t)), len(pts) - 2)); f = t - i; dj = unit(pts[i + 1] - pts[i])
        for j in range(1, len(pts) - 1): w = np.clip(1 - abs(t - j) / .25, 0, 1); dj = unit(dj * (1 - w) + unit(unit(pts[j + 1] - pts[j]) + unit(pts[j] - pts[j - 1])) * w)
        return pts[i] * (1 - f) + pts[i + 1] * f, frame(dj, up)
    for t in ts:
        tt = np.broadcast_to(np.asarray(t, float), n); r, C_, D_ = [], [], []
        for b, t_ in zip(a, tt): c, (t0, x, y) = at(float(t_)); d = x * math.cos(b) + y * math.sin(b); h = last(tree, c, d, far, miss); r.append(np.linalg.norm(h - c)); C_.append(c); D_.append(d)
        r = np.array(r); r = np.minimum(r, cap(float(tt.mean()))) if cap else r; r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4; o_ = off(float(tt.mean()), a) if callable(off) else off; out.append(np.array(C_) + np.array(D_) * (r + o_)[:, None]); c, (t0, _, _) = at(float(tt.mean())); cs.append(c); tg.append(t0)
    return np.array(out), np.array(cs), np.array(tg)
def along(v, cs, tg): L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cs, axis=0), axis=1))]; d = np.linalg.norm(v[:, None] - cs[None], axis=2); i = d.argmin(1); return L[i] + ((v - cs[i]) * tg[i]).sum(1), d.min(1), i
beat = lambda v, sd: .0006 * noise(v[:, 0] * 45 + v[:, 1] * 38, v[:, 2] * 42, sd, 7) + .00020 * noise(v[:, 0] * 150, v[:, 1] * 140 + v[:, 2] * 150, sd + 1, 8)
for s, k in (('L', 1), ('R', -1)) if 'arms' in only else ():
    A = [J['upperarm01.' + s][0], J['lowerarm01.' + s][0], J['wrist.' + s][0]]; up = [0, -1, 0]; TA = T_arm[s]; N = 14; an = np.arange(N) / N * TAU; inn = k * np.sin(an); TX = unit(A[1] - A[0]); FX = unit(A[2] - A[1])      # inn: +1 on the side of the body
    WCAP = lambda t: float(np.interp(t, [1.3, 1.5, 1.7, 1.85, 1.95, 2.0], [.09, .058, .046, .041, .0385, .0375]))
    # ---- mail sleeve. Rings fan out from the armhole's plane to the arm's own; the first two hide inside the cuirass
    ho = CU.lv[TG['hole' + s]]; hc = ho.mean(0); e = A[0] + (A[1] - A[0]) * .40; rows, cen_, tan_ = [], [], []
    for u, cp, off in ((-.32, .092, -.006), (.0, .100, -.003), (.30, .126, .0085), (.58, .112, .0070), (.80, .092, .0060), (1., .080, .0060)):
        q = np.clip(u, 0, 1); c = hc * (1 - q) + e * q + np.array([k, 0, 0]) * (.06 * min(u, 0)) + np.array([k * .012, 0, .010]) * math.sin(math.pi * q); t0 = unit(np.array([k, 0, 0]) * (1 - q) ** 1.3 + TX * (.25 + q)) if q > 0 else np.array([k * 1., 0, 0]); _, x0, y0 = frame(t0, up); r = []
        for b in an:
            d = x0 * math.cos(b) + y0 * math.sin(b)
            if u <= 0: w = ho - hc; w = w - t0 * (w @ t0)[:, None]; j = (unit(w) @ d).argsort()[-3:]; ww = (unit(w)[j] @ d) ** 40; rr = float((np.linalg.norm(w[j], axis=1) * ww).sum() / ww.sum()) - .012
            else: h = T_all.cast(c, d, .2); rr = min(h[3] if h else cp, cp)
            r.append(rr)
        r = np.array(r); r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4; dz = (np.outer(np.cos(an), x0) + np.outer(np.sin(an), y0))[:, 2]; r = r + np.interp(u, [-.32, 0, .30, .58, .80, 1.], [.004, .014, .022, .013, .004, 0]) * ss(.1, .9, dz); rows.append(c + (np.outer(np.cos(an), x0) + np.outer(np.sin(an), y0)) * (r + off)[:, None]); cen_.append(c); tan_.append(t0)
    q, cs, tg = limb(TA, A, [.56, .74, .88, .97, 1.05, 1.14, 1.26], N, lambda t, a: float(np.interp(t, [1.05, 1.14, 1.26], [.0058, .0030, -.0060])), up, .10, lambda t: .075); rows += list(q); cen_ += list(cs); tan_ += list(tg); rows = np.array(rows); rows[0] += [k * -.046, 0, 0]
    for b in range(N):                                     # under the arm the rings share the length evenly: a raised arm needs cloth there, not a fold of rings
        w = float(ss(.05, -.55, (rows[3, b, 2] - rows[3, :, 2].mean()) / np.ptp(rows[3, :, 2]) * 2)); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rows[:8, b], axis=0), axis=1))]; e = np.stack([np.interp(np.linspace(0, L_[-1], 8), L_, rows[:8, b, a_]) for a_ in range(3)], 1); rows[:8, b] = rows[:8, b] * (1 - w) + e * w
    C = Cage(); C.grid(rows, 'mail'); C.par = round_par(rows); cs, tg = np.array(cen_), np.array(tan_)
    def hang(v, n, cs=cs, tg=tg): x, d, i = along(v, cs, tg); el = np.linalg.norm(v - A[1], axis=1); f = (n * [0, -1, 0]).sum(1); return v + n * (.0010 * noise(x * 34, np.arctan2(v[:, 2] - 1.2, v[:, 1]) * 2, 11 + k, 7) + .0022 * np.sin(x * 260 + 2 * f) * np.exp(-(el / .045) ** 2) * ss(-.3, .6, f))[:, None]
    part('Sleeve.' + s, C, 5, hang, ref=np.array(rows[4]).mean(0), micro=ringmail(34))
    # ---- forearm: steel tube, its upper edge rolled and gold, higher on the outside of the elbow; gold ring at the wrist
    NF = 12; an = np.arange(NF) / NF * TAU; inn = k * np.sin(an); cr = np.cos(an); top = 1.085 + .075 * np.clip(cr, 0, 1) - .070 * np.clip(-cr, 0, 1) - .030 * np.clip(-inn, 0, 1)      # lower in the crook (in front), up over the point of the elbow
    rw = [(top + .030, .0050, 'dark'), (top + .002, .0125, 'gold'), (top - .008, .0165, 'gold'), (top + .022, .0175, 'gold'), (top + .046, .0120, 'steel'), (np.full(NF, 1.34), .0110, 'steel'), (np.full(NF, 1.60), .0100, 'steel'), (np.full(NF, 1.830), .0095, 'steel'), (np.full(NF, 1.850), .0150, 'gold'), (np.full(NF, 1.885), .0165, 'gold'), (np.full(NF, 1.920), .0150, 'gold'), (np.full(NF, 1.925), .0060, 'dark'), (np.full(NF, 1.895), -.0130, None)]      # the last row closes the gap round the glove
    q, cs, tg = limb(TA, A, [r[0] for r in rw], NF, lambda t, a, it=iter([r[1] for r in rw]): next(it), up, .095, WCAP); C = Cage(); i = C.grid(q, 'steel', mats=[r[2] if r[2] else 'gold' for r in rw[:-1]]); C.m = ['dark'] * NF + ['gold'] * NF * 3 + ['plate1'] * NF * 3 + ['gold'] * NF * 4 + ['dark'] * NF; [C.crease(i[j], w_) for j, w_ in ((4, .8), (7, .8), (1, .4), (11, .5), (10, .4))]
    def fore(v, n): sm = np.abs(np.angle(np.exp(1j * (np.arctan2((v - A[1]) @ np.cross(FX, [0, -1, 0]) * k, -(v - A[1])[:, 1]) + 1.35)))); y = (v - A[1]) @ FX; return v + n * (beat(v, 121 + k) + (y > .05) * (y < .19) * (-.0014 * np.exp(-(sm / .030) ** 2) + .0007 * np.exp(-((sm - .09) / .04) ** 2)))[:, None]
    part('Forearm.' + s, C, 4, fore, ref=(A[1] + A[2]) / 2)
    # ---- the hand in its mail glove, with a short cuff under the ring
    keep = [f for f in F.tolist() if all(co[j][0] * k > .3 for j in f) and any(lab[j].startswith(('finger', 'metacarpal', 'wrist')) or lab[j].startswith('lowerarm02') and (co[j] - A[2]) @ FX > -.046 for j in f)]; us = sorted({j for f in keep for j in f}); ix = {a: b for b, a in enumerate(us)}; V0 = co[us]; F0 = np.array([[ix[j] for j in f] for f in keep]); K = {f: (J[f'finger{f}-1.' + s][0], J[f'finger{f}-2.' + s][0], J[f'finger{f}-3.' + s][0], J[f'finger{f}-3.' + s][1]) for f in range(1, 6)}
    pn = unit(np.cross(K[2][0] - A[2], K[5][0] - A[2])); pn = pn * np.sign(pn @ (K[1][3] - A[2])); back = -pn; fd = unit(np.mean([K[f][0] for f in range(2, 6)], 0) - A[2]); E_ = edges(F0); tip = np.max([ss(.016, .010, np.linalg.norm(V0 - K[f][3], axis=1)) for f in range(1, 6)], axis=0); V1 = lap(V0, E_, 6, .5, tip * .8)      # no nails through the glove
    def glove(v, n):
        h = .0030 + .0006 * noise((v @ fd) * 90, (v @ back) * 70 + (v @ np.cross(fd, back)) * 60, 31)
        for f in range(1, 6):
            for j in (1, 2): d = np.linalg.norm(v - K[f][j], axis=1); al = (v - K[f][j]) @ unit(K[f][j + 1] - K[f][j - 1]); h += -.0009 * np.exp(-(al / .0015) ** 2) * (d < .015)
        return v + n * h[:, None]
    def knit(v, n, q):                                     # rings along each finger and over the hand's back and palm
        ac = unit(np.cross(fd, back)); best = np.linalg.norm(v - (A[2] + fd * np.clip((v - A[2]) @ fd, 0, .07)[:, None]), axis=1) - .024; u = np.where(np.abs(n @ back) > .55, (v - A[2]) @ ac, (v - A[2]) @ ac * .3 + (v - A[2]) @ back); w = (v - A[2]) @ fd; pu = np.full(len(v), .0092)
        for f in range(1, 6):
            L0 = 0.
            for j in range(3):
                a0, a1 = K[f][j], K[f][j + 1]; l_ = np.linalg.norm(a1 - a0); t_ = (a1 - a0) / l_; al = (v - a0) @ t_; d = np.linalg.norm(v - a0 - np.clip(al, 0, l_ * (1.4 if j == 2 else 1))[:, None] * t_, axis=1) - (.0095 if j else .0040); on = d < best; best = np.where(on, d, best); x0 = unit(back - t_ * (back @ t_)); y0 = np.cross(t_, x0); g = np.arctan2((v - a0) @ y0, (v - a0) @ x0); u = np.where(on, g / TAU * 7 * .0092, u); w = np.where(on, L0 + al, w); L0 += l_
        return v + n * (mail(u, w, .0092, .0020) - .0008)[:, None]
    C = Cage(); C.add(V1); C.face(F0, 'mail'); p = part('Hand.' + s, C, 3, glove, ref=V1.mean(0), save=False, micro=knit)
    def dens(v): d = np.full(len(v), .15); ds = [np.exp(-(np.linalg.norm(v - K[f][j], axis=1) / .010) ** 2) for f in range(1, 6) for j in (1, 2)]; return np.clip(d + .55 * np.max(ds, axis=0) + .5 * np.exp(-(np.linalg.norm(v - K[1][0], axis=1) / .016) ** 2), 0, 1)
    u_, t_, sr = thin(p.lv, p.lf, 540, dens); p.lv, p.lf, p.lm = p.lv[u_], pad([tuple(x) for x in t_]), np.full(len(t_), 'mail'); np.savez(W / f'hand_{s}.npz', body=np.array(us)[u_], high=np.array(us)); p.save(); print('hand', s, 'game', len(t_))
from scipy.spatial import cKDTree
def boss(v, n, KR, f_):                                    # the guard's front: inside the gold rim a narrow channel, a second plate a step higher, and its middle raised
    d = KR.query(v)[0]; on = ss(.25, .55, n @ f_); return v + f_ * (on * (-.0010 * ss(.0118, .0130, d) * ss(.0160, .0148, d) + .0030 * ss(.0148, .0172, d) + .0052 * ss(.0225, .0420, d)))[:, None]
if 'legs' in only:
    # ==== one steel skin: 24 columns round the hips (0 in front, 6 on his left, 12 behind), each leg takes 13 of them and three more through the crotch
    N = 24; th = np.arange(N) / N * TAU; D = np.c_[np.sin(th), -np.cos(th), 0 * th]; ycp = lambda z: float(np.interp(z, [.80, .95, 1.05], [.010, .006, .000])); C = Cage()
    def even(r, it=1):
        for _ in range(it): r = (np.roll(r, 1, 0) + 2 * r + np.roll(r, -1, 0)) / 4
        return r
    def ring(z, off):
        out = []
        for d, zz in zip(D, z): p = last(T_tor, [0, ycp(zz), zz], d, .3, .12); out.append(p + d * off)
        return np.array(out)
    fr, bk = np.cos(th).clip(0, 1), (-np.cos(th)).clip(0, 1); zs = [BELT(th) + .004, BELT(th) * .55 + (.905 + .012 * np.abs(D[:, 0])) * .45, .878 + .030 * np.abs(D[:, 0]) ** 1.5 - .004 * bk]; rows = [even(ring(z, o), n_) for z, o, n_ in zip(zs, (.0045, .0050, .0055), (1, 1, 0))]
    for q in rows[1:]:                                     # the crack between the buttocks and the groin stay a soft hollow
        for c, w in ((0, .35), (12, .55)): q[c] = q[c] * (1 - w) + (q[(c + 1) % N] + q[c - 1]) / 2 * w
    I = C.grid(np.array(rows), 'plate1'); S0 = np.array(rows[-1]); cz = T_all.rays([0, .0, .60], [0, 0, 1], .5)[0][0] + .60; print('crotch height', round(cz, 3)); gus = [C.add([S0[0] * (1 - u) + S0[12] * u + [0, 0, 0]]) for u in (.25, .5, .75)]
    for g, u in zip(gus, (.25, .5, .75)): y = S0[0][1] * (1 - u) + S0[12][1] * u; h = T_all.rays([.0, y, .60], [0, 0, 1], .5); C.v[g] = np.array([0, y, (h[0][0] + .60 if h[1][0] >= 0 else cz) - .0055])
    print('gusset', [np.round(C.v[g], 3).tolist() for g in gus]); LEG = {}; Zr = [.832, .780, .710, .640, .588, .554, .522, .488, .448, .415]
    for s, k in (('L', 1), ('R', -1)):
        H, KN, AN = J['upperleg01.' + s][0], J['lowerleg01.' + s][0], J['foot.' + s][0]; M = 16; ang = np.radians(-67.5 + 22.5 * np.arange(M)); hip0 = np.array([k * .100, .004, .87]); LG = [hip0, KN + [0, .004, 0], AN + [0, .006, 0]]; zt = lambda z: (hip0[2] - z) / (hip0[2] - KN[2]) if z > KN[2] else 1 + (KN[2] - z) / (KN[2] - AN[2]); q = []; cs = []
        for r_, z in enumerate(Zr):
            t = zt(z); f = min(t, 1); c = LG[0] * (1 - f) + LG[1] * f if t <= 1 else LG[1] * (2 - t) + LG[2] * (t - 1); row = []
            for a in ang:
                d = np.array([k * math.sin(a), -math.cos(a), 0]); tilt = .020 * max(0, .4 + math.sin(a)) * [1, .5, .2][r_] if r_ < 3 else 0.; o = c + [0, 0, tilt - (.010 if r_ == 0 else 0)]; h = last(T_leg[s], o, d, .16, None); row.append(o + d * ((np.linalg.norm(h - o) if h is not None else 9) + (.0055 if z > .46 else .0010 if z > .43 else -.0060)))
            row = np.array(row); rr = np.linalg.norm((row - c)[:, :2], axis=1); lim = np.array([abs(c[0]) / max(1e-6, -math.sin(a)) - .004 if math.sin(a) < -.05 else 9 for a in ang]); rr = np.minimum(rr, lim); rr = np.where(rr > 1, .06, rr); rr = (np.roll(rr, 1) + 2 * rr + np.roll(rr, -1)) / 4; row[:, 0] = c[0] + k * np.sin(ang) * rr; row[:, 1] = c[1] - np.cos(ang) * rr; q.append(row); cs.append(c)
        top = [int(I[-1, (j if k > 0 else -j) % N]) for j in range(13)] + gus[::-1]; b = C.add(np.array(q)) + np.arange(len(q) * M).reshape(len(q), M); C.strip(top, b[0], 'plate1', flip=k < 0); [C.strip(b[r], b[r + 1], 'plate1', flip=k < 0) for r in range(len(q) - 1)]; LEG[s] = (np.array(cs), b)
    def steel(v, n):
        h = beat(v, 141); x = np.abs(v[:, 0]); z = v[:, 2]
        for s, k in (('L', 1), ('R', -1)):
            cs = LEG[s][0]; on = (v[:, 0] * k > 0) & (z < .90); g = np.arctan2((v[:, 0] - np.interp(z, cs[::-1, 2], cs[::-1, 0])) * k, -(v[:, 1] - np.interp(z, cs[::-1, 2], cs[::-1, 1]))); sm = lambda g0, w=.022: -.0026 * np.exp(-((g - g0) / w) ** 2) + .0012 * np.exp(-((np.abs(g - g0) - 3 * w) / (1.4 * w)) ** 2)
            h += (v[:, 0] * k > 0) * ss(.60, .64, z) * sm(1.50, .045)      # one plate edge down the outside of the thigh, from under the belt; the rest is smooth steel
            h += on * .0011 * np.exp(-((z - .523) / .045) ** 2) * np.sin(z * 330 + 1.2 * np.sin(g)) * ss(1.3, 2.0, np.abs(g))      # lames behind the knee
        return v + n * h[:, None]
    lg = part('Legs', C, 5, None, ref=[0, 0, .85], orient=False, micro=lambda v, n, q: steel(v, n)); nn = normals(lg.v, lg.f); 
    if (nn[np.abs(lg.v[:, 2] - .92) < .02] * (lg.v[np.abs(lg.v[:, 2] - .92) < .02] * [1, 1, 0])).sum() < 0: lg.f, lg.lf = flip(lg.f), flip(lg.lf); lg.save()
    lt = Tree(lg.v, lg.f); ll = Tree(lg.lv, lg.lf); np.savez(W / 'legs_grid.npz', hips=I, gus=gus, L=LEG['L'][1], R=LEG['R'][1])
    for s, k in (('L', 1), ('R', -1)):
        H, KN, AN = J['upperleg01.' + s][0], J['lowerleg01.' + s][0], J['foot.' + s][0]; up = [0, -1, 0]; LG = [H, KN, AN + [0, .006, 0]]; zt = lambda z: (H[2] - z) / (H[2] - KN[2]) if z > KN[2] else 1 + (KN[2] - z) / (KN[2] - AN[2])
        # ---- knee plate: a small shield, broad on top, pointed below, a ridge down the middle, turned a little outwards; stands off the leg
        c0 = KN + [0, .004, .010]; yaw = math.radians(22); U = np.array([-1, -.62, 0, .62, 1.]); ZK = [(.084, .90), (.068, 1.), (.018, 1.), (-.034, .84), (-.074, .47)]; rows = []
        def kp(u, z, wd, lift): a = yaw + u * wd * math.radians(66); d = np.array([k * math.sin(a), -math.cos(a), 0]); o = np.array([c0[0], c0[1], c0[2] + z]); h = lt.cast(o + d * .2, -d, .2); r = .2 - (h[3] if h else .14); return d, o, max(r, .050) + lift
        for z, wd in ZK:
            rs = [kp(u, z + (.012 * u * u if z > .05 else 0), wd, .013 + .0125 * (1 - u * u) + (.006 if z < -.05 else 0)) for u in U]; rows.append([o + d * r for d, o, r in rs])
        d, o, r = kp(0, -.112, 0, .024); tip = o + d * r; rows = np.array(rows); C = Cage(); i = C.grid(rows, 'bronze', closed=False); ti = C.cap(i[-1], 'bronze', tip=tip) if False else C.add([tip]); [C.face([(i[-1, j], i[-1, j + 1], ti)], 'bronze') for j in range(4)]
        rim = [*i[0, ::-1], *i[1:, 0], ti, *i[::-1, 4][:-1]]; cv = np.array(C.v); rp = cv[rim]; ce = rp.mean(0); f_ = np.array([k * math.sin(yaw), -math.cos(yaw), 0]); ow = rp - ce; ow -= np.outer(ow @ f_, f_); ow = unit(ow); a1 = C.add(rp + ow * .0035 + f_ * .0085) + np.arange(len(rim)); a2 = C.add(rp + ow * .0115 + f_ * .0020) + np.arange(len(rim)); a3 = C.add(rp + ow * .0020 - f_ * .0060) + np.arange(len(rim)); [C.strip(x, y, 'gold') for x, y in ((np.array(rim), a1), (a1, a2), (a2, a3))]; bc = C.add([c0 + f_ * .062 + [0, 0, -.006]]); C.face([(a3[q_], a3[(q_ + 1) % len(rim)], bc) for q_ in range(len(rim))], 'dark'); C.crease(rim, .7); C.crease(i[:, 2], .5, False)
        f0 = np.array(C.f[:16]); nn = np.cross(cv[f0[:, 1]] - cv[f0[:, 0]], cv[f0[:, 3]] - cv[f0[:, 0]]); fl = (nn @ f_).mean() < 0; g = len(C.f) - 0
        C.f = [q[::-1] for q in C.f] if fl else C.f; rl = np.vstack([rp, rp[:1]]); KR = cKDTree(np.vstack([rl[:-1] * (1 - t) + rl[1:] * t for t in np.linspace(0, 1, 25)])); Kp = part('Knee.' + s, C, 5, lambda v, n: v + n * beat(v, 151 + k)[:, None], orient=False, micro=lambda v, n, q: boss(v, n, KR, f_)); vv, ff = np.array(C.v), pad(C.f); nrm = normals(vv, ff); print(s, 'knee plate faces out', round(float((nrm[i.ravel()] @ f_).mean()), 2), 'rim', round(float((nrm[a2] * ow).sum(1).mean()), 2), 'back', round(float(nrm[bc] @ f_), 2))
        # ---- boot: smooth steel shaft and shoe in one skin, gold ring on top
        zq = np.linspace(0, 1, 2001); G_ = 1.045; NB_ = 12; an = np.arange(NB_) / NB_ * TAU; Zs = [.440, .400, .340, .270, .205, .150]; TW = [0, .0005, .0010, .0010, .0010, .0010]; q, cs, tg = limb(T_tor, LG, [zt(z) for z in Zs], NB_, lambda t, a, it=iter(TW): .0085 + next(it), up, .13)
        yaw2 = k * .10; fw = np.array([math.sin(yaw2), -math.cos(yaw2), 0]); sw = np.array([math.cos(yaw2), math.sin(yaw2), 0]); o0 = np.array([AN[0], AN[1], 0])
        SEC = [((.050, .127), (-.055, .126), .0425, 0), ((.060, .110), (-.062, .092), .0405, 0), ((.075, .096), (-.068, .058), .0400, 0), ((.094, .085), (-.062, .030), .0395, 0), ((.114, .075), (.008, .028), .0430, .002), ((.142, .064), (.078, .019), .0490, .006), ((.172, .058), (.138, .016), .0480, .006), ((.199, .050), (.182, .017), .0385, .002), ((.216, .040), (.210, .020), .0225, -.003)]; sh = []
        for (tf, tz), (bf, bz), w_, sx in SEC: T_, B_ = o0 + (fw * tf + [0, 0, tz]) * G_, o0 + (fw * bf + [0, 0, bz]) * G_; pw = lambda x: np.sign(x) * np.abs(x) ** .86; sh.append((T_ + B_) / 2 + sw * sx * k + np.outer(pw(np.cos(an)), (T_ - B_) / 2) + np.outer(-pw(np.sin(an)), sw) * w_ * G_)
        sh = np.array(sh); sh[:, :, 2] -= .0125 * ss(.25, .10, sh[:, :, 2]); q[-1, :, 2] -= .004; rows = np.vstack([q, sh]); d0, d1 = q[-1] - q[-1].mean(0), sh[0] - sh[0].mean(0); print(s, 'columns agree', round(float((unit(d0) * unit(d1)).sum(1).min()), 2)); C = Cage(); i = C.grid(rows, 'plate1'); C.cap(i[-1], 'plate1')
        def shoe(v, n, o0=o0, fw=fw, sw=sw, k=k):
            fo, la, z = (v - o0) @ fw, (v - o0) @ sw, v[:, 2]; h = beat(v, 161 + k); t = np.clip((z - AN[2]) / (KN[2] - AN[2]), 0, 1)[:, None]; w = (v - o0 - (KN - AN) * t * [1, 1, 0]) * [1, 1, 0]; g = np.arctan2(w @ sw * k, w @ fw); up_ = z > .145
            for g0 in (1.5,): e = g - g0; h += up_ * (-.0014 * np.exp(-(e / .028) ** 2) + .0007 * np.exp(-((np.abs(e) - .09) / .04) ** 2))
            for f0_ in (.085, .118, .150, .180): h += (z < .12) * (z > .030) * (fo > .05) * (-.0014 * np.exp(-((fo - f0_ + 4. * la * la) / .0016) ** 2) + .0010 * ss(.012, .002, np.abs(fo - f0_ - .007 + 4. * la * la)) )      # lames over the instep
            return v + n * h[:, None]
        bo = part('Boot.' + s, C, 5, shoe, ref=None)
        NR = 14; q, cs, tg = limb(T_tor, LG, [zt(z) for z in (.4485, .4470, .4380, .4290, .4275)], NR, lambda t, a, it=iter((.0040, .0150, .0205, .0150, .0060)): next(it), up, .13); C = Cage(); i = C.grid(q, 'gold'); part('Ring.' + s, C, 3, lambda v, n: v + n * .0004 * noise(v[:, 0] * 90, v[:, 1] * 90, 171, 6)[:, None], ref=cs[2])
        # ---- sole: the shoe's own outline, 2 mm wider, thin; arch free, low heel with a straight breast
        ZT = lambda f: np.interp(f, [-.073, -.02, .03, .084, .167, .23], [.0185, .0183, .0165, .0120, .0110, .0140]); fv = bo.v[bo.v[:, 2] < .10]; fv = fv[fv[:, 2] < ZT((fv - o0) @ fw) + .009]; pq = sorted({(round(float((x - o0) @ fw), 4), round(float((x - o0) @ sw), 4)) for x in fv})
        def half_(p_):
            o_ = []
            for x in p_:
                while len(o_) > 1 and (o_[-1][0] - o_[-2][0]) * (x[1] - o_[-2][1]) - (o_[-1][1] - o_[-2][1]) * (x[0] - o_[-2][0]) <= 0: o_.pop()
                o_.append(x)
            return np.array(o_)
        l0, h0 = half_(pq), half_(pq[::-1])[::-1]; f0, f1 = pq[0][0] - .0020, pq[-1][0] + .0020; ST = np.array([f1, f1 - .010, f1 - .032, .155, .115, .072, .034, .0135, .0095, -.022, f0 + .012, f0]); arch = lambda f: 1 - .10 * np.exp(-((f - .045) / .035) ** 2); wid = lambda f, L: np.interp(np.clip(f, pq[0][0] + .001, pq[-1][0] - .001), L[:, 0], L[:, 1])
        e_ = np.where((ST > f1 - .001) | (ST < f0 + .001), .45, np.where((ST > f1 - .011) | (ST < f0 + .013), .88, 1.)); a_, b_ = (wid(ST, l0) - .0020) * e_ * arch(ST), (wid(ST, h0) + .0020) * e_ * arch(ST); n_ = len(ST); zt_ = ZT(ST); zb_ = np.where(ST < .011, 0., np.interp(ST, [.0135, .034, .070, .095, .20, .235], [.0095, .0085, .0040, .0008, .0, .0035]))
        mk = lambda A_, B_, z_, g_=1., q_=1.: np.array([o0 * [1, 1, 0] + fw * ((f - .07) * q_ + .07) + sw * l * g_ + [0, 0, z] for f, l, z in list(zip(ST, A_, z_)) + list(zip(ST[::-1], B_[::-1], z_[::-1]))]); C = Cage()
        i = C.grid([mk(a_ * .86, b_ * .86, zt_ + .0040, 1., .955), mk(a_, b_, zt_ + .0014, 1.), mk(a_, b_, zt_, 1.) * [1, 1, 0] + [0, 0, 1] * np.r_[zb_ + .0012, zb_[::-1] + .0012][:, None], mk(a_, b_, zb_, .97)], 'sole'); L_ = 2 * n_; C.face([(int(i[-1][q_]), int(i[-1][q_ + 1]), int(i[-1][L_ - 2 - q_]), int(i[-1][L_ - 1 - q_])) for q_ in range(n_ - 1)], 'sole'); [C.crease(i[r], .9) for r in (1, 2, 3)]
        for q_ in (7, 8): C.cr.update({(min(x, y), max(x, y)): 1. for x, y in ((int(i[2][q_]), int(i[3][q_])), (int(i[2][L_ - 1 - q_]), int(i[3][L_ - 1 - q_])), (int(i[3][q_]), int(i[3][L_ - 1 - q_])))})
        part('Sole.' + s, C, 2, ref=o0 * [1, 1, 0] + fw * .06 + [0, 0, .012])
if '--pic' in sys.argv:
    import shot; n = [f.stem for f in sorted((W / 'parts').glob('*.npz'))]
    for l in (0, 1): shot.save(shot.hcat([shot.small(shot.view(shot.parts([x for x in n if not (l and x == 'Lace')], l), shot.DIR[d], box=(-.62, .62, -.02, 1.90) if d in ('front', 'back') else (-.45, .45, -.02, 1.90), h=2200)) for d in ('front', 'q', 'left', 'back')]), W / f'tmp/all{l}.png')
