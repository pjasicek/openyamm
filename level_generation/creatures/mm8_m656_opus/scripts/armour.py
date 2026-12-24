"""Step 1e: helmet with ribs, rim band, nose piece, jagged crest and horns; neck ring; shoulder plates like shells; belt with plates and buckle; slanting strap. Rivets are detail only except the large ones."""
from nb import *
d = np.load(W / 'skin_cage.npz'); EZ, Y0 = float(d['EZ']), float(d['Y0']); SK = load('Skin').tree(); TU = load('Tunic'); TT = TU.tree(); J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((W / 'body_joints.json').read_text()).items()}; RIV = Cage(); only = set(a for a in sys.argv[1:] if a[0] != '-') or {'helmet', 'collar', 'plates', 'belt'}
def ring(n, cx, cy, z, rx, ry, zf=None, a0=-math.pi / 2): a = a0 + np.arange(n) / n * TAU; return np.c_[cx + rx * np.cos(a), cy + ry * np.sin(a), np.full(n, z) if zf is None else z + zf(a)]      # starts in front, runs to his left
def rivet(p, n, r, h=.6, m='stud'):
    t, u, w = frame(n, [0, 0, 1] if abs(n[2]) < .9 else [0, 1, 0]); a = np.arange(10) / 10 * TAU; i = RIV.grid([np.asarray(p) + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r * s + t * k * r * h for s, k in ((1.05, -.4), (.97, .25), (.72, .75), (.36, .95))], m); RIV.cap(i[-1], m, tip=np.asarray(p) + t * r * h)
