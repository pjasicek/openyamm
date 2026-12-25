"""Step 1d: the helmet: smooth round dome, gold band with four prongs, narrow cheek pieces, neck guard of gold scales, the ribbed crest on its gold rail; and the mail collar on the neck.
Parts Dome, Band, Prongs, Cheek.L/R, Guard, Rail, Crest, Collar. Measured on references_design/head_front.png (1963 px per metre, eyes at 511) and head_left.png (2093 px per metre, nose at 233, eyes at 481)."""
from nb import *
d = np.load(W / 'skin_cage.npz'); EZ, Y0 = float(d['EZ']), float(d['Y0']); SK = load('Skin').tree(); B = np.load(W / 'body.npz'); BT = Tree(B['v'], B['f']); HY = Y0 + .1165; RX, RY = .0845, .1015; SUP = lambda a: (np.abs(np.sin(a)) ** 2.35 + np.abs(np.cos(a)) ** 2.35) ** (-1 / 2.35); RIM = EZ + .0215; print('eyes', EZ, 'nose', Y0)
DROP = lambda a: -.0075 * (1 - np.cos(a))                 # the rim: a little lower behind; a: 0 in front, + to his left
def ring(n, z, sx, sy=None, a=None, zf=None): a = np.arange(n) / n * TAU if a is None else a; sy = sx if sy is None else sy; sx, sy = sx * SUP(a), sy * SUP(a); return np.c_[np.sin(a) * RX * sx, HY - np.cos(a) * RY * sy, z + (DROP(a) if zf is None else zf)]
sk = load('Skin').v; hd = sk[sk[:, 2] > EZ + .02]; e = np.sqrt((hd[:, 0] / RX) ** 2 + ((hd[:, 1] - HY) / RY) ** 2) / SUP(np.arctan2(hd[:, 0] / RX, -(hd[:, 1] - HY) / RY)); fh = np.abs(hd[:, 2] - RIM - .008) < .004; print('forehead at the band', e[fh].max().round(3)); print('skull inside the dome: widest share', e.max().round(3), 'crown', hd[:, 2].max().round(4)); N = 16
# ---- dome
TOP = EZ + .1235; H = TOP - RIM; C = Cage(); u = np.radians([4, 24, 43, 61, 77]); i = C.grid([ring(N, RIM + H * math.sin(x), math.cos(x) ** .92, zf=DROP(np.arange(N) / N * TAU) * (1 - math.sin(x))) for x in u], 'plate1'); C.cap(i[-1], 'plate1', tip=[0, HY, TOP])
beat = lambda v, sd: .00035 * noise(v[:, 0] * 50 + v[:, 1] * 40, v[:, 2] * 46, sd, 7) + .00012 * noise(v[:, 0] * 170, v[:, 1] * 150 + v[:, 2] * 160, sd + 1, 8)
dm = part('Dome', C, 4, lambda v, n: v + n * beat(v, 3)[:, None], ref=[0, HY, EZ]); dt = dm.tree()
# ---- band
C = Cage(); b = [(-.0010, .955), (-.0030, 1.040), (.0, 1.062), (.0165, 1.060), (.0195, 1.040), (.0200, .985)]; i = C.grid([ring(N, RIM + z, s) for z, s in b], 'gold', mats=['dark', 'gold', 'gold', 'gold', 'gold']); C.cap(i[0], 'dark', flip=True, tip=[0, HY, RIM + .010]); [C.crease(i[j], w) for j, w in ((1, .4), (2, .4), (3, .4), (4, .5))]; bp = part('Band', C, 4, lambda v, n: v + n * (beat(v, 7) + .0009 * np.exp(-((np.abs(v[:, 2] - RIM - .0083 - DROP(np.arctan2(v[:, 0], -(v[:, 1] - HY)))) - .0068) / .0012) ** 2) * ((n * (v - [0, HY, 0]) * [1, 1, 0]).sum(1) > .3 * np.hypot(v[:, 0], v[:, 1] - HY)))[:, None], ref=[0, HY, EZ]); bt = bp.tree(); RIV = Cage()
def rivet(p, n, r, h=.6, m='gold'):
    t, u, w = frame(n, [0, 0, 1] if abs(n[2]) < .9 else [0, 1, 0]); a = np.arange(10) / 10 * TAU; i = RIV.grid([np.asarray(p) + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r * s + t * k * r * h for s, k in ((1.05, -.4), (.97, .25), (.72, .75), (.36, .95))], m); RIV.cap(i[-1], m, tip=np.asarray(p) + t * r * h)
