"""Step 1c: the trunk: laced cuirass with rolled gold armholes and an arch cut out of the lower back, the mail waist under it, the scaled belly shield in its gold frame, the pointed gold belt.
Parts Cuirass, Lace (detail only), Waist, Belly, Belt. Cages lie on the body; column 0 in front, 7 on his left, 14 behind."""
from nb import *
B = np.load(W / 'body.npz'); J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((W / 'body_joints.json').read_text()).items()}; co, F = B['v'], B['f']; names = B['names'].tolist(); lab = np.array(names)[B['w'].argmax(1)]; arm = np.array([l.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')) for l in lab]); T_all, T_tor = Tree(co, F), Tree(co, F[~arm[F].all(1)])
N = 28; th = np.arange(N) / N * TAU; dirs = lambda t: np.c_[np.sin(t), -np.cos(t), 0 * t]; D = dirs(th); yc = lambda z: float(np.interp(z, [.80, .95, 1.05, 1.2, 1.40], [.004, .004, .000, -.004, -.012])); SH = J['upperarm01.L'][0]; print('shoulder', SH.round(3))
wrap = lambda t: np.angle(np.exp(1j * np.asarray(t))); fr = lambda t: np.abs(wrap(t)); bk = lambda t: np.abs(wrap(t - math.pi))      # distance from the middle of the front, of the back
def at(t, z, off, xm=.19):
    """Points on the body at angles t and heights z, off metres outside of it."""
    out = []
    for d, zz, o_ in zip(dirs(t), np.broadcast_to(z, len(t)), np.broadcast_to(off, len(t))): o = np.array([0, yc(zz), zz]); p = last(T_tor, o, d, .3, .12); p[0] = np.clip(p[0], -xm, xm); out.append(p + d * o_)
    return np.array(out)
def even(r, it=2):
    for _ in range(it): r = (np.roll(r, 1, 0) + 2 * r + np.roll(r, -1, 0)) / 4
    return r
def hull(q, z, it=3):                                      # stiff plate: spans hollows (spine, between the chest muscles) instead of following them
    c = np.array([0, yc(float(np.mean(z)))]); r = np.linalg.norm(q[:, :2] - c, axis=1); r0 = r.copy()
    for _ in range(it): r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2 * .998)
    q = q.copy(); q[:, :2] = c + (q[:, :2] - c) * (r / r0)[:, None]; return q
# ---- heights: lower edge of the cuirass (arch behind), belt line (pointed in front)
OW, OH = 4.35 * TAU / 28, .137                             # the oval cut out of the back: half width (angle) and height, a round top
EDGE = lambda t: 1.112 + .026 * np.exp(-(fr(t) / .55) ** 2) + OH * np.sqrt(np.clip(1 - (bk(t) / OW) ** 2, 0, 1))
round_ = lambda t, k=1.: t + k * (math.pi + np.sign(wrap(t - math.pi)) * OW * np.sin(np.clip(bk(t) / (4 * TAU / 28), 0, 1) * math.pi / 2) - t) * (bk(t) < 4.5 * TAU / 28)      # the columns behind spread evenly along the oval
BELT = lambda t: 1.000 - .044 * np.clip(1 - fr(t) / .85, 0, 1) ** 1.25 - .012 * np.exp(-(bk(t) / .7) ** 2)
# ---- cuirass
R0Z = lambda t: 1.232 + .040 * np.exp(-(bk(t) / .7) ** 2) + .004; rows = []
for u in (0, .30, .66, 1.):
    tq = round_(th, 1 - u); e_ = EDGE(round_(th)); z = e_ * (1 - u) + np.maximum(R0Z(th), e_ + .012) * u; q = at(tq, z, .0150 + .003 * u); q = hull(q, z) if u == 0 else hull(even(q, 1), z); q[:, 2] = z if u == 0 else q[:, 2]; rows.append(q)
neck = []; NX, NF, NB_ = .070, .064, .066; mf = co[F].mean(1); T_low = Tree(co, F[~((mf[:, 1] < -.075) & (mf[:, 2] > 1.444) & (np.abs(mf[:, 0]) < .12))])      # without the chin over it
for d in D: x, y = NX * d[0], -.030 + (NF if d[1] < 0 else NB_) * d[1]; t = T_low.rays([x, y, 1.500], [0, 0, -1], .3); neck.append([x, y, 1.500 - t[0][0] + .014])
neck = np.array(neck); neck[:, 2] = np.clip(neck[:, 2], 1.416, np.interp(-D[:, 1], [-1, 0, .6, 1], [1.427, 1.451, 1.440, 1.424])); neck = even(neck, 2)      # up to the collar bones; print('neck line z', neck[[0, 3, 7, 11, 14], 2].round(3))
CAP = 5; top = rows[-1]
for i in range(1, CAP + 1):
    t = i / (CAP + 1); q = top * (1 - t) + neck * t; out = []
    for p, d in zip(q, D): n = unit(d * (1 - t) + np.array([0, 0, 1.]) * (t * .9)); h = last(T_all, p - n * .06, n, .20); out.append((h if h is not None else p) + n * .015)
    rows.append(np.array(out))
rows.append(neck); G = np.array(rows); R = len(G); r0, r1 = 3, 7; HOLE = {}
def loop_idx(c): return [(r, c[0]) for r in range(r0, r1)] + [(r1, k) for k in c[:-1]] + [(r, c[-1]) for r in range(r1, r0, -1)] + [(r0, k) for k in c[:0:-1]]
for s, k, c in (('L', 1, [5, 6, 7, 8, 9, 10]), ('R', -1, [23, 22, 21, 20, 19, 18])):
    a = J['upperarm01.' + s][0]; lp = loop_idx(c); cen = np.array([k * .176, a[1] + .004, a[2] - .046]); ang = np.unwrap([math.atan2(*(G[r, q] - cen)[[2]], -(G[r, q] - cen)[1]) for r, q in lp]); M = len(lp); an = (ang[0] + np.sign(ang[-1] - ang[0]) * np.arange(M) / M * TAU) * .8 + ang * .2; pts = []
    for x in an: d = unit(np.array([-k * (.05 + .16 * max(0, math.sin(x))), -math.cos(x), math.sin(x)])); h = last(T_all, cen, d, .16, .085); pts.append(h + d * .017)
    HOLE[s] = lp; A0 = even(np.array(pts), 2)
    for (r, q), p in zip(lp, A0): G[r, q] = p
    print(s, 'armhole', 'x', A0[:, 0].min().round(3), A0[:, 0].max().round(3), 'y', A0[:, 1].min().round(3), A0[:, 1].max().round(3), 'z', A0[:, 2].min().round(3), A0[:, 2].max().round(3))
inner = {(r, c) for r in range(r0 + 1, r1) for c in [*range(6, 10), *range(19, 23)]}; fixed = {(R - 1, c) for c in range(N)} | {(r0, c) for c in range(N)} | {x for s in HOLE for x in HOLE[s]}
for it in range(60):
    H = G.copy()
    for r in range(r0 + 1, R - 1):
        for c in range(N):
            if (r, c) not in fixed and (r, c) not in inner: H[r, c] = (G[r - 1, c] + G[r + 1, c] + G[r, (c + 1) % N] + G[r, c - 1]) / 4
    G = H
for r in range(r0 + 1, R - 1):
    for c in range(N):
        if (r, c) in fixed or (r, c) in inner: continue
        t = (r - r0) / (R - 1 - r0); n = unit(D[c] * (1 - t) + np.array([0, 0, 1.]) * t * .9); h = last(T_all, G[r, c] - n * .06, n, .2); G[r, c] = h + n * .0165 if h is not None and np.linalg.norm(h - G[r, c]) < .05 else G[r, c]
for r in range(r0, R - 1):                                 # the plate spans the hollow between the chest muscles and over the spine
    for c in (0, 14): G[r, c] = G[r, c] * .4 + (G[r, (c + 1) % N] + G[r, c - 1]) * .3 + [0, (-1 if c == 0 else 1) * .004, 0]
for c in (12, 13, 14, 15, 16):                             # above the oval the rows share the height evenly
    q = G[r0:, c]; q = np.array([q[0]] + [p for p in q[1:-1] if p[2] > q[0][2] + .010] + [q[-1]]); l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; G[r0:, c] = np.stack([np.interp(np.linspace(0, l_[-1], R - r0), l_, q[:, a_]) for a_ in range(3)], 1)
C = Cage(); ID = C.add(G) + np.arange(R * N).reshape(R, N)
for r in range(R - 1):
    for c in range(N):
        if r0 <= r < r1 and (5 <= c < 10 or 18 <= c < 23): continue
        c2 = (c + 1) % N; C.face([[ID[r, c], ID[r, c2], ID[r + 1, c2], ID[r + 1, c]]], 'plate1')
cv = np.array(C.v); nv = normals(cv, C.f); nv = nv if np.mean((nv[ID[1]] * D).sum(1)) > 0 else -nv
def border(loop, inward, prof, mats, flip_, crease=(.6,)):
    """A rolled edge along an open edge: prof = (into the opening, off the surface) per row."""
    p, n = cv[loop], nv[loop]; m_ = len(loop); L_ = [np.array(loop)]
    for w, h in prof: L_.append(C.add(p + inward * np.reshape(w, (-1, 1)) + n * np.reshape(h, (-1, 1))) + np.arange(m_))
    for x, y, mt in zip(L_, L_[1:], mats): C.strip(x, y, mt, flip=flip_)
    [C.crease(L_[i], w_) for i, w_ in enumerate(crease)]; return L_
nl = ID[-1]; cn = cv[nl].mean(0); border(nl, unit((cn - cv[nl]) * [1, 1, .2]), ((.002, .0055), (.0085, .0045), (.0070, -.008)), ('gold', 'gold', 'dark'), False)
for s in 'LR':                                             # the thick roll: stands up on the shoulder and in front, lower under the arm
    lp = [ID[r, q] for r, q in HOLE[s]]; ce = cv[lp].mean(0); tn = np.roll(cv[lp], -1, 0) - np.roll(cv[lp], 1, 0); n_ = unit(even(nv[lp], 1)); w_ = unit(np.cross(tn, n_)); w_ *= np.sign(((ce - cv[lp]) * w_).sum(1).mean()); w_ = unit(even(w_, 1)); hgt = .55 + .45 * ss(-.07, .05, cv[lp][:, 2] - ce[2]); L_ = border(lp, w_, ((-.0070, .0150 * hgt), (.0060, .0235 * hgt), (.0190, .0150 * hgt), (.0170, -.012)), ('gold', 'gold', 'gold', 'dark'), s == 'L', (.8, .2, .2, .2, .5)); C.cap(L_[4], 'dark', flip=s == 'L', tip=ce - np.array([(1 if s == 'L' else -1) * .055, 0, 0]))      # a dark sheet behind the armhole closes the empty trunk
b = C.add(cv[ID[0]] + D * .0045 + [0, 0, -.0010]) + np.arange(N); b2 = C.add(cv[ID[0]] + D * .0035 + [0, 0, -.0095]) + np.arange(N); b3 = C.add(cv[ID[0]] - D * .0085 + [0, 0, -.0075]) + np.arange(N); b4 = C.add(cv[ID[0]] - D * .0330 + np.c_[0 * th, 0 * th, .026 - .034 * np.exp(-(bk(th) / .75) ** 4)]) + np.arange(N); [C.strip(x, y, m_, flip=True) for x, y, m_ in ((ID[0], b, 'gold'), (b, b2, 'gold'), (b2, b3, 'gold'), (b3, b4, 'dark'))]; C.crease(ID[0], .8); C.crease(b2, .4); C.crease(b3, .5)
use = sorted({i for f in C.f for i in f}); mp = {a: b for b, a in enumerate(use)}; C.v = [C.v[i] for i in use]; C.f = [tuple(mp[i] for i in f) for f in C.f]; C.cr = {(min(mp[a], mp[b]), max(mp[a], mp[b])): w for (a, b), w in C.cr.items()}
def steel(v, n):
    a = np.arctan2(v[:, 0], -(v[:, 1] - .0)); z = v[:, 2]; h = .0010 * noise(v[:, 0] * 26 + v[:, 1] * 20, z * 26, 9, 7) + .00035 * noise(v[:, 0] * 90, v[:, 1] * 80 + z * 90, 19, 9)      # beaten by hand
    f = n[:, 1] < 0; x = np.abs(v[:, 0]); mid = np.where(f, ss(1.150, 1.166, z) * ss(1.396, 1.384, z), ss(1.268, 1.284, z) * ss(1.440, 1.425, z)) * (np.abs(n[:, 1]) > .3); seam = -.0040 * np.exp(-(x / .0034) ** 2) + .0014 * np.exp(-((x - .0085) / .0042) ** 2); h += seam * mid                      # the two halves meet in the middle, edges turned up a little
    h += f * ss(1.392, 1.330, z) * (.0046 * np.exp(-((z - 1.315) / .040) ** 2 - ((x - .088) / .052) ** 2) - .0026 * np.exp(-((z - 1.236 - 4.5 * np.maximum(0, x - .085) ** 2 - 2.5 * np.maximum(0, .06 - x) ** 2) / .0100) ** 2) * ss(.165, .125, x) * ss(.010, .035, x))              # a chest worked into the plate
    h += (~f) * (.0036 * np.exp(-((x - .090) / .050) ** 2 - ((z - 1.355) / .055) ** 2)); return v + n * h[:, None]
cp = part('Cuirass', C, 4, steel, ref=[0, 0, 1.2]); ct = cp.tree(); cl = Tree(cp.lv, cp.lf)
np.savez(W / 'torso_grid.npz', grid=np.array([[mp.get(i, -1) for i in r] for r in ID]), holeL=np.array([mp[ID[r, q]] for r, q in HOLE['L']]), holeR=np.array([mp[ID[r, q]] for r, q in HOLE['R']]))
# ---- the lacing: a black cord in crosses through eyelets, detail only
hi = Cage()
def cord(p, r, m='cord', S_=7):
    p = np.asarray(p, float); t = np.gradient(p, axis=0); a = np.arange(S_) / S_ * TAU; rw = []
    for q, tt in zip(p, t): _, u, w = frame(tt, [0, 0, 1] if abs(unit(tt)[2]) < .9 else [1, 0, 0]); rw.append(q + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r)
    i = hi.grid(rw, m); hi.cap(i[0], m, flip=True); hi.cap(i[-1], m)
def on(x, z, s, lift): h = ct.cast([x, s * .5, z], [0, -s, 0], .6); return None if h is None else h[0] + np.array([0, s * lift, 0])
for s, z0, z1, n_ in ((-1, 1.165, 1.398, 7), (1, 1.300, 1.418, 4)):
    zs = np.linspace(z0, z1, n_)
    for i_, z in enumerate(zs):
        for k in (1, -1):
            c = on(k * .0165, z, s, .0004)
            if c is None: continue
            a = np.arange(13) / 12 * TAU; cord(c + np.c_[np.cos(a) * .0036, 0 * a, np.sin(a) * .0036], .0011, 'dark')
            if i_ + 1 < n_:
                pts = [on(k * .0165 * (1 - 2 * u), z + (zs[1] - zs[0]) * u, s, .0020 + (.0016 if k > 0 else 0) * math.exp(-((u - .5) / .12) ** 2)) for u in np.linspace(0, 1, 13)]
                if all(p is not None for p in pts): cord(pts, .0019)
    for k in (1, -1):                                      # the ends of the knot on top
        c = on(k * .012, zs[-1], s, .002); pts = [on(k * (.0165 - .010 * u + .030 * u * u), zs[-1] + (.010 * math.sin(u * 3) if u < .5 else .010 - (u - .5) * .075), s, .0026) for u in np.linspace(0, 1, 13)]
        if all(p is not None for p in pts): cord(pts, .0017)
Part('Lace', hi.v, pad(hi.f), hi.m).save()
# ---- the mail waist: from under the belt to under the cuirass, up into the arch behind
rows = []
for u in (0, .22, .45, .70, 1.):
    z = (BELT(th) - .006) * (1 - u) + (EDGE(th) + .018) * u; q = at(th, z, .0060 + .0015 * math.sin(math.pi * u)); rows.append(even(q, 2))
rows = np.array(rows)
for r in range(len(rows)):                                 # never through the plate
    for c in range(N): o = np.array([0, yc(rows[r, c, 2]), rows[r, c, 2]]); h = ct.cast(o, D[c], .4); rr = np.linalg.norm(rows[r, c] - o); rows[r, c] = o + D[c] * min(rr, h[3] - .0055 if h else 9)
C = Cage(); C.grid(rows, 'mail'); C.par = round_par(rows); wp = part('Waist', C, 5, lambda v, n: v + n * (.0007 * noise(v[:, 0] * 40 + v[:, 1] * 30, v[:, 2] * 40, 41, 7))[:, None], ref=[0, 0, 1.06], micro=ringmail(66)); wt = wp.tree(); wl = Tree(wp.lv, wp.lf)
# ---- the belly shield: scales in a gold frame, bulging
M = 16; a = np.arange(M) / M * TAU; CZ = 1.053; zU, zD, hw = .071, .086, .078
def shape(s_): x = np.sin(a); z = np.cos(a); w = hw * np.sign(x) * np.abs(x) ** .82; h = np.where(z > 0, zU * np.abs(z) ** .75, -zD * np.abs(z) ** (1.10)); return np.c_[w, h] * s_
def lay(xz, off): out = []; 
def rise(xz, off):
    out = []
    for x, z in xz: h = wt.cast([x, -.5, CZ + z], [0, 1, 0], .7); y = h[0][1] if h else -.10; out.append([x, y - off, CZ + z])
    return np.array(out)
C = Cage(); base = rise(shape(1.0), 0); prof = [(1.03, -.004, 'gold'), (1.035, .0070, 'gold'), (.985, .0115, 'gold'), (.920, .0110, 'gold'), (.900, .0065, 'scale'), (.62, .0165, 'scale'), (.30, .0225, 'scale')]; i = C.grid([rise(shape(s_), o) for s_, o, _ in prof], 'gold', mats=[m for *_, m in prof[:-1]]); c_ = rise([[0, -.004]], .0245)[0]; C.cap(i[-1], 'scale', tip=c_); [C.crease(i[r], w) for r, w in ((1, .5), (3, .4), (4, .9))]
def scales(v, n):                                          # rows of round-ended scales, each row over the next lower one, bent along the shield
    x, z = v[:, 0], v[:, 2] - CZ; e = np.sqrt((x / hw) ** 2 + (z / np.where(z > 0, zU, zD)) ** 2); inn = ss(.90, .84, e) * (n[:, 1] < 0); H_, W_ = .0125, .0150; zz = z + 1.6 * x * x; best = np.full(len(v), -9.)
    for k in (0, 1, 2): r = np.ceil(zz / H_) + k; cx = np.where(r % 2 == 0, 0, W_ / 2); u = (x - cx) / W_; u = u - np.round(u); t = (r * H_ - zz) / H_; edge = 1.85 - 1.7 * np.abs(u) ** 2.4 * 1.6; best = np.maximum(best, np.where((t >= 0) & (t < edge), (t / 1.9) * .0030 + .0011 * (1 - (2 * u) ** 2) - .0002 * k, -9.))
    best = np.where(best < -1, 0, best); return v + n * (inn * (best + .0004 * noise(x * 200, z * 200, 47, 8)))[:, None]
by = part('Belly', C, 5, scales, ref=[0, 0, CZ])
# ---- gold belt, a rounded band pointed in front
r_ = np.max([np.linalg.norm(at(th, BELT(th) + dz, .0075) - np.c_[0 * th, [yc(z + d_) for z in BELT(th)], BELT(th) + dz], axis=1) for dz in (-.018, 0, .018) for d_ in (dz,)], axis=0); r_ = even(np.maximum(r_, (np.roll(r_, 1) + np.roll(r_, -1)) / 2)[:, None], 1)[:, 0]
row = lambda dr, dz: np.c_[D[:, 0] * (r_ + dr), np.array([yc(z) for z in BELT(th)]) + D[:, 1] * (r_ + dr), BELT(th) + dz]; C = Cage(); i = C.grid([row(-.017, -.0100), row(.0075, -.0120), row(.0105, 0), row(.0075, .0120), row(-.016, .0090)], 'gold'); C.crease(i[1], .5); C.crease(i[3], .5); part('Belt', C, 3, lambda v, n: v + n * (.0009 * np.exp(-((np.abs(v[:, 2] - BELT(np.arctan2(v[:, 0], -v[:, 1]))) - .0070) / .0012) ** 2) * -1 + .0004 * noise(v[:, 0] * 70, v[:, 1] * 70, 43, 7))[:, None], ref=[0, 0, 1.0])
if '--pic' in sys.argv:
    import shot; n = ['Cuirass', 'Lace', 'Waist', 'Belly', 'Belt']
    for l in (0, 1): shot.save(shot.hcat([shot.small(shot.view(shot.parts([x for x in n if not (l and x == 'Lace')], l), shot.DIR[d], box=(-.30, .30, .92, 1.50) if d not in ('q', 'qb') else None, h=1500)) for d in ('front', 'q', 'left', 'back')]), W / f'tmp/torso{l}.png')