def hit(t, o, d_, far=.3): d_ = unit(d_); return t.cast(np.asarray(o, float) + d_ * far, -d_, far)
if 'helmet' in only:
    HY, N = Y0 + .104, 16; print('helmet centre y', HY); sk = load('Skin'); hd = sk.v[(sk.v[:, 2] > EZ + .012) & (np.abs(sk.v[:, 0]) < .09)]; print('skull half width', np.abs(hd[:, 0]).max().round(4), 'y', hd[:, 1].min().round(4), hd[:, 1].max().round(4), 'top', hd[:, 2].max().round(4))
    yb = hd[:, 1].max(); yf = hd[:, 1].min(); HY, RX, RY = Y0 + .1050, .0790, .0990; ZR = EZ + .0150; drop = lambda a: -.040 * ss(-.75, .55, np.sin(a)) - .002 * np.sin(a)      # the rim: at the brow in front, down to the middle of the ears at the sides and behind
    TOP = 1.646; H = TOP - ZR; prof = [(.975, .975, -.0010, 1), (1.012, 1.010, .0, 1), (1.024, 1.020, .0030, 1), (1.024, 1.020, .0165, 1), (1.012, 1.010, .0195, 1), (.996, .996, .0215, 1), (.975, .980, .0440, .72), (.890, .905, .0690, .42), (.725, .745, .0910, .20), (.480, .500, .1090, .08), (.215, .230, .1220, .0)]      # comes to a blunt point
    an_ = -math.pi / 2 + np.arange(N) / N * TAU; rows = [ring(N, 0, HY, ZR + z if z <= .0215 else ZR + .0215 + (z - .0215) / .1085 * (H - .0215), RX * x, RY * y, zf=lambda a, q=q: drop(a) * q) for x, y, z, q in prof]
    for r in range(6, len(rows)): rows[r] = [0, HY, 0] + (rows[r] - [0, HY, 0]) * np.c_[np.tile(np.where(np.arange(N) % 2 == 0, 1.018, .985), (2, 1)).T, np.ones(N)]      # eight ridges with flatter segments between them
    C = Cage(); inn = ring(N, 0, HY, ZR + .012, RX * .84, RY * .87, zf=lambda a: drop(a)); ms = ['dark'] + ['steel'] * (len(prof) - 1); i = C.grid([inn] + rows, 'steel', mats=ms); C.cap(i[-1], 'steel', tip=[0, HY, TOP]); [C.crease(i[r], w) for r, w in ((1, .7), (3, .5), (4, .8), (5, .7), (6, .7))]; [C.crease(i[6:, c_], .55, False) for c_ in range(0, N, 2)]
    def beat(v, n):
        a = np.arctan2(v[:, 0], -(v[:, 1] - HY)); q = np.clip((v[:, 2] - ZR - .02) / (H - .02), 0, 1); rib = np.zeros(len(v))
        for x in (0, math.pi, math.pi * .5, -math.pi * .5, .785, -.785, 2.356, -2.356): e = np.abs(np.angle(np.exp(1j * (a - x)))) * RX * np.sqrt(np.clip(1 - q ** 2.2, .02, 1)); rib = np.maximum(rib, ss(.0075, .0055, e) * (.0022 if abs(math.sin(2 * x)) < .1 else .0016))      # ribs run up to the crown
        out = ((n * (v - [0, HY, EZ])).sum(1) > 0) & (v[:, 2] - drop(-math.pi / 2 + a) * 1. > ZR + .021); return v + n * (rib * out * (q < .985) * ss(ZR + .022, ZR + .036, v[:, 2] - drop(-math.pi / 2 + a)) + noise(v[:, 0] * 60, v[:, 2] * 60 + v[:, 1] * 50, 3, 7) * .0005 + noise(v[:, 0] * 200, v[:, 2] * 200 + v[:, 1] * 180, 5, 8) * .00015)[:, None]
    hp = part('Helmet', C, 3, beat, ref=[0, HY, EZ]); hv = hp.tree()
    for a in np.arange(14) / 14 * TAU + TAU / 28:
        h = hit(hv, [0, HY, ZR + .0102 + drop(a - math.pi / 2)], [math.sin(a), -math.cos(a), 0]); rivet(h[0], h[1], .0036)
    # nose piece: a narrow tongue from the rim band to the bridge of the nose, a little off the skin, with a ridge
    C = Cage(); rows = []; tip = EZ - .0075; yt = hit(hv, [0, HY, ZR + .0195], [0, -1, 0])[0][1] - .0012; yb_ = min(SK.cast([0, -.5, z], [0, 1, 0])[0][1] for z in (tip, EZ, EZ + .006)) - .0036
    for z, w in ((ZR + .0195, .0120), (ZR + .0010, .0105), (EZ + .003, .0085), (tip + .003, .0066), (tip, .0040)):
        q = np.clip((ZR + .0010 - z) / (ZR + .0010 - tip), 0, 1); y = SK.cast([0, -.5, z], [0, 1, 0])[0][1] - .0031 if q > .3 else yt; rows.append([[x * w, y + .0016 * abs(x), z] for x in (-1, 0, 1)])
    rows = np.array(rows);  i = C.grid(rows, 'steel', closed=False); b = C.grid(rows + [0, .0030, 0], 'dark', closed=False, flip=True); rim = [*i[:, 0], *i[-1, 1:], *i[-2::-1, -1], *i[0, -2:0:-1]]; rb = [*b[:, 0], *b[-1, 1:], *b[-2::-1, -1], *b[0, -2:0:-1]]; C.strip(rim, rb, 'steel'); C.crease(rim, .8); C.f = [q[::-1] for q in C.f]; part('Nasal', C, 2, orient=False)
    for z in (ZR + .011,): h = hit(load('Nasal').tree(), [0, HY, z], [0, -1, 0]); rivet(h[0], h[1], .0046)
    # crest: a low ridge from the brow over the crown to the nape, cut into points
    C = Cage(); M = 19; ang = np.radians(np.linspace(9, 170, M)); pts, ns = [], []
    for a in ang: h = hit(hv, [0, HY, ZR + .030], [0, -math.cos(a), math.sin(a)]); pts.append(h[0]); ns.append(unit([0, -math.cos(a) * RY, math.sin(a) * RY * 1.05]))
    pts, ns = np.array(pts), np.array(ns); hgt = np.array([(.0050, .0135)[k % 2] if 0 < k < M - 1 else .0015 for k in range(M)]) * (.70 + .55 * np.sin(np.linspace(.25, math.pi, M))); lean = np.gradient(pts, axis=0); lean = unit(lean) * .0030 * (np.arange(M) % 2)[:, None]
    rows = [pts - ns * .0030 + [-.0050, 0, 0], pts + ns * hgt[:, None] + lean, pts - ns * .0030 + [.0050, 0, 0]]; i = C.grid(np.array(rows), 'steel', closed=False); C.crease(i[1], 1., False); part('Crest', C, 2, ref=pts.mean(0) - [0, 0, .06])
    for s, k in (('L', 1), ('R', -1)):                      # horns: thick at the temple, out, forward and up, the tips bend in
        o = np.array([k * .02, HY - .008, ZR + .010]); h = hit(hv, o, [k, -.04, .34]); p, ax = h[0], unit([k * .95, -.10, .26]); t, u, w = frame(ax, [0, 0, 1]); a = np.arange(10) / 10 * TAU; ci = lambda c, r: c + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r
        C = Cage(); i = C.grid([ci(p - ax * .012, .0300), ci(p + ax * .0040, .0295), ci(p + ax * .0064, .0280), ci(p + ax * .0085, .0245)], 'steel'); [C.crease(i[r], .7) for r in (1, 2)]; part('Socket.' + s, C, 2, ref=p - ax * .0)
        q = p + ax * .004; path = spline([q, q + [k * .022, -.003, .002], q + [k * .042, -.012, .018], q + [k * .0490, -.024, .046], q + [k * .0380, -.036, .074], q + [k * .0080, -.044, .099], q + [k * -.0290, -.048, .1105]], [0, .12, .27, .44, .62, .79, .93]); rad = [.0262, .0258, .0232, .0190, .0140, .0088, .0038]; a = np.arange(8) / 8 * TAU; rows = []
        for m_ in range(7): tt = path[min(m_ + 1, 6)] - path[max(m_ - 1, 0)]; t, u, w = frame(tt, [0, 1, 0]); rows.append(path[m_] + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * rad[m_])
        C = Cage(); i = C.grid(rows, 'horn'); C.cap(i[-1], 'horn', tip=q + [k * -.0290, -.0480, .1105]); C.cap(i[0], 'horn', flip=True); C.crease(i[0]); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        def rings(v, n, path=path, L_=L_): e = np.linalg.norm(v[:, None] - path[None], axis=2); x = L_[e.argmin(1)] + np.take_along_axis(e, e.argmin(1)[:, None], 1)[:, 0] * 0; r = v - path[e.argmin(1)]; tg = unit(np.gradient(path, axis=0))[e.argmin(1)]; x = x + (r * tg).sum(1); return v + n * (.0011 * np.maximum(0, np.sin(x * 780)) * ss(.062, .012, x) + .0005 * noise(x * 60, np.arctan2(r[:, 2], r[:, 1]) * 3, 15, 7))[:, None]
        part('Horn.' + s, C, 3, rings)