def hit(t, o, d_, far=.3): d_ = unit(d_); return t.cast(np.asarray(o, float) + d_ * far, -d_, far)
for a in np.radians([0, 52, 78, 104, 130, 155, 180, -155, -130, -104, -78, -52]): h = hit(bt, [0, HY, RIM + .0085 + float(DROP(a))], [math.sin(a), -math.cos(a), 0]); rivet(h[0], h[1], .0040)
# ---- prongs: like short antlers, each from a small block on the band
C = Cage()
for k in (1, -1):
    for x0, pts, r in ((.0185, [(0, 0, 0), (.0040, .0010, .015), (.0100, .0045, .030), (.0085, .0050, .046), (.0020, .0010, .0600)], .0062), (.0510, [(0, 0, 0), (.0050, .0010, .011), (.0090, .0030, .022), (.0075, .0030, .034), (.0025, .0005, .0440)], .0050)):
        a = math.asin(x0 / (RX * 1.06)); f = np.array([k * math.sin(a), -math.cos(a) * RY / RX, 0]); f = unit(f); sd = np.array([k * math.cos(a), math.sin(a), 0]); o = np.array([0, HY, RIM + .0085 + float(DROP(a))]); o = hit(bt, o, [k * x0, -RY * 1.066 * math.cos(a), 0])[0]; path = np.array([o + sd * p + f * (q + .001) + [0, 0, z] for p, q, z in pts]); rad = r * np.array([1.0, .92, .72, .46]); g = np.arange(5) / 5 * TAU; rows = []
        for j in range(4): t = path[j + 1] - path[max(j - 1, 0)]; _, u_, w_ = frame(t, f); rows.append(path[j] + (np.outer(np.cos(g), u_) + np.outer(np.sin(g), w_)) * rad[j])
        j0 = len(C.f); i = C.grid(rows, 'gold'); C.cap(i[-1], 'gold', tip=path[-1]); fs = C.f[j0:]; V_ = np.array(C.v)
        if volume(V_, fs, path[:3].mean(0)) < 0: C.f[j0:] = [q[::-1] for q in fs]
        rivet(o + f * .0060 - [0, 0, .001], f, .0042)
