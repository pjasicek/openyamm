"""Step 1d: black breast and back plate with armholes and a flared lower rim, the two-toned disc on the chest and the plain one behind, bronze girdle of four hoops with rivets, bronze neck collar, leather strap with buckle at his right armpit.
Parts Breast, Discs, Girdle, Collar, Strap, Buckle, Rivets."""
from nb import *
from scipy.spatial import cKDTree
B = np.load(W / 'body.npz'); J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((W / 'body_joints.json').read_text()).items()}; co, F = B['v'], B['f']; lab = np.array(B['names'].tolist())[B['w'].argmax(1)]; arm = np.array([l.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')) for l in lab]); T_all, T_tor = Tree(co, F), Tree(co, F[~arm[F].all(1)]); SK = load('Skin').tree(); RIV = Cage()
N = 24; th = np.arange(N) / N * TAU; D = np.c_[np.sin(th), -np.cos(th), 0 * th]; yc = lambda z: float(np.interp(z, [.90, 1.0, 1.1, 1.2, 1.35], [-.030, -.036, -.032, -.030, -.022])); fr = np.clip(-D[:, 1], 0, 1); bk = np.clip(D[:, 1], 0, 1)      # column 0 in front, 6 on his left
def ring(z, off, xm=.170):
    o = np.array([0, yc(z), z]); out = []
    for d in D: p = last(T_tor, o, d, .3, .12); p[0] = np.clip(p[0], -xm, xm); out.append(p + d * off)
    return np.array(out)
def even(r, it=2):
    for _ in range(it): r = (np.roll(r, 1, 0) + 2 * r + np.roll(r, -1, 0)) / 4
    return r
def rivet(p, n, r, h=.6, m='rivet'):
    t, u, w = frame(n, [0, 0, 1] if abs(n[2]) < .9 else [0, 1, 0]); a = np.arange(10) / 10 * TAU; i = RIV.grid([np.asarray(p) + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r * s + t * k * r * h for s, k in ((1.05, -.4), (.97, .25), (.72, .75), (.36, .95))], m); RIV.cap(i[-1], m, tip=np.asarray(p) + t * r * h)
grain = lambda v, sd, a=1.: a * (.0005 * noise(v[:, 0] * 50 + v[:, 1] * 40, v[:, 2] * 55, sd, 7) + .00016 * noise(v[:, 0] * 240, v[:, 1] * 230 + v[:, 2] * 240, sd + 1, 8))
# ==== breast and back plate
ZR = 1.092; dip = -.016 * fr ** 2 + .004 * bk
rows = []
for z, off in ((1.090, .0280), (1.108, .0215), (1.150, .0200), (1.195, .0185), (1.232, .0165)): r = even(ring(z, off, 1 if z < 1.16 else .148), 3); r[:, 2] = z + dip * float(ss(1.20, 1.09, z)); rows.append(r)
neck = []
for d in D: x, y = .083 * d[0], -.024 + (.069 if d[1] < 0 else .064) * d[1]; zt = 1.42 if abs(d[0]) > .55 else 1.38; t = T_all.rays([x, y, zt], [0, 0, -1], .3); neck.append([x, y, min(zt - t[0][0], 1.388) + .012])
neck = np.array(neck); f_ = D[:, 1] < -.6; neck[:, 2] = np.where(f_, np.minimum(neck[:, 2], 1.350), neck[:, 2]); neck = even(neck, 2); CAP = 4; top = rows[-1]; r0 = len(rows) - 1
for i in range(1, CAP + 1):
    t = i / (CAP + 1); q = top * (1 - t) + neck * t; out = []
    for p, d in zip(q, D): n = unit(d * (1 - t) + np.array([0, 0, 1.]) * (t * .9)); h = last(T_all, p - n * .06, n, .20); out.append((h if h is not None else p) + n * .0165)
    rows.append(np.array(out))
rows.append(neck); G = np.array(rows); R = len(G); r1 = r0 + 3; HOLE = {}
def loop_idx(c): return [(r, c[0]) for r in range(r0, r1)] + [(r1, k) for k in c[:-1]] + [(r, c[-1]) for r in range(r1, r0, -1)] + [(r0, k) for k in c[:0:-1]]
for s, k, c in (('L', 1, [4, 5, 6, 7, 8]), ('R', -1, [20, 19, 18, 17, 16])):
    a = J['upperarm01.' + s][0]; lp = loop_idx(c); cen = np.array([k * .150, a[1] + .004, a[2] - .042]); ang = np.unwrap([math.atan2((G[q] - cen)[2], -(G[q] - cen)[1]) for q in lp]); M = len(lp); an = (ang[0] + np.sign(ang[-1] - ang[0]) * np.arange(M) / M * TAU) * .7 + ang * .3; pts = []
    for x in an: d = unit(np.array([-k * (.06 + .20 * max(0, math.sin(x))), -math.cos(x), math.sin(x)])); h = last(T_all, cen, d, .16, .07); pts.append(h + d * .015)
    HOLE[s] = lp
    for q, p in zip(lp, even(np.array(pts), 1)): G[q] = p
inner = {(r, c) for r in range(r0 + 1, r1) for c in [*range(5, 8), *range(17, 20)]}; fixed = {(R - 1, c) for c in range(N)} | {(r0, c) for c in range(N)} | {x for s in HOLE for x in HOLE[s]}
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
for _ in range(3):                                         # the row under an armhole stays below its lower edge, or the plate folds over itself there
    for r in range(r0 - 1, 0, -1):
        for c in range(N):
            if G[r, c, 2] > G[r + 1, c, 2] - .020: G[r, c] = (G[r + 1, c] + G[r - 1, c]) / 2 + D[c] * .003
C = Cage(); ID = C.add(G) + np.arange(R * N).reshape(R, N)
for r in range(R - 1):
    for c in range(N):
        if r0 <= r < r1 and (4 <= c < 8 or 16 <= c < 20): continue
        c2 = (c + 1) % N; C.face([[ID[r, c], ID[r, c2], ID[r + 1, c2], ID[r + 1, c]]], 'black')
cv = np.array(C.v); nv = normals(cv, C.f); nv = nv if np.mean((nv[ID[3]] * D).sum(1)) > 0 else -nv
def border(loop, inward, w, h, mat, flip_, n=None):        # raised band along an open edge, turned in
    p, n = cv[loop], nv[loop] if n is None else n; a = C.add(p + inward * w * .35 + n * h); c_ = C.add(p + inward * w * .75 - n * .009); m_ = len(loop); L_ = [np.array(loop), a + np.arange(m_), c_ + np.arange(m_)]
    for x, y in zip(L_, L_[1:]): C.strip(x, y, mat, flip=flip_)
    C.crease(L_[0], .7); C.crease(L_[1], .5); return L_
nl = ID[-1]; cn = cv[nl].mean(0); border(nl, unit((cn - cv[nl]) * [1, 1, .2]), .010, .0040, 'edge', False)
for s in 'LR': lp = [ID[q] for q in HOLE[s]]; ce = cv[lp].mean(0); w_ = ce - cv[lp]; w_ -= nv[lp] * (w_ * nv[lp]).sum(1)[:, None]; ro = lambda q: unit(np.roll(q, 1, 0) + q * 1.2 + np.roll(q, -1, 0)); wi, no = ro(ro(unit(w_))), ro(ro(nv[lp])); no = unit(no - .45 * wi * ss(1.24, 1.20, cv[lp][:, 2])[:, None]); L_ = border(lp, wi, .011, .0045, 'edge', s == 'L', no); C.cap(L_[2], 'mail', flip=s == 'L', tip=ce + np.array([(1 if s == 'L' else -1) * .014, 0, 0]))      # even directions round the rim, or it folds over itself in the corners; the mail shirt fills the armhole
b = C.add(cv[ID[0]] - D * .0055 + [0, 0, -.0025]); C.strip(ID[0], b + np.arange(N), 'edge', flip=True); b2 = C.add(cv[ID[1]] - D * .0130 + [0, 0, .006]); C.strip(b + np.arange(N), b2 + np.arange(N), 'dark', flip=True); C.crease(ID[0], .8); C.crease(b + np.arange(N), .8); C.crease(ID[1], .35)
use = sorted({i for f in C.f for i in f}); mp = {a: b for b, a in enumerate(use)}; C.v = [C.v[i] for i in use]; C.f = [tuple(mp[i] for i in f) for f in C.f]; C.cr = {tuple(sorted((mp[a], mp[b]))): w for (a, b), w in C.cr.items() if a in mp and b in mp}
rim = np.vstack([cv[ID[0]]]); KR = cKDTree(np.vstack([rim * (1 - t) + np.roll(rim, -1, 0) * t for t in np.linspace(0, 1, 12)[:-1]]))
def plate(v, n):
    x, z = np.abs(v[:, 0]), v[:, 2]; f = -v[:, 1] - .03; h = grain(v, 11); e = KR.query(v)[0]; h += .0022 * ss(.0120, .0085, e) - .0012 * np.exp(-((e - .0145) / .0018) ** 2)      # rolled rim below
    side = np.abs(np.arctan2(v[:, 0], -(v[:, 1] + .030))); s_ = np.abs(side - 1.62) * .15; h += (z < 1.24) * (-.0022 * np.exp(-(s_ / .0016) ** 2) + .0012 * ss(.012, .008, s_) * (s_ > .002))      # where front and back plate meet
    y = np.abs(np.hypot(v[:, 0], z - 1.212) - .096); h += (np.abs(n[:, 1]) > .5) * .0010 * np.exp(-(y / .0040) ** 2)      # the raised seat of the disc
    h += (f > 0) * .0030 * np.exp(-(v[:, 0] / .010) ** 2) * ss(1.115, 1.09, z) + (f > 0) * .0040 * np.exp(-((x - .070) / .045) ** 2 - ((z - 1.255) / .045) ** 2); return v + n * h[:, None]
bp = part('Breast', C, 3, plate, ref=[0, -.03, 1.2]); BT = bp.tree()
# ==== discs: shallow shields that lie on the plates
hi_v, hi_f, hi_m, lo_v, lo_f, lo_m = [], [], [], [], [], []
for nm, y0, zc, rr in (('front', -1, 1.205, .0800), ('back', 1, 1.215, .0840)):
    M = 16; a = np.arange(M) / M * TAU; o = np.array([0, y0 * .5, zc]); pr = lambda x, z: BT.cast([x, y0 * .5, z], [0, -y0, 0], 1.)
    def on(rad, h, cir=a): P_ = [pr(rad * math.sin(q), zc + rad * math.cos(q)) for q in cir]; return np.array([p[0] + np.array([0, y0, 0]) * h for p in P_])
    seat = on(rr, 0); ys = seat[:, 1] * y0; flat = lambda r_, h: np.c_[r_ * np.sin(a), y0 * (np.interp(np.abs(np.sin(a)) * r_, [0, rr], [ys[[0, M // 2]].mean(), ys[[M // 4, 3 * M // 4]].mean()]) + h), zc + r_ * np.cos(a)]
    C = Cage(); r3 = on(rr, .0060); inner_ = flat(rr * .55, .0125); need = np.array([(q - pr(q[0], q[2])[0])[1] * y0 for q in inner_]); inner_[:, 1] += y0 * np.maximum(0, .0050 - need); i = C.grid([on(rr * 1.05, -.004), on(rr * 1.045, .0035), r3, inner_], 'discr', mats=['discr', 'discr', 'disca']); tip = np.array([0, inner_[:, 1].mean() + y0 * .0035, zc]); C.cap(i[-1], 'disca', tip=tip); C.crease(i[1], .6); C.crease(i[2], .6)
    ref_ = np.array([0, -y0 * .4, zc])
    if y0 < 0: cen = [np.mean([C.v[q] for q in f], 0) for f in C.f]; C.m = ['discb' if m == 'disca' and c_[0] > 0 else m for m, c_ in zip(C.m, cen)]
    def crackle(v, n, y0=y0): return v + n * (.0010 * noise(v[:, 0] * 90, v[:, 2] * 90, 21, 8) * (np.hypot(v[:, 0], v[:, 2] - zc) < rr * .95) - (y0 < 0) * .0016 * np.exp(-(v[:, 0] / .0014) ** 2) * (np.hypot(v[:, 0], v[:, 2] - zc) < rr * .97))[:, None]
    p = part('D', C, 3, crackle, ref=ref_, save=False)
    for A_, F_, M_, v, f, m in ((hi_v, hi_f, hi_m, p.v, p.f, p.m), (lo_v, lo_f, lo_m, p.lv, p.lf, p.lm)): o_ = sum(len(x) for x in A_); f = f.copy(); f[f >= 0] += o_; A_.append(v); F_.append(f); M_.append(m)
Part('Discs', np.vstack(hi_v), np.vstack(hi_f), np.concatenate(hi_m), np.vstack(lo_v), np.vstack(lo_f), np.concatenate(lo_m)).save()
# ==== girdle: four hoops, each over the next lower one, from under the breastplate to the hips
ZG = [1.112, 1.062, 1.014, .966, .918]; rows, ms = [], []; tilt = -.006 * fr ** 2 + .004 * bk
prof_ = [even(ring(z, 0), 3) for z in np.linspace(.90, 1.13, 13)]; rad = np.array([np.linalg.norm((r - [0, yc(z), 0])[:, :2], axis=1) for r, z in zip(prof_, np.linspace(.90, 1.13, 13))]); rad = np.maximum(rad, np.interp(np.linspace(.90, 1.13, 13), [.90, 1.0, 1.13], [.0, .0, .0])[:, None])
for _ in range(2): rad[1:-1] = (rad[:-2] + 2 * rad[1:-1] + rad[2:]) / 4
def at(z, off): i = np.clip((z - .90) / .23 * 12, 0, 11.999); k = int(i); q = rad[k] * (1 - i + k) + rad[k + 1] * (i - k); return np.array([0, yc(z), 0]) + D * (q + off)[:, None] + np.c_[0 * th, 0 * th, z + tilt]
for h in range(4):
    z0, z1 = ZG[h], ZG[h + 1]; rows += [at(z0 - .001, .0085), at(z0 - .010, .0125), at(z1 + .003, .0145)]; ms += ['gold'] * 3
rows += [at(ZG[-1] - .001, .0085), at(ZG[-1] + .014, .0010)]; ms[-1] = 'gold'; ms += ['dark']; C = Cage(); i = C.grid(rows, 'gold', mats=ms)
for h in range(4): C.crease(i[3 * h], .8); C.crease(i[3 * h + 1], .45); C.crease(i[3 * h + 2], .75)
C.crease(i[12], .8)
def hoops(v, n):
    z = v[:, 2] - np.interp(np.arctan2(v[:, 0], -(v[:, 1] + .033)) % TAU, np.r_[th, TAU], np.r_[tilt, tilt[0]]); h = grain(v, 31, 1.2); q = (np.interp(-z, -np.array(ZG), np.arange(5.)) % 1); out = (n * (v - [0, -.033, 1.0]))[:, :2].sum(1) > 0; h += out * (.0010 * np.exp(-((q - .78) / .05) ** 2) - .0010 * np.exp(-((q - .68) / .03) ** 2)); return v + n * h[:, None]
gp = part('Girdle', C, 3, hoops, ref=[0, -.033, 1.0]); GT = gp.tree()
for j in range(34):                                        # light rivets along the top hoop
    a = (j + .5) / 34 * TAU; d = np.array([math.sin(a), -math.cos(a), 0]); o = np.array([0, yc(1.03), 1.047 - .006 * max(0, math.cos(a)) ** 2]); h = GT.cast(o + d * .4, -d, .4); h and rivet(h[0], h[1] if h[1] @ d > 0 else -h[1], .0036)
# ==== collar: bronze, high, two rings, a turned lip, its foot under the plates
n_ = 18; a = np.arange(n_) / n_ * TAU; DD = np.c_[np.sin(a), -np.cos(a), 0 * a]; f = np.clip(-DD[:, 1], 0, 1); b_ = np.clip(DD[:, 1], 0, 1); c = np.array([0, -.026, 0]); zt = 1.3980 - .020 * f ** 1.5 - .001 * b_ + .008 * np.abs(DD[:, 0]) ** 3
rn = np.array([max(np.linalg.norm(last(SK, c + [0, 0, z], d_, .12, .06) - c - [0, 0, z]) for z in (q - .004, q + .004, q + .012)) for d_, q in zip(DD, zt)]); rn = np.convolve(np.r_[rn[-3:], rn, rn[:3]], [.1, .2, .4, .2, .1], 'same')[3:-3] + .0065; rn = np.clip(rn, .068, .088); np.savez(W / 'collar_rim.npz', a=a, r=rn, z=zt, c=c); print('neck ring radius mm', (1000 * rn[:10]).round(0)); BB = Tree(co, F)
row = lambda r, z: c + DD * (rn + r)[:, None] + np.array([0, 0, 1.]) * z[:, None]
def low_(r, dz, lift):                                     # rows that lie on neck and shoulders, inside the plates' neck edge
    q = row(r, zt - dz)
    for _ in range(4): h, t, _d = BB.near(q); nn = BB.N[t]; q += nn * np.maximum(-.004, lift - ((q - h) * nn).sum(1))[:, None]
    return q
C = Cage(); i = C.grid([low_(.016, .075, .0060), low_(.010, .052, .0100), row(.0070, zt - .034), row(.0040, zt - .032), row(.0010, zt - .010), row(.0062, zt - .0010), row(.0020, zt + .0030), row(-.0055, zt - .026)], 'gold', mats=['gold'] * 6 + ['dark']); C.crease(i[2], .8); C.crease(i[3], .7); C.crease(i[4], .5); C.crease(i[5], .5); C.crease(i[6], .5)
part('Collar', C, 3, lambda v, n: v + n * grain(v, 41)[:, None], ref=[0, -.02, 1.35])
f = pad(RIV.f); Part('Rivets', RIV.v, f, RIV.m).save()
if '--pic' in sys.argv:
    import shot; nm = ['Skin', 'Eye.L', 'Eye.R', 'Breast', 'Discs', 'Girdle', 'Collar', 'Rivets']
    for l in (0, 1): shot.save(shot.hcat([shot.small(shot.view(shot.parts(nm, l), shot.DIR[d], center=(0, -.03, 1.20), wide=.68, h=1500)) for d in ('front', 'qr', 'left', 'back')]), W / f'tmp/torso{l}.png')