if 'collar' in only:                                        # steel ring round the neck, its lower edge under the tunic, a turned lip above; lower in front
    bd = np.load(W / 'body.npz'); BT = Tree(bd['v'], bd['f']); N = 20; a = np.arange(N) / N * TAU; D = np.c_[np.sin(a), -np.cos(a), 0 * a]; c = np.array([0, -.026, 0]); f = np.clip(-D[:, 1], 0, 1); bk = np.clip(D[:, 1], 0, 1); zt = 1.3920 - .022 * f ** 1.5 + .008 * bk + .013 * np.abs(D[:, 0]) ** 3
    rn = np.array([max(np.linalg.norm(last(SK, c + [0, 0, z], d_, .12, .06) - c - [0, 0, z]) for z in (q - .004, q + .004, q + .012)) for d_, q in zip(D, zt)]); rn = np.convolve(np.r_[rn[-3:], rn, rn[:3]], [.1, .2, .4, .2, .1], 'same')[3:-3] + .0050; rn = np.clip(rn, .066, .084); np.savez(W / 'collar_rim.npz', a=a, r=rn, z=zt, c=c); print('neck ring radius mm', (1000 * rn[:11]).round(0))
    row = lambda r, z: c + D * (rn + r)[:, None] + np.array([0, 0, 1.]) * z[:, None]
    def low_(r, dz, lift=.0065, under=.0045):               # rows that lie on neck, shoulders and breastbone, always under the tunic where the tunic covers them
        q = row(r, zt - dz)
        for _ in range(4): h, t, _d = BT.near(q); n_ = BT.N[t]; q += n_ * np.maximum(-.004, lift - ((q - h) * n_).sum(1))[:, None]
        for k in range(len(q)):
            h, t, _d = BT.near(q[k][None]); n = BT.N[t[0]]; o = h[0] - n * .02; best = None
            for off in np.linspace(-.012, .012, 5):         # the tunic near this place, seen from inside the body
                for ax_ in (np.array([1., 0, 0]), np.array([0, 0, 1.])):
                    c_ = TT.cast(o + ax_ * off, n, .06)
                    if c_ is not None: best = c_[3] if best is None else min(best, c_[3])
            if best is not None: q[k] = h[0] + n * min(lift, best - .02 - under)
        return q
    C = Cage(); i = C.grid([low_(.040, .088, .0090), low_(.027, .062, .0095), low_(.013, .038, .0085), row(.0050, zt - .021), row(.0020, zt - .009), row(.0062, zt - .0005), row(.0025, zt + .0030), row(-.0015, zt - .010)], 'steel', mats=['steel'] * 6 + ['dark']); C.crease(i[4], .7); C.crease(i[3], .4); part('Collar', C, 3, lambda v, n: v + n * (.0005 * noise(v[:, 0] * 60, v[:, 1] * 60 + v[:, 2] * 40, 61, 7))[:, None], ref=[0, -.02, 1.35])
    ct = load('Collar').tree()
    for x in np.radians(np.arange(8) * 45 + 22.5): d_ = np.array([math.sin(x), -math.cos(x), 0]); h = ct.cast(c + [0, 0, 1.371 - .020 * max(0, math.cos(x)) + .006 * max(0, -math.cos(x))] + d_ * .3, -d_, .3); rivet(h[0], h[1], .0032)