part('Prongs', C, 3, lambda v, n: v + n * beat(v, 9)[:, None], orient=False)
# ---- cheek pieces: narrow gold straps from the band to the jaw
for s, k in (('L', 1), ('R', -1)):
    rows = []
    for z, am, hw in ((.0230, 67, 9.2), (-.020, 67, 9.0), (-.060, 63, 8.8), (-.084, 60.5, 7.6), (-.0945, 59.5, 4.0)):
        row = []
        for u_ in (-1, 0, 1):
            a = math.radians(am + hw * u_); d_ = np.array([k * math.sin(a), -math.cos(a) * 1.0, 0]); o = np.array([0, HY, EZ + z]); h = hit(SK, o, d_, .16); r = (.16 - h[3]) if h else .08; r = max(r + .0065, np.interp(z, [-.10, -.03, .02], [.080, .081, .0865])); row.append(o + d_ * (r + (.0016 if u_ == 0 else 0)))
        rows.append(row)
    C = Cage(); rows = np.array(rows); of = unit(np.array([k * math.sin(1.13), -math.cos(1.13), 0])); i = C.grid(rows, 'gold', closed=False); j = C.grid(rows - of * .0042, 'dark', closed=False, flip=True); rim = [*i[:, 0], *i[-1, 1:], *i[-2::-1, -1]]; rb = [*j[:, 0], *j[-1, 1:], *j[-2::-1, -1]]; C.strip(rim, rb, 'gold', closed=False); C.crease(rim, .6, False); C.crease(rb, .6, False); f0 = np.array(C.f[:8]); V_ = np.array(C.v); nn = np.cross(V_[f0[:, 1]] - V_[f0[:, 0]], V_[f0[:, 3]] - V_[f0[:, 0]])
    if (nn @ of).mean() < 0: C.f = [q[::-1] for q in C.f]
    from scipy.spatial import cKDTree
    rl = np.array([C.v[x] for x in rim]); KR = cKDTree(np.vstack([rl[:-1] * (1 - t) + rl[1:] * t for t in np.linspace(0, 1, 20)])); cp = part('Cheek.' + s, C, 4, lambda v, n: v + n * (beat(v, 11) + .0010 * ss(.0045, .0030, KR.query(v)[0]) * ((n @ of) > .3))[:, None], orient=False); ct = cp.tree()
    for z in (.008, -.036, -.080): a = math.radians(np.interp(z, [-.0945, -.060, -.02], [60, 63, 67])); h = hit(ct, [0, HY, EZ + z], [k * math.sin(a), -math.cos(a), 0]); h and rivet(h[0], h[1] * np.sign(h[1] @ of), .0036)
# ---- neck guard: seven rows of square scales from behind the cheek pieces round the back; a lining closes it inside
K_ = 15; A0 = math.radians(75); a = np.linspace(A0, TAU - A0, K_); ZB = lambda a: EZ - .0800 - .0110 * np.clip(np.cos(a) + .10, 0, 1) + .0190 * np.clip(-np.cos(a) + .15, 0, 1); ZT_ = lambda a: RIM + .004 + DROP(a); NR = 7
rad_ = lambda t, a: np.c_[np.sin(a) * (RX * SUP(a) * .975 + .0190 * t ** 1.5), HY - np.cos(a) * (RY * SUP(a) * .985 + .0190 * t ** 1.5), ZT_(a) * (1 - t) + ZB(a) * t]; nrm = np.c_[np.sin(a), -np.cos(a), 0 * a]; rows = []
for r in range(NR): t0, t1 = r / NR, (r + 1.0) / NR; rows += [rad_(t0, a) + nrm * .0008, rad_(t1, a) + nrm * .0046]
rows += [rad_(1.0, a) - nrm * .0050 + [0, 0, .0004], rad_(.5, a) - nrm * .0095, rad_(.02, a) - nrm * .0060]; C = Cage(); i = C.grid(np.array(rows), 'gold', closed=False, mats=['gold'] * (2 * NR) + ['dark'] * 2)
for c_, fl in ((0, False), (K_ - 1, True)):                # the front edges are closed
    o_ = [int(i[r, c_]) for r in range(2 * NR + 3)]; md, tp = o_[2 * NR + 1], o_[2 * NR + 2]; e_ = o_[:2 * NR + 1:2]; f = [(o_[2 * r], o_[2 * r + 1], o_[2 * r + 2]) for r in range(NR)] + [(e_[r], e_[r + 1], tp if r < 3 else md) for r in range(NR)] + [(e_[3], md, tp)]; C.face([q[::-1] for q in f] if fl else f, 'gold')
