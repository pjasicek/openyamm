"""Step 1d: the studded tunic: a stiff leather body with armholes and a skirt, square tabs under the hem, raised studs. Parts Tunic, Tabs, Studs.
Cage on the skin; folds from the belt, a seam over the chest and grain are pushed into the detailed surface."""
from nb import *
B = np.load(W / 'body.npz'); J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((W / 'body_joints.json').read_text()).items()}; co, F = B['v'], B['f']; names = B['names'].tolist(); lab = np.array(names)[B['w'].argmax(1)]; arm = np.array([l.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')) for l in lab]); T_all, T_tor = Tree(co, F), Tree(co, F[~arm[F].all(1)])
N = 28; th = np.arange(N) / N * TAU; D = np.c_[np.sin(th), -np.cos(th), 0 * th]; BELT = 1.000; yc = lambda z: float(np.interp(z, [.70, .88, .95, 1.05, 1.2, 1.35], [.004, .006, .008, .004, -.006, -.010]))      # column 0 in front, 7 on his left
def ring(z, off, xm=.165):
    o = np.array([0, yc(z), z]); out = []
    for d in D: p = last(T_tor, o, d, .3, .12); p[0] = np.clip(p[0], -xm, xm); out.append(p + d * off)
    return np.array(out)
def even(r, it=2):
    for _ in range(it): r = (np.roll(r, 1, 0) + 2 * r + np.roll(r, -1, 0)) / 4
    return r
HEM = .712; Z = [HEM, .760, .820, .880, .940, .980, 1.020, 1.065, 1.115, 1.165]; rows = []; base = ring(.93, .014); r0_ = np.linalg.norm((base - [0, yc(.93), 0])[:, :2], axis=1); r0_ = even(r0_[:, None], 3)[:, 0]
for z in Z:
    if z < .945: hx, hf, hb = (float(np.interp(z, [HEM, .76, .82, .88, .94], q)) for q in ([.1805, .1800, .1790, .1755, .1660], [.022, .019, .014, .008, .002], [.020, .018, .014, .008, .002])); w = r0_ * (D[:, 0] ** 2 * hx / r0_[7] + D[:, 1] ** 2) + D[:, 1] ** 2 * np.where(D[:, 1] < 0, hf, hb) + .0190 * float(ss(.90, .77, z)) * np.exp(-((np.degrees(np.arctan2(np.abs(D[:, 0]), -D[:, 1])) - 47) / 23) ** 2); rows.append(np.c_[np.clip(D[:, 0] * w, -hx - .0015, hx + .0015), D[:, 1] * w, np.full(N, z)] + [0, yc(.93), 0])      # nearly straight down; in the bind pose the splayed legs stand out of it, in every clip the panels lie on them
    else: rows.append(even(ring(z, float(np.interp(z, [.93, .98, 1.02, 1.07], [.014, .010, .010, .013]))), 2) + D * [1, 0, 0] * np.abs(D[:, :1]) * float(np.interp(z, [.98, 1.02, 1.065, 1.115, 1.165], [.0135, .0135, .011, .007, .003])))      # the sprite's broad waist
neck = []
for d in D: x, y = .098 * d[0], -.020 + (.080 if d[1] < 0 else .074) * d[1]; t = T_all.rays([x, y, 1.42 if abs(d[0]) > .55 else 1.38], [0, 0, -1], .3); neck.append([x, y, min((1.42 if abs(d[0]) > .55 else 1.38) - t[0][0], 1.372) + .010])
neck = np.array(neck); f_ = D[:, 1] < -.6; neck[:, 2] = np.where(f_, np.minimum(neck[:, 2], 1.338), neck[:, 2]); neck = even(neck, 2)
CAP = 5; top = rows[-1]
for i in range(1, CAP + 1):
    t = i / (CAP + 1); q = top * (1 - t) + neck * t; out = []
    for p, d in zip(q, D): n = unit(d * (1 - t) + np.array([0, 0, 1.]) * (t * .9)); h = last(T_all, p - n * .06, n, .20); out.append((h if h is not None else p) + n * .013)
    rows.append(np.array(out))
rows.append(neck); G = np.array(rows); R = len(G)
# armholes: 5 quads wide (columns 5 to 10 on his left), 4 rows high; they lie on the shoulder, inside the arm
r0, r1 = len(Z) - 1, len(Z) + 3; HOLE = {}
def loop_idx(c): return [(r, c[0]) for r in range(r0, r1)] + [(r1, k) for k in c[:-1]] + [(r, c[-1]) for r in range(r1, r0, -1)] + [(r0, k) for k in c[:0:-1]]
for s, k, c in (('L', 1, [5, 6, 7, 8, 9, 10]), ('R', -1, [23, 22, 21, 20, 19, 18])):
    a = J['upperarm01.' + s][0]; lp = loop_idx(c); cen = np.array([k * .150, a[1] + .004, a[2] - .048]); ang = np.unwrap([math.atan2(*(G[r, q] - cen)[[2]], -(G[r, q] - cen)[1]) for r, q in lp]); M = len(lp); an = (ang[0] + np.sign(ang[-1] - ang[0]) * np.arange(M) / M * TAU) * .7 + ang * .3; pts = []
    for x in an: d = unit(np.array([-k * (.06 + .20 * max(0, math.sin(x))), -math.cos(x), math.sin(x)])); h = last(T_all, cen, d, .16, .07); pts.append(h + d * .014)
    HOLE[s] = lp; A0 = even(np.array(pts), 1)
    for (r, q), p in zip(lp, A0): G[r, q] = p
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
        t = (r - r0) / (R - 1 - r0); n = unit(D[c] * (1 - t) + np.array([0, 0, 1.]) * t * .9); h = last(T_all, G[r, c] - n * .06, n, .2); G[r, c] = h + n * .013 if h is not None and np.linalg.norm(h - G[r, c]) < .05 else G[r, c]
C = Cage(); ID = C.add(G) + np.arange(R * N).reshape(R, N)
for r in range(R - 1):
    for c in range(N):
        if r0 <= r < r1 and (5 <= c < 10 or 18 <= c < 23): continue
        c2 = (c + 1) % N; C.face([[ID[r, c], ID[r, c2], ID[r + 1, c2], ID[r + 1, c]]], 'tunic')
# borders: a sewn copper-brown rim round neck and armholes (raised, turned in), the hem turned in
cv = np.array(C.v); nv = normals(cv, C.f); nv = nv if np.mean((nv[ID[4]] * D).sum(1)) > 0 else -nv
def border(loop, inward, w, h, mat, flip_, cr=True):
    """raised band along an open edge: out, over, in. inward: direction from the edge into the opening, per point."""
    p = cv[loop]; n = nv[loop]; a = C.add(p + inward * w * .35 + n * h); b = C.add(p + inward * w + n * h * .2); c_ = C.add(p + inward * w * .55 - n * .009); m_ = len(loop); L_ = [np.array(loop), a + np.arange(m_), b + np.arange(m_), c_ + np.arange(m_)]
    for x, y in zip(L_, L_[1:]): C.strip(x, y, mat, flip=flip_)
    C.crease(L_[0], .7) if cr else 0; return L_
nl = ID[-1]; cn = cv[nl].mean(0); border(nl, unit((cn - cv[nl]) * [1, 1, .2]), .010, .0045, 'rim', False)
for s in 'LR': lp = [ID[r, q] for r, q in HOLE[s]]; ce = cv[lp].mean(0); w_ = ce - cv[lp]; w_ -= nv[lp] * (w_ * nv[lp]).sum(1)[:, None]; L_ = border(lp, unit(w_), .011, .0050, 'rim', s == 'L'); C.cap(L_[3], 'dark', flip=s == 'L', tip=ce - np.array([(1 if s == 'L' else -1) * .030, 0, 0]))      # and a dark sheet behind the armhole, so nobody looks into the empty trunk
b = C.add(cv[ID[0]] * [1, 1, 1] - D * .0050 + [0, 0, -.0008]); C.strip(ID[0], b + np.arange(N), 'rim', flip=True); b2 = C.add(cv[ID[1]] - D * .0050); C.strip(b + np.arange(N), b2 + np.arange(N), 'dark', flip=True); b4 = C.add(cv[ID[2]] - D * .0050); C.strip(b2 + np.arange(N), b4 + np.arange(N), 'dark', flip=True); C.cap(b4 + np.arange(N), 'dark', flip=True, tip=np.array([0, yc(.93), .900]));      # a dark ceiling over the thighs, so nobody looks up into the empty trunk
C.crease(ID[0], .9); C.crease(b + np.arange(N), .9); C.crease(b4 + np.arange(N), 1.)
use = sorted({i for f in C.f for i in f}); mp = {a: b for b, a in enumerate(use)}; C.v = [C.v[i] for i in use]; C.f = [tuple(mp[i] for i in f) for f in C.f]; C.cr = {(min(mp[a], mp[b]), max(mp[a], mp[b])): w for (a, b), w in C.cr.items()}
ang_ = lambda v: np.degrees(np.arctan2(v[:, 0], -(v[:, 1] - .004)))
def ridge(v, n, pts, amp, w, side=1, root=.10):
    """A fold from (angle, height) to (angle, height): a ridge with a furrow beside it, fading out."""
    p = spline(np.c_[np.array(pts, float) * [.0027, 1], np.zeros(len(pts))], 40)[:, :2]; q = np.c_[ang_(v) * .0027, v[:, 2]]; d = q[:, None] - p[None]; e = np.hypot(d[..., 0], d[..., 1]); i = e.argmin(1); e = e.min(1); tn = unit(np.gradient(p, axis=0)); g = q - p[i]; sg = np.sign(g[:, 0] * tn[i, 1] - g[:, 1] * tn[i, 0]) * side * e; u = i / 39; a = amp * .001 * ss(0, root, u + .02) * (1 - u) ** .75; w = w * .001 * (1 + .5 * u); return a * (np.exp(-(sg / w) ** 2) - .5 * np.exp(-((sg - 1.9 * w) / (1.1 * w)) ** 2))
def leather(v, n):
    z = v[:, 2]; a = ang_(v); h = np.zeros(len(v)); tor = (z > HEM - .01) & (np.abs((n * v).sum(1)) > -1); front = v[:, 1] < 0
    for x0, x1, z1, amp, w, s in ((-60, -46, 1.095, 7, 9, 1), (-34, -30, 1.055, 5.5, 8, -1), (24, 19, 1.050, 5, 8, 1), (44, 52, 1.085, 7, 9, -1), (72, 66, 1.065, 5, 9, 1), (100, 94, 1.10, 5.5, 9, -1), (126, 131, 1.07, 5, 9, 1), (152, 148, 1.105, 5.5, 10, -1), (176, 180, 1.06, 4.5, 9, 1), (-158, -152, 1.10, 5.5, 10, 1), (-132, -137, 1.065, 5, 9, -1), (-104, -98, 1.095, 5.5, 9, 1), (-80, -84, 1.06, 4.5, 8, -1)): h += ridge(v, n, [(x0, BELT + .022), ((x0 + x1) / 2 + 2 * s, (BELT + .022 + z1) / 2), (x1, z1)], amp, w, s)      # drawn in by the belt
    for k in (1, -1):
        for pts, amp, w, s in (([(66, 1.185), (54, 1.160), (42, 1.150)], 4.5, 9, 1), ([(72, 1.165), (64, 1.128), (57, 1.095)], 5, 9, -1), ([(112, 1.185), (126, 1.165), (140, 1.155)], 5, 9, -1), ([(106, 1.165), (115, 1.125), (122, 1.09)], 5, 9, 1)): h += ridge(v, n, [(x * k, y) for x, y in pts], amp, w, s * k)
    kz = np.clip((BELT - .03 - z) / .25, 0, 1) * (z < BELT - .02); r = np.radians(a); h += .0075 * kz ** .8 * ((.6 * np.cos(6 * r + .5 + .4 * np.sin(2 * r)) + .35 * np.cos(9 * r + 2)) * (1 - .6 * np.sin(r) ** 8) + .1)                        # the skirt hangs in shallow waves
    h += .0070 * np.exp(-((z - BELT - .040) / .016) ** 2) * (.75 + .25 * np.sin(r * 5 + 1)) * (1 - .4 * front)                                                                                          # bags over the belt
    sm = 1.185 - .030 * np.abs(np.sin(r)) ** 1.5 + .012 * np.cos(r); band = (z > HEM + .012)
    for zz, wd in ((np.where(front, 1.155 + .022 * np.cos(r) ** 2, 1.165), .0016), (HEM + .070, .0014)): h += -.0014 * np.exp(-((z - zz) / wd) ** 2) + .0011 * np.exp(-((z - zz - .0052) / .0030) ** 2) - .0006 * np.exp(-((z - zz - .010) / .0009) ** 2) * (np.sin(a * 5.2) > -.2)                                       # sewn seams: over the chest and above the hem, with stitches
    for x in (90, -90): h += (-.0014 * np.exp(-((a - x) / .9) ** 2) + .0009 * np.exp(-((np.abs(a - x) - 2.6) / 1.4) ** 2)) * (z < 1.16)
    h += .0017 * noise(v[:, 0] * 40 + v[:, 1] * 25, z * 38, 9, 7) + .0006 * noise(v[:, 0] * 190 + v[:, 1] * 150, z * 200, 19, 9) + .00030 * noise(v[:, 0] * 420, v[:, 1] * 420 + z * 430, 23, 9)      # worn hide
    quiet = ss(.012, .024, np.abs(z - BELT)); n = np.where((z < .895)[:, None], unit((v - [0, .004, 0]) * [1, 1, 0]), n); return v + n * (h * quiet * tor)[:, None]
Tp = part('Tunic', C, 3, leather, ref=[0, 0, 1.0]); np.savez(W / 'tunic_grid.npz', grid=np.array([[mp.get(i, -1) for i in r] for r in ID]), hem=HEM, belt=BELT); tt = Tp.tree(); lt = Tree(Tp.lv, Tp.lf)
# ---- tabs: square leather pieces of different width, cut into the hem
C = Cage(); TAB = [(0, 25, .632), (37, 20, .645), (73, 19, .638), (109, 19, .647), (145, 20, .636), (180, 21, .643), (-145, 20, .638), (-109, 19, .645), (-73, 19, .636), (-37, 20, .647)]; TB = []
for a0, wd, zb in TAB:
    rows = []; a = np.radians(a0 + np.array([-.5, 0, .5] if wd > 15.5 else [-.5, .5]) * wd); 
    for z in (HEM + .016, HEM - .0015, (HEM + zb) / 2 - .01, zb):
        row = []
        for x in a: d = np.array([math.sin(x), -math.cos(x), 0]); p = np.array([0, yc(.93), max(z, HEM + .004)]); t = tt.rays(p, d, .4)[0][0]; k = max(0, HEM - z); row.append(np.array([0, yc(.93), z]) + d * (t - (.0088 if z > HEM else .0022) + .02 * min(k, .035)))
        rows.append(row)
    rows = np.array(rows); o_ = unit(np.array([math.sin(math.radians(a0)), -math.cos(math.radians(a0)), 0])); f_, b_ = C.grid(rows, 'tunic', closed=False), C.grid(rows - o_ * .0046, 'dark', closed=False, flip=True); rim = [*f_[:, 0], *f_[-1, 1:], *f_[-2::-1, -1]]; rb = [*b_[:, 0], *b_[-1, 1:], *b_[-2::-1, -1]]; C.strip(rim, rb, 'rim', closed=False); C.crease(rim, 1., False); C.crease(rb, 1., False); [C.cr.__setitem__((min(x, y), max(x, y)), 1.) for x, y in ((f_[-1, 0], b_[-1, 0]), (f_[-1, -1], b_[-1, -1]))]; TB.append((a0, wd, zb))
def edge_(v, n):
    a = ang_(v); h = np.zeros(len(v))
    for a0, wd, zb in TB: q = (a - a0 + 180) % 360 - 180; on = np.abs(q) < wd * .5 + .2; e = np.minimum((wd * .5 - np.abs(q)) * .0030, v[:, 2] - zb); h += on * (.0011 * ss(.0090, .0075, e) - .0008 * np.exp(-((e - .0100) / .0010) ** 2))
    n = np.where(((n * (v - [0, .004, 0]) * [1, 1, 0]).sum(1) < -.02)[:, None], n * 0, n); return v + n * (h + .0007 * noise(v[:, 0] * 60 + v[:, 1] * 50, v[:, 2] * 60, 29) + .0003 * noise(v[:, 0] * 380, v[:, 1] * 350 + v[:, 2] * 400, 31, 8))[:, None]
Tb = part('Tabs', C, 3, edge_, orient=False)
nn = normals(Tb.v, Tb.f); m_ = Tb.m == 'tunic'; c_ = Tb.v[Tb.f[m_]].mean(1); g_ = nn[Tb.f[m_][:, 0]]; 
if np.mean((g_ * (c_ - [0, yc(.93), 0]) * [1, 1, 0]).sum(1)) < 0: Tb.f, Tb.lf = flip(Tb.f), flip(Tb.lf); Tb.save()
tb = Tb.tree()
# ---- studs: domes, six-sided in the game mesh
hi, lo = Cage(), Cage(); ST = []
def stud(p, n, r, h=.62, m='stud'):
    t, u, w = frame(n, [0, 0, 1] if abs(n[2]) < .9 else [0, 1, 0]); a = np.arange(14) / 14 * TAU; rw = [p + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r * s + t * k * r * h for s, k in ((1.06, -.5), (1.0, .10), (.90, .46), (.70, .76), (.38, .95))]; i = hi.grid(rw, m); hi.cap(i[-1], m, tip=p + t * r * h)
    a = np.arange(4) / 4 * TAU; i = lo.add(p + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r * 1.10 - t * .0010); lo.cap(np.arange(i, i + 4), m, tip=p + t * r * h * 1.04)
def on_tunic(a, z, r, t=None, lift=.0004):
    if .84 < z < .97:                                      # clear of the strap: moved aside if a little is enough, else left out
        q = np.interp((a + 112) % 360 - 112, KZ[:, 0], KZ[:, 1]); need = r * 1.06 + .0082 + .004; s_ = 1 if z >= q else -1
        if abs(z - q) < need: z = q + s_ * need
        if abs(z - (.938 if z > .905 else .868)) > .011 or z > .962: return
    x = math.radians(a); d = np.array([math.sin(x), -math.cos(x), 0]); o = np.array([0, yc(z), z]) if z < 1.2 else np.array([0, -.004, z]); h = (t or tt).cast(o + d * .4, -d, .4)
    if h is None: return
    n = h[1] if h[1] @ d > 0 else -h[1]; stud(h[0] + n * lift, unit(n * .6 + d * .4 if z < 1.2 else n), r); ST.append((a, z))
def arc(z, n, half):
    """n angles at even distances round the body, starting in the middle of the front (half: half a step beside it)."""
    a = np.radians(np.arange(361.)); d = np.c_[np.sin(a), -np.cos(a), 0 * a]; t = tt.rays(np.array([0, yc(z), z]) + d * .4, -d, .4)[0]; p = d * (.4 - t)[:, None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return np.interp((np.arange(n) + .5 * half) / n * l[-1], l, np.arange(361.))
for z, az in ((1.075, arc(1.075, 14, 0)), (1.122, [x for x in arc(1.122, 14, 1) if min(abs(x - 90), abs(x - 270)) > 16]), (.938, arc(.938, 14, 1)), (.868, arc(.868, 14, 0)), (.800, arc(.8, 14, 1)), (HEM + .018, [0, 25, 48, 73, 97, 121, 145, 180, -145, -121, -97, -73, -48, -25])):
    for a in az: on_tunic(a, z, .0072 if not (a == 0 and z < .75) else .0105)
def on_chest(x, z, s, r=.0072):
    h = tt.cast([x, s * .5, z], [0, -s, 0], .6)
    if h is not None: n = h[1] if h[1][1] * s > 0 else -h[1]; stud(h[0] + n * .0004, n, r)
for z, xs in ((1.200, (0, .052, .104)), (1.245, (.027, .078, .122)), (1.288, (0, .050, .096)), (1.318, (.030, .072))):
    for x in xs:
        for k in ((1, -1) if x else (1,)): on_chest(k * x, z, -1)
for z, xs in ((1.172, (0, .050, .100)), (1.217, (.026, .076, .122)), (1.262, (0, .052, .102)), (1.306, (.027, .076)), (1.340, (0, .050))):
    for x in xs:
        for k in ((1, -1) if x else (1,)): on_chest(k * x, z, 1)
for a0, wd, zb in TB:
    if wd > 14.5: on_tunic(a0, (zb + HEM) / 2 - .008, .0064, tb)
f = pad(hi.f); Part('Studs', hi.v, f, hi.m, lo.v, pad(lo.f), lo.m).save(); print('studs', len(lo.f) // 4)
if '--pic' in sys.argv: import shot; ms = shot.parts(['Tunic', 'Tabs', 'Studs']); shot.save(shot.vcat([shot.hcat([shot.small(shot.view(q, shot.DIR[d], box=(-.26, .26, .60, 1.42) if d not in ('q',) else None, h=1500)) for d in ('front', 'left', 'back', 'q')]) for q in (ms, shot.parts(['Tunic', 'Tabs', 'Studs'], True))]), W / 'tmp/tunic.png')