if 'plates' in only:                                        # shells: a cap on the shoulder that flares up and out into a fan; ribs run to a jagged edge
    for s, k in (('L', 1), ('R', -1)):
        a0 = J['upperarm01.' + s][0]; ctr = np.array([k * .185, a0[1] + .004, a0[2] - .060]); LB = 5; U = 3 * LB + 1; fi = np.linspace(-80, 80, U); val = np.arange(U) % 3 == 0      # five lobes, a valley between them; fi: from the front (-) over the top to behind (+)
        PX, PR = [.112, .140, .176, .214, .246, .272, .286], [.106, .1195, .1260, .1320, .1480, .1640, .1560]; rows = np.zeros((7, U, 3))      # outward and height over the shoulder: a dome, then the edge rolls up and over
        for c_, f in enumerate(fi):
            x = math.radians(f); e_ = math.cos(x) ** .7
            for r, (px, pr) in enumerate(zip(PX, PR)):
                fl = max(0, pr - .1290); pr = pr - fl * (1 - (.45 + .55 * e_)); px = px - .062 * abs(math.sin(x)) ** 4 * (px - .112) / .174 + .020 * (1 - math.cos(x)) * (r == 0)
                if val[c_]: px, pr = px - [0, 0, 0, .003, .010, .022, .031][r], pr - [0, .0025, .0060, .0075, .0090, .0130, .0095][r]
                rows[r, c_] = np.array([px, a0[1] + .002 + pr * math.sin(x) * .97, a0[2] - .062 + pr * math.cos(x)]) * [k, 1, 1]
        sh = rows.reshape(-1, 3); q, tri, dst = TT.near(sh, .06); ok = tri >= 0; n_ = np.where(ok[:, None], TT.N[tri], 0); sg = np.sign((n_ * (sh - [k * .15, a0[1], a0[2] - .08])).sum(1)); n_ *= sg[:, None]; dd = ((sh - q) * n_).sum(1); sh[ok] += n_[ok] * np.maximum(0, .0085 - dd[ok])[:, None]
        for c_ in range(U):                                 # the inner edge lies on the tunic, no gap to look into
            if ok[c_]: sh[c_] = q[c_] + n_[c_] * .0065
        rows = sh.reshape(rows.shape); out_ = unit(np.cross(np.gradient(rows, axis=1), np.gradient(rows, axis=0))); out_ *= np.sign((out_[1:3] * (rows[1:3] - ctr)).sum(-1).mean()); th = np.array([.0050, .0060, .0170, .0170, .0140, .0065, .0060])[:, None, None]
        C = Cage(); i = C.grid(rows, 'plate', closed=False); bi = [0, 2, 4, 6]; b = C.grid((rows - out_ * th)[bi], 'plate', closed=False, flip=True); C.strip(i[-1], b[-1], 'plate', closed=False); C.strip(i[0], b[0], 'plate', closed=False, flip=True)
        for col, fl in ((0, False), (U - 1, True)):
            for q_ in range(3):
                r_ = range(bi[q_], bi[q_ + 1]); mid = (bi[q_] + bi[q_ + 1]) // 2; fs = [(i[r, col], i[r + 1, col], b[q_ + (r >= mid), col]) for r in r_] + [(i[mid, col], b[q_ + 1, col], b[q_, col])]; C.face([t_[::-1] for t_ in fs] if fl else fs, 'plate')
        rim = [*i[:, 0], *i[-1, 1:], *i[-2::-1, -1], *i[0, -2:0:-1]]; rb = [*b[:, 0], *b[-1, 1:], *b[-2::-1, -1], *b[0, -2:0:-1]]; C.crease(rim, .5); rl = np.array([C.v[x] for x in rim]); C.crease(rb, .5); [C.crease(i[1:-1, c_], .45, False) for c_ in range(3, U - 1, 3)]; TT_ = range(7)
        from scipy.spatial import cKDTree
        KR = cKDTree(np.vstack([rl * (1 - t) + np.roll(rl, -1, 0) * t for t in np.linspace(0, 1, 12)[:-1]]))      # a raised border all round
        def shell(v, n, k=k, a0=a0): x = np.degrees(np.arctan2(v[:, 1] - a0[1], v[:, 2] - a0[2] + .06)); t = np.abs(v[:, 0]); return v + n * (.0006 * np.sin(np.radians(x) * 360 / 16. * 3) * ss(.17, .23, t) + .0007 * noise(v[:, 0] * 55, v[:, 1] * 55 + v[:, 2] * 45, 71 + k, 7) + .0024 * ss(.0085, .0065, KR.query(v)[0]) * (n * (v - ctr)).sum(1).clip(-1, 1).__gt__(0) + .00018 * noise(v[:, 0] * 260, v[:, 1] * 250 + v[:, 2] * 240, 75, 8))[:, None]
        cv = np.array(C.v); nn = normals(cv, C.f); f = np.array(C.f[:(len(TT_) - 1) * (U - 1)])
        if (nn[f].mean(1) * (cv[f].mean(1) - ctr)).sum(1).mean() < 0: C.f = [q[::-1] for q in C.f]
        p_ = part('Pauldron.' + s, C, 3, shell, orient=False)
        t_ = p_.tree()
        for f in (-58, -20, 20, 58): x = math.radians(f); o = np.array([k * .135, a0[1], a0[2] - .06]); d_ = np.array([0.06 * k, math.sin(x), math.cos(x)]); h = t_.cast(o + unit(d_) * .3, -unit(d_), .3); h and rivet(h[0], h[1] if h[1] @ d_ > 0 else -h[1], .0050)