[C.crease(i[r], .9, False) for r in range(2 * NR + 1)]; ref_ = np.array([0, HY, EZ - .04])
def scales(v, n):
    a_ = np.mod(np.arctan2(v[:, 0], -(v[:, 1] - HY)), TAU); t = (ZT_(a_) - v[:, 2]) / (ZT_(a_) - ZB(a_)) * NR; r = np.floor(np.clip(t, 0, NR - 1e-3)); w = (TAU - 2 * A0) / 21; u_ = (a_ - A0) / w + .5 * (r % 2); u_ = u_ - np.floor(u_); f = t - r; out = (n * (v - ref_) * [1, 1, 0]).sum(1) > 0; e_ = np.minimum(u_, 1 - u_); corner = np.hypot(np.maximum(.16 - e_, 0) / .16, np.maximum(f - .86, 0) / .14)
    return v + n * (out * (-.0030 * ss(.07, .02, e_) - .0022 * ss(.7, 1.1, corner) * (f > .8) + .0010 * ss(.14, .07, e_) * ss(.02, .07, e_) + .0004 * noise(r * 3.1 + np.floor((a_ - A0) / w + .5 * (r % 2)) * 1.7, r * 2.3, 21, 5)))[:, None]
part('Guard', C, 4, scales, ref=ref_)
# ---- crest: rail and feathers in the middle plane
R_ = lambda px, py: np.array([0, Y0 + (px - 233) / 2093, EZ - (py - 481) / 2093]); RAIL = np.array([R_(*p) for p in ((286, 158), (340, 170), (405, 183), (480, 190), (562, 205), (640, 250), (694, 322), (718, 420), (723, 492), (720, 545), (724, 588))])
path = spline(RAIL, 14); tg = unit(np.gradient(path, axis=0)); up_ = np.c_[0 * tg[:, 0], -tg[:, 2], tg[:, 1]]; up_ *= np.sign((up_ * (path - [0, HY, EZ])).sum(1))[:, None]; X_ = np.array([1., 0, 0]); C = Cage(); i = C.grid([np.array([p + X_ * .0110, p + n * .0042, p - X_ * .0110, p - n * .0042]) for p, n in zip(path, up_)], 'gold'); C.cap(i[0], 'gold', flip=True); C.cap(i[-1], 'gold')
c = path[-1] + [0, .000, -.006]; g = np.arange(6) / 6 * TAU; j = C.grid([c + np.c_[np.cos(g) * r, np.sin(g) * r, np.full(6, z)] for r, z in ((.0050, .0062), (.0080, 0), (.0050, -.0062))], 'gold'); C.cap(j[0], 'gold', flip=True); C.cap(j[-1], 'gold')
a0 = path[np.abs(path[:, 1] - R_(452, 0)[1]).argmin()] - up_[np.abs(path[:, 1] - R_(452, 0)[1]).argmin()] * .001; h = hit(dt, [0, a0[1], EZ + .05], [0, 0, 1], .2); nn = h[1] if h[1][2] > 0 else -h[1]; g = np.arange(8) / 8 * TAU; ax = unit(nn * .35 + [0, 0, .65]); _, u_, w_ = frame(ax, [0, 1, 0]); L_ = np.linalg.norm(a0 + [0, .004, .002] - h[0]); print('post length', round(float(L_), 4)); q_ = lambda r, t: h[0] * (1 - t) + (a0 + [0, .006, .001]) * t + (np.outer(np.cos(g), u_) + np.outer(np.sin(g), w_)) * r; j = C.grid([q_(.0175, -.25), q_(.0165, .12), q_(.0098, .32), q_(.0095, .70), q_(.0135, .82), q_(.0135, 1.02)], 'gold'); C.cap(j[-1], 'gold'); [C.crease(j[r], .5) for r in (1, 4, 5)]
b_ = 0
def fix(C, parts_):                                        # each closed piece faces outwards for itself
    V_ = np.array(C.v)
    for s_, e_ in parts_:
        fs = C.f[s_:e_]
        if volume(V_, fs) < 0: C.f[s_:e_] = [q[::-1] for q in fs]
n1 = 13 * 4 + 8; n2 = n1 + 12 + 12; fix(C, ((0, n1), (n1, n2), (n2, len(C.f)))); part('Rail', C, 3, lambda v, n: v + n * beat(v, 13)[:, None], orient=False)
NF = 19                                                    # single straight stiff ribs, spread like spokes; between them the edge is cut in deep, so it reads as a saw
fine = spline(RAIL[:-1], 401); fl_ = np.linalg.norm(fine[-1] - fine[0]); tg = unit(np.gradient(fine, axis=0)); up_ = np.c_[0 * tg[:, 0], -tg[:, 2], tg[:, 1]]; up_ *= np.sign((up_ * (fine - [0, HY, EZ])).sum(1))[:, None]; at_ = lambda u, a: np.stack([np.interp(np.asarray(u) * 400, np.arange(401), a[:, k]) for k in range(3)], -1)
lean = lambda u: np.radians(np.interp(u, [0, .10, .22, .40, .70, 1.], [-40, -34, -20, -4, 4, 22])); LEN = lambda u: np.interp(u, [0, .045, .10, .16, .24, .34, .50, .72, .90, 1.], [.002, .017, .036, .054, .0720, .0790, .0760, .0670, .0510, .0310])
def spoke(u): d_ = at_(u, up_) * np.cos(lean(u))[..., None] + at_(u, tg) * np.sin(lean(u))[..., None]; return at_(u, fine) + at_(u, up_) * .0012, unit(d_)
ub = np.linspace(0, 1, NF + 1); uc = (ub[1:] + ub[:-1]) / 2; WD = lambda j: np.interp(j / NF, [0, .05, .12, .85, 1.], [.45, .75, 1., 1., .80]); hw = lambda s_: .0225 * (1 - s_) + .0205 * s_      # half the thickness: from the front a band of nearly even width, over a quarter of the helmet's, with a blunt top
ob, db = spoke(ub); oc, dc = spoke(uc); Lb, Lc = LEN(ub), LEN(uc); CUTS = .74; C = Cage(); par = []
def put(p, a, s_): C.add([p]); par.append([a, s_]); return len(C.v) - 1
sd = {}
for k in (1, -1):
    B0 = [put(ob[j] + X_ * k * hw(0) * WD(j) * .88, j, 0) for j in range(NF + 1)]; B1 = [put(ob[j] + db[j] * Lb[j] * CUTS + X_ * k * hw(CUTS) * WD(j) * .82, j, CUTS) for j in range(NF + 1)]; C0 = [put(oc[j] + X_ * k * hw(0) * WD(j + .5), j + .5, 0) for j in range(NF)]; C1 = [put(oc[j] + dc[j] * Lc[j] * CUTS + X_ * k * hw(CUTS) * WD(j + .5), j + .5, CUTS) for j in range(NF)]
    TP = []                                                # the rib's end: straight, a little narrower than the rib, its front corner ahead
    for j in range(NF): w_ = [ob[q] + db[q] * Lb[q] for q in (j, j + 1)]; e_ = oc[j] + dc[j] * Lc[j]; TP.append([put(e_ + (w_[0] - e_) * .62 + X_ * k * hw(1) * WD(j + .2) * .95, j + .19, 1), put(e_ + (w_[1] - e_) * .62 + X_ * k * hw(1) * WD(j + .8) * .95 - dc[j] * .0030, j + .81, 1)])
    fs = []
    for j in range(NF): fs += [(B0[j], C0[j], C1[j], B1[j]), (C0[j], B0[j + 1], B1[j + 1], C1[j]), (B1[j], C1[j], TP[j][0]), (C1[j], B1[j + 1], TP[j][1]), (C1[j], TP[j][1], TP[j][0])]
    V_ = np.array(C.v); q = fs[5 * (NF // 2)]; ok = (np.cross(V_[q[1]] - V_[q[0]], V_[q[2]] - V_[q[0]]) @ X_) * k > 0; C.face(fs if ok else [q[::-1] for q in fs], 'crest'); sd[k] = (B0, B1, C0, C1, TP, ok)
a_, b_ = sd[1], sd[-1]; rim = []
for j in range(NF): rim += [(a_[1][j], b_[1][j]), (a_[4][j][0], b_[4][j][0]), (a_[4][j][1], b_[4][j][1])]
rim = [(a_[0][0], b_[0][0])] + rim + [(a_[1][NF], b_[1][NF]), (a_[0][NF], b_[0][NF])]; V_ = np.array(C.v)
for (p0, q0), (p1, q1) in zip(rim, rim[1:]): f_ = (p0, p1, q1, q0); C.face([f_ if a_[5] else f_[::-1]], 'crest')
under = []
for j in range(NF): under += [(a_[0][j], b_[0][j]), (a_[2][j], b_[2][j])]
under += [(a_[0][NF], b_[0][NF])]
for (p0, q0), (p1, q1) in zip(under, under[1:]): f_ = (p0, p1, q1, q0); C.face([f_[::-1] if a_[5] else f_], 'crest')
C.par = np.array(par); Fc = pad(C.f)
# every edge stays where it is: straight ribs
for x_, y_ in edges(Fc): C.cr[int(x_), int(y_)] = 1.
def pleats(v, n, q):                                       # each rib is a folded blade: a sharp dark gap to its neighbour, two finer folds on it
    x = q[:, 0] - np.floor(q[:, 0]); s_ = q[:, 1]; e_ = np.minimum(x, 1 - x); side = ss(.25, .6, np.abs(n[:, 0])); on = side * ss(0, .06, s_); return v + n * (on * (-.0034 * np.exp(-(e_ / .055) ** 2) * (1 - .3 * s_) - .0011 * np.exp(-((np.abs(x - .5) - .17) / .035) ** 2) + .0007 * np.cos((x - .5) * TAU) + .00035 * noise(x * 26, s_ * 5 + np.floor(q[:, 0]) * 1.7, 33, 7)))[:, None]
part('Crest', C, 4, None, orient=False, micro=pleats); cr = load('Crest'); print('crest volume cm3', round(volume(cr.lv, cr.lf) * 1e6, 1), 'top', cr.lv[:, 2].max().round(4), 'front', cr.lv[:, 1].min().round(4))
f = pad(RIV.f); Part('HelmRivets', RIV.v, f, RIV.m).save()
# ---- mail collar: a short thick roll of mail between the plate's neckline and the beard, higher at the sides and behind, where it goes up inside the neck guard
CP = load('Cuirass'); NL = CP.lv[np.load(W / 'torso_grid.npz')['grid'][-1]]; N = 18; a = np.arange(N) / N * TAU; D = np.c_[np.sin(a), -np.cos(a), 0 * a]; cy = -.030; la = np.arctan2(NL[:, 0], -(NL[:, 1] - cy)) % TAU; o_ = la.argsort(); la = np.r_[la[o_][-1] - TAU, la[o_], la[o_][0] + TAU]; lr = np.hypot(NL[:, 0], NL[:, 1] - cy)[o_]; lr = np.r_[lr[-1], lr, lr[0]]; lz = NL[o_, 2]; lz = np.r_[lz[-1], lz, lz[0]]; Lr, Lz = np.interp(a, la, lr), np.interp(a, la, lz); an_ = np.degrees(np.minimum(a, TAU - a))
ZT = np.interp(an_, [0, 25, 50, 90, 130, 180], [1.4470, 1.4500, 1.4640, 1.4760, 1.4770, 1.4720]); sr = lambda z_, q0=.09: np.array([min(np.linalg.norm(last(BT, [0, cy, z], d_, .13, .07) - [0, cy, z]), q0) for d_, z in zip(D, np.broadcast_to(z_, N))]); ev = lambda q: (np.roll(q, 1) + 2 * q + np.roll(q, -1)) / 4
RT = ev(np.minimum(sr(ZT), np.interp(an_, [0, 40, 90, 180], [.066, .070, .070, .060]))) + .0065; RB = np.maximum(Lr + np.interp(an_, [0, 90, 180], [.0010, .0040, .0020]), RT + .0060); H_ = ZT - Lz; at3 = lambda r, z: np.c_[D[:, 0] * r, cy + D[:, 1] * r, z]
rows = [at3(Lr - .0150, Lz - .030), at3(Lr - .0105, Lz - .002), at3(RB * .85 + (Lr - .0105) * .15, Lz + H_ * .22), at3(RB, Lz + H_ * .52), at3(RB * .55 + RT * .45, Lz + H_ * .84), at3(RT - .0010, ZT), at3(RT - .0110, ZT - .0060)]
np.savez(W / 'collar_rim.npz', a=a, r=RT, z=ZT, c=np.array([0, cy, 0])); C = Cage(); i = C.grid(np.array(rows), 'mail', mats=['mail'] * 5 + ['dark']); C.par = round_par(rows); print('collar: neckline', Lz[[0, 4, 9]].round(3), 'top', ZT[[0, 4, 9]].round(3), 'radius', RB[[0, 4, 9]].round(3))
part('Collar', C, 5, lambda v, n: v + n * (.0008 * noise(v[:, 0] * 50 + v[:, 1] * 40, v[:, 2] * 50, 61, 7))[:, None], ref=[0, -.03, 1.44], micro=ringmail(36))
# ---- the skull under the dome is never seen: skin above the band is cut away in both meshes
S = load('Skin'); cut = lambda v: RIM + .0100 + DROP(np.arctan2(v[:, 0], -(v[:, 1] - HY)))
for v_, f_, m_ in (('v', 'f', 'm'), ('lv', 'lf', 'lm')):
    v = getattr(S, v_); a_ = np.arctan2(v[:, 0] / RX, -(v[:, 1] - HY) / RY); z_ = v[:, 2] - RIM - DROP(a_); e_ = np.sqrt((v[:, 0] / RX) ** 2 + ((v[:, 1] - HY) / RY) ** 2) / SUP(a_); on = (v[:, 2] > EZ) & (z_ > -.016); q = np.minimum(e_, np.interp(z_, [-.016, -.004, .003], [1.30, 1.035, .930])) / np.maximum(e_, 1e-6); q = np.where(on, q, 1.); v[:, 0] *= q; v[:, 1] = HY + (v[:, 1] - HY) * q; t_ = v[:, 2] > cut(v); v[t_, 2] = np.minimum(v[t_, 2], cut(v)[t_] + (.012 if v_ == 'lv' else 9)); setattr(S, v_, v)      # the forehead goes in behind the band
    v, f = getattr(S, v_), getattr(S, f_); up_v = v[:, 2] > cut(v); ff = np.where(f < 0, f[:, :1], f); keep = ~up_v[ff].all(1) & ~((v[:, 2] < 1.405) | (np.abs(v[:, 0]) > .10))[ff].all(1); setattr(S, f_, f[keep]); setattr(S, m_, getattr(S, m_)[keep]); print('skin faces kept', keep.sum(), 'of', len(keep))
S.save(); np.savez(W / 'helmet.npz', HY=HY, RIM=RIM, RX=RX, RY=RY, TOP=TOP, rail=path)
if '--pic' in sys.argv:
    import shot; n = [x for x in ('Skin', 'Eye.L', 'Eye.R', 'Dome', 'Band', 'Prongs', 'Cheek.L', 'Cheek.R', 'Guard', 'Rail', 'Crest', 'Collar', 'Cuirass', 'Lace', 'Sleeve.L', 'Sleeve.R', 'Beard', 'Moustache', 'HelmRivets') if (W / f'parts/{x}.npz').exists()]
    for low in (0, 1): shot.save(shot.hcat([shot.small(shot.view(shot.parts([x for x in n if not (low and x in ('Lace', 'HelmRivets'))], low), shot.DIR[d], center=(0, -.03, EZ), wide=.56, h=1500)) for d in ('front', 'q', 'left', 'back')]), W / f'tmp/helmet{low}.png')