if 'belt' in only:
    N = 28; th = np.arange(N) / N * TAU; D = np.c_[np.sin(th), -np.cos(th), 0 * th]; BZ = 1.000; o = lambda z: np.array([0, .003, z]); wd = .0255; rad = np.max([[np.linalg.norm((last(TT, o(BZ + z), d_, .3) - o(BZ + z))) for d_ in D] for z in (-.022, -.011, 0, .011, .022)], axis=0); rad = np.maximum(rad, (np.roll(rad, 1) + np.roll(rad, -1)) / 2); rad = (np.roll(rad, 1) + 2 * rad + np.roll(rad, -1)) / 4 + .0015
    row = lambda r, z: o(BZ + z) + D * (rad + r)[:, None]; C = Cage(); i = C.grid([row(-.007, -wd + .001), row(.0046, -wd), row(.0062, -wd * .55), row(.0062, wd * .55), row(.0046, wd), row(-.007, wd - .001)], 'belt'); C.crease(i[1], .8); C.crease(i[4], .8); bp = part('Belt', C, 3, lambda v, n: v + n * (-.0010 * np.exp(-((np.abs(v[:, 2] - BZ) - wd * .78) / .0012) ** 2) + .0004 * noise(v[:, 0] * 150, v[:, 1] * 150 + v[:, 2] * 90, 81, 8))[:, None], ref=[0, 0, BZ]); bt = bp.tree(); np.savez(W / 'belt.npz', th=th, rad=rad)
    hi, lo = Cage(), Cage()                                 # plates: tall ovals, two studs between them
    A = np.radians(np.arange(361.)); q = np.c_[np.sin(A), -np.cos(A)] * np.interp(A, np.r_[th, TAU], np.r_[rad, rad[0]])[:, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n_ = 22
    for j in range(n_):
        l = L[-1] * j / n_; a = float(np.interp(l, L, A))
        if min(a, TAU - a) * .15 < .040: continue
        d_ = np.array([math.sin(a), -math.cos(a), 0]); h = hit(bt, o(BZ), d_); t, u, w = frame(d_, [0, 0, 1]); big = j % 2 == 0; rx, rz, hh = (.0092, .0165, .0050) if big else (.0062, .0072, .0036)
        for G, S_, prof in ((hi, 18, ((1.0, -.6), (1.0, .35), (.84, .72), (.50, .95))), (lo, 6, ((1.03, -.3), (.72, .80)))):
            z_ = ((0, 1),) if big else ((-.0105, 1), (.0105, 1))
            for dz, _ in z_:
                if G is lo and not big and False: continue
                e = np.arange(S_) / S_ * TAU; p = h[0] + u * dz; i = G.grid([p + (np.outer(np.cos(e), u) * rz + np.outer(np.sin(e), w) * rx) * s_ + t * hh * m_ for s_, m_ in prof][:2 if G is hi or big else 1] + ([p + (np.outer(np.cos(e), u) * rz + np.outer(np.sin(e), w) * rx) * s_ + t * hh * m_ for s_, m_ in prof][2:] if G is hi else []), 'bplate'); G.cap(i[-1], 'bplate', tip=p + t * hh)
    f, g = pad(hi.f), pad(lo.f); Part('BeltPlates', hi.v, f, hi.m, lo.v, g, lo.m).save(); print('belt plates game', int((g[:, 3] >= 0).sum() + len(g)))
    p = hit(bt, o(BZ), [0, -1, 0])[0]; C = Cage()             # the buckle: a closed square frame, its tongue from the bar on his right over the bar on his left
    fr = lambda x, z, y: [[p[0] + a_ * x, p[1] - y, BZ + b__ * z] for a_, b__ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; i = C.grid([fr(.0270, .0310, .0005), fr(.0270, .0310, .0062), fr(.0250, .0290, .0085), fr(.0200, .0240, .0085), fr(.0184, .0224, .0062), fr(.0184, .0224, .0005)], 'stud'); [C.crease(i[q_], .6) for q_ in (0, 1, 4, 5)]; [C.crease(i[:, c_], .7, False) for c_ in range(4)]
    sec = lambda x, h, y: [[p[0] + x, p[1] - y + .003, BZ - h], [p[0] + x, p[1] - y - .0018, BZ - h * .8], [p[0] + x, p[1] - y - .0018, BZ + h * .8], [p[0] + x, p[1] - y + .003, BZ + h]]; i = C.grid([sec(-.0245, .0056, .0090), sec(-.0170, .0056, .0098), sec(.0150, .0044, .0072), sec(.0250, .0030, .0094)], 'stud'); C.cap(i[0], 'stud', flip=True); C.cap(i[-1], 'stud'); C.crease(i[0], .6); C.crease(i[-1], .6)
    for g_ in (slice(0, 20), slice(20, None)):              # frame and tongue: each faces outwards for itself
        f_ = C.f[g_]; v_ = np.array(C.v); 
        if volume(v_, f_) < 0: C.f[g_] = [q[::-1] for q in f_]
    part('Buckle', C, 2, orient=False)
    # the strap: from under the belt at his right hip, across the skirt, to the scabbard's mouth at the left hip and round behind
    pts, R_ = [], []; tt = Tree(TU.v, TU.f)
    for a in np.linspace(-112, 248, 27):
        x = math.radians(a); z = np.interp(a, KZ[:, 0], KZ[:, 1]); d_ = np.array([math.sin(x), -math.cos(x), 0]); h = hit(tt, [0, .004, z], d_, .4); pts.append(h[0] + d_ * .0042); R_.append(unit(d_ + [0, 0, .12]))
    pts = np.array(pts); R_ = np.array(R_); pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4; sd = unit(np.cross(unit(np.gradient(pts, axis=0)), R_)); w_ = .0082; lt_ = Tree(TU.lv, TU.lf); need = np.zeros(len(pts))
    for j, p_ in enumerate(pts):                            # lies on the highest place under its width, on both meshes
        for q_ in (-1.2, -.5, 0, .5, 1.2):
            for t_ in (tt, lt_):
                for nb_ in (max(j - 1, 0), j, min(j + 1, len(pts) - 1)): o_ = p_ * .65 + pts[nb_] * .35 + sd[j] * w_ * q_; h = t_.cast(o_ + R_[j] * .06, -R_[j], .12); need[j] = max(need[j], .06 - h[3] + .0022 if h else 0)
    pts = pts + R_ * need[:, None]; C = Cage(); i = C.grid(np.array([pts - sd * w_ - R_ * .003, pts - sd * w_ + R_ * .0018, pts + sd * w_ + R_ * .0018, pts + sd * w_ - R_ * .003]), 'strap', closed=False); C.crease(i[1], .8, False); C.crease(i[2], .8, False); part('Strap', C, 2, ref=[0, 0, .93])
f = pad(RIV.f); Part('Rivets' + ('' if len(only) == 4 else '_' + sorted(only)[0]), RIV.v, f, RIV.m).save()
