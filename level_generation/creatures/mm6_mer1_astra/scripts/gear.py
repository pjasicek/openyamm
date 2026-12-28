"""Claude round: belt, buckle, hanging end, pouch, boots, club: Astra's cages with crisp edges, stitches, creases and wood grain; the buckle is new (a frame with a prong instead of a soft block).
The game meshes of belt, pouch, boots and club stay the cages themselves: contact with floor, hand and corpse was measured on them."""
from nb import *
pl = np.load(W / 'plain.npz'); g = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
def cage(key, crease=(), w=.7):
    C = Cage(); C.v = list(pl[key + '_v']); C.f = [tuple(int(i) for i in q if i >= 0) for q in pl[key + '_f']]; C.m = list(pl[key + '_m']); n = int(pl[key + '_n'])
    for r in crease: C.crease(range(r * n, r * n + n), w)
    return C
def make(key, levels, detail, crease=(), w=.7):
    C = cage(key, crease, w); p = part(key, C, levels, detail, save=False); p.lv, p.lf, p.lm = np.array(C.v), pad(C.f), np.array(C.m, 'U12'); p.lf = flip(p.lf) if volume(p.lv, p.lf) < 0 else p.lf; return p.save()
stitch = lambda along, across, at, pitch=.0052, w=.0008: g(across, at, w) * (ss(-.3, .5, np.sin(along / pitch * TAU)) * .0009 - .0004)
grainy = lambda v, k=1.: k * (.00030 * noise(v[:, 0] * 260 + v[:, 1] * 180, v[:, 2] * 300 - v[:, 1] * 160, 61, 10, .6, 2.) + .00018 * noise(v[:, 0] * 800 - v[:, 2] * 300, v[:, 1] * 800 + v[:, 2] * 600, 62, 10, .6, 2.))
# ---- belt: laid on tunic and skirt all round (stop A2). Before, it was an oval with a hard corner that ran round the club and stood 12 to 60 mm off the body
YB = -.027; tu, ro_ = load('Doublet'), load('Robe'); keep_ = ~((np.linalg.norm(tu.v[tu.f[:, :3]].mean(1)[:, :2] - [0, YB], axis=1) > .330) | ((np.abs(tu.v[tu.f[:, :3]].mean(1)[:, 0]) > .285))); BODY = Tree(np.vstack([tu.v, ro_.v]), np.vstack([tu.f[keep_], ro_.f + len(tu.v)]))
def body_r(a, z):                                          # radius of the clothed body at angle a (0 front, + his left) and height z
    a, z = np.broadcast_arrays(a, z); d = np.c_[np.sin(a).ravel(), -np.cos(a).ravel(), 0 * a.ravel()]; q, i, _ = BODY.rays(np.array([0, YB, 0]) + d * .45 + np.c_[0 * a.ravel(), 0 * a.ravel(), z.ravel()], -d, .45); return np.where(i >= 0, .45 - q, 0).reshape(a.shape)
BV = pl['Belt_v'].reshape(4, 28, 3).copy(); TH = np.arange(28) / 28 * TAU; zb, zt = BV[1, :, 2], BV[2, :, 2]
rb = np.max([body_r(TH + da, zb + dz) for da in (-.1, 0, .1) for dz in np.linspace(.0, .022, 5)], 0); rt = np.max([body_r(TH + da, zt - dz) for da in (-.1, 0, .1) for dz in np.linspace(.004, .026, 5)], 0); ci = lambda x: (np.roll(x, 1) + 2 * x + np.roll(x, -1)) / 4
rt = np.minimum(rt, rb + .012); rb = np.maximum(rb, rt - .012); rb, rt = np.maximum(ci(ci(rb)), rb), np.maximum(ci(ci(rt)), rt); dir_ = np.c_[np.sin(TH), -np.cos(TH)]; print('belt off the old oval by mm', (1000 * (rb + .0065 - np.linalg.norm(BV[1, :, :2] - [0, YB], axis=1))).round(0).astype(int).tolist())
for r_, k in ((rb - .003, 0), (rb + .0065, 1), (rt + .0065, 2), (rt - .003, 3)): BV[k, :, :2] = np.array([0, YB]) + dir_ * r_[:, None]
pl = dict(pl); pl['Belt_v'] = BV.reshape(-1, 3); belt_r = lambda a: np.interp(np.mod(a, TAU), np.r_[TH, TAU], np.r_[(rb + rt) / 2, (rb[0] + rt[0]) / 2]) + .0065; FRONT = -.0275 - .0 - ((rb[0] + rt[0]) / 2 + .0065) + .218
def belt(v, n):
    a = np.arctan2(v[:, 0], -(v[:, 1] - YB)); zc = v[:, 2] - np.interp(np.mod(a, TAU), np.r_[TH, TAU], np.r_[(zb + zt) / 2, (zb[0] + zt[0]) / 2]); t = zc; hw = .0290; o = ss(.3, .8, (n * np.c_[np.sin(a), -np.cos(a), 0 * a]).sum(1)); s = a * .24
    h = stitch(s, np.abs(t), hw - .0065) - .0007 * g(np.abs(t), hw - .0045, .0010) + .0010 * noise(a * 6, t * 40, 63, 7, .7, 1.8) - .0006 * np.abs(np.sin(a * 17 + 1.5 * np.sin(a * 5) + t * 30)) ** 14 * ss(.035, .0, np.abs(t)); return v + n * (h * o + grainy(v))[:, None]
make('Belt', 5, belt, (1, 2), .8)
# ---- loop for the club: a leather strap over the belt and a ring that carries the handle
a0 = math.pi * 1.5 - .25; cl = np.array([0, YB]) + np.array([math.sin(a0), -math.cos(a0)]) * (float(belt_r(a0)) + .0245); zm = float(np.interp(a0, TH, (zb + zt) / 2)); o_ = np.array([math.sin(a0), -math.cos(a0)]); q_ = np.array([-o_[1], o_[0]]); L_ = Cage(); an_ = np.arange(10) / 10 * TAU; rows = []
for rr, zz in ((.0200, .012), (.0250, .013), (.0250, -.013), (.0200, -.012)): rows.append(np.c_[cl + np.outer(np.cos(an_), o_) * rr + np.outer(np.sin(an_), q_) * rr, np.full(10, zm + zz - .004)])
rows = np.array(rows); i_ = L_.grid(rows, 'Leather'); L_.strip(i_[3], i_[0], 'Leather')
face_ = lambda z: np.array([0, YB]) + o_ * float(np.interp(z, [zb.min(), zm - .028, zm + .028], [belt_r(a0), belt_r(a0), belt_r(a0)])); tp = [(zm + .0335, -.006), (zm + .0335, .0045), (zm - .0335, .0045), (zm - .0335, -.006)]
r2 = np.array([[np.r_[face_(z) + o_ * d + q_ * w, z] for z, d in tp] for w in (-.013, .013)]); j_ = L_.add(r2) + np.arange(8).reshape(2, 4); L_.face([(j_[0, k], j_[0, (k + 1) % 4], j_[1, (k + 1) % 4], j_[1, k]) for k in range(4)] + [tuple(j_[0][::-1]), tuple(j_[1])], 'Leather')
LOOP_AT = np.r_[cl, zm - .004]; np.save(W / 'loop.npy', LOOP_AT)
def tail(v, n):
    z = v[:, 2]; x = v[:, 0]; xc = np.interp(z, [.767, .785, .858, .897], [.048, .044, .030, .020]); u = np.abs(x - xc); o = ss(.3, .8, -n[:, 1]); h = stitch(z, u, .0165) - .0006 * g(u, .0190, .0010); r = np.min([np.hypot(x - xc, z - c) for c in (.800, .822, .844)], 0); h = h - .0030 * ss(.0042, .0026, r) + .0007 * g(r, .0052, .0010); return v + n * (h * o + grainy(v))[:, None]
pl['Tail_v'] = pl['Tail_v'] + [0, FRONT, 0]; make('Tail', 5, tail, (1,), .6)
# ---- buckle: a frame of a flat bar, bent round the belt, and a prong over it
C = Cage(); x0, x1, z0, z1 = -.041, .037, .851, .941; lp = np.array([(x0 + .012, z0), (x1 - .012, z0), (x1, z0 + .012), (x1, z1 - .012), (x1 - .012, z1), (x0 + .012, z1), (x0, z1 - .012), (x0, z0 + .012)]); c = lp.mean(0); K = len(lp); yb = lambda x, z: -.2355 + FRONT + .9 * x * x      # in front of the belt
rows = []
for inn, dy in ((0, .0045), (0, -.0045), (.0105, -.0045), (.0105, .0045)): q = lp + unit(c - lp) * inn * 1.3; rows.append(np.c_[q[:, 0], yb(q[:, 0], q[:, 1]) + dy, q[:, 1]])
rows = np.array(rows).transpose(1, 0, 2); ids = C.add(rows) + np.arange(K * 4).reshape(K, 4)
for i in range(K): C.face([(ids[i, j], ids[(i + 1) % K, j], ids[(i + 1) % K, (j + 1) % 4], ids[i, (j + 1) % 4]) for j in range(4)], 'Tin')
b = C.add([(x, yb(x, .893) - e, .893 + s * .0042) for x, e in ((x0 + .004, .0055), (-.004, .0100), (x1 + .001, .0072)) for s in (-1, 1)]); t_ = C.add([(x, yb(x, .893) - e, .893 + s * .0042) for x, e in ((x0 + .004, -.002), (-.004, .0040), (x1 + .001, .0005)) for s in (-1, 1)])
for i in (0, 2): C.face([(b + i, b + i + 2, b + i + 3, b + i + 1), (t_ + i, t_ + i + 1, t_ + i + 3, t_ + i + 2), (b + i, t_ + i, t_ + i + 2, b + i + 2), (b + i + 1, b + i + 3, t_ + i + 3, t_ + i + 1)], 'Tin')
C.face([(b, b + 1, t_ + 1, t_), (b + 4, t_ + 4, t_ + 5, b + 5)], 'Tin')
def comp_orient(C):                                        # every closed piece faces outwards
    F = pad(C.f); V = np.array(C.v); lab = np.arange(len(V))
    for _ in range(40): lo = np.where(F >= 0, lab[F], 10 ** 9).min(1); [np.minimum.at(lab, F[:, k][F[:, k] >= 0], lo[F[:, k] >= 0]) for k in range(4)]
    for l in np.unique(lab[F[:, 0]]):
        k = lab[F[:, 0]] == l
        if volume(V, F[k]) < 0: F[k] = flip(F[k])
    C.f = [tuple(int(i) for i in q if i >= 0) for q in F]
comp_orient(L_); comp_orient(C); [C.cr.__setitem__((min(a, b_), max(a, b_)), .75) for a, b_ in [(int(ids[i, j]), int(ids[(i + 1) % K, j])) for i in range(K) for j in range(4)]]
p = part('Buckle', C, 4, lambda v, n: v + n * (.0004 * noise(v[:, 0] * 200, v[:, 2] * 200, 65, 8, .6, 2.) - .0005 * ss(.2, .9, noise(v[:, 0] * 420, v[:, 2] * 420 + v[:, 1] * 300, 66, 8, .6, 2.)))[:, None], orient=False, save=False); p.lv, p.lf, p.lm = np.array(C.v), pad(C.f), np.array(C.m, 'U12'); p.save()
[L_.crease(i_[k], .6) for k in range(4)]; p = part('Loop', L_, 3, lambda v, n: v + n * (grainy(v, 1.3) + stitch(np.arctan2(*(v[:, :2] - cl).T) * .025, np.abs(v[:, 2] - zm + .004), .0085) * (np.abs(np.linalg.norm(v[:, :2] - cl, axis=1) - .025) < .003))[:, None], orient=False, save=False); p.lv, p.lf, p.lm = np.array(L_.v), pad(L_.f), np.array(L_.m, 'U12'); p.save()
# ---- pouch: hangs flat against the skirt, right below the belt
NP = np.array([-.60, -.80, 0]); TP = np.array([.80, -.60, 0]); bag_ = ('Purse', 'Flap', 'Latch', 'Stud'); sk_ = ro_.v[(np.abs((ro_.v - [-.166, -.221, 0]) @ TP) < .108) & (ro_.v[:, 2] > .73) & (ro_.v[:, 2] < .86) & (ro_.v @ NP > 0)]; blt = BV[1:3].reshape(-1, 3); blt = blt[np.abs((blt - [-.166, -.221, 0]) @ TP) < .11]; back_ = (pl['Purse_v'] @ NP).min(); mv = (sk_ @ NP).max() + .004 - back_; print('skirt in front of', round(1000 * float((sk_ @ NP).max())), 'belt', round(1000 * float((blt @ NP).max())), 'back of the purse', round(1000 * float(back_)), 'purse moved by mm', round(1000 * float(mv)))
for k in bag_: pl[k + '_v'] = pl[k + '_v'] + NP * mv + TP * -.010
cen_ = np.array([-.166, -.221, 0]) + NP * mv + TP * -.010
for k, si in (('Tab-1', -1), ('Tab1', 1)):                  # each loop lies on the belt and goes into the back of the flap
    ph = np.arange(8) / 8 * TAU; S_ = []
    for zz, hw_, on_ in ((.8430, .0125, 0.), (.8740, .0185, .75), (.9170, .0205, 1.)):
        q = np.r_[(cen_ + TP * si * .060)[:2], zz] + TP * (np.sin(ph) * hw_)[:, None]; a_ = np.arctan2(q[:, 0], -(q[:, 1] - YB)); br_ = np.array([float(belt_r(x)) for x in a_]) + .0035; B1 = np.c_[np.sin(a_) * br_, YB - np.cos(a_) * br_, 0 * a_ + zz]; B0_ = q + NP * (((cen_ @ NP) + .004) - q @ NP)[:, None]; S_.append(B1 * on_ + B0_ * (1 - on_) + NP * (np.cos(ph) * .0042)[:, None])
    pl[k + '_v'] = np.concatenate(S_); assert len(pl[k + '_v']) == 24
R_shift = cen_[:2]
R = np.array([[.80, -.60], [.60, .80]]); loc = lambda v: np.c_[(v[:, :2] - R_shift) @ np.linalg.inv(R), v[:, 2]]
def purse(v, n):
    q = loc(v); a = np.arctan2(q[:, 0], -q[:, 1]); z = q[:, 2]; o = ss(.2, .7, np.abs(n[:, 2]) * -1 + 1); h = .0016 * g(np.abs(a), 1.35, .035) - .0012 * (g(np.abs(a), 1.35 - .085, .03) + g(np.abs(a), 1.35 + .085, .03)) + stitch(z, np.abs(a) * .09, 1.35 * .09 - .013) * 1.; sag = g(z, .767, .030); h += sag * (.0022 * np.sin(a * 5 + z * 40) * ss(.2, .6, np.abs(a)) + .0012 * noise(a * 7, z * 60, 67, 7, .7, 1.8)) - .0016 * g(z, .743 + .006 * np.cos(a * 3), .0035); return v + n * (h * o + grainy(v, 1.4))[:, None]
make('Purse', 4, purse, (0,), .5)
def flap(v, n):
    q = loc(v); x_, y_, z = q.T; o = ss(.15, .6, -n[:, 1] * .8 + n[:, 2] * .6 - n[:, 0] * .3); e = z - .797; h = stitch(x_, e, .0085) - .0006 * g(e, .0055, .0011) + .0012 * noise(x_ * 40, z * 50 + y_ * 40, 68, 7, .7, 1.8); return v + n * (h * o + grainy(v, 1.4))[:, None]
make('Flap', 4, flap, (0,), .5); make('Latch', 4, lambda v, n: v + n * (grainy(v) + stitch(v[:, 2], np.abs((v[:, 0] - R_shift[0] + .0345) * .8 + (v[:, 1] - R_shift[1] + .046) * -.6), .0085, .004))[:, None], (1,), .6); make('Stud', 3, lambda v, n: v)
for k, sx in (('Tab-1', -.193), ('Tab1', -.105)): make(k, 4, lambda v, n, sx=sx: v + n * (stitch(v[:, 2], np.abs(loc(v)[:, 0] - np.interp(v[:, 2], np.sort(v[::97, 2]), loc(v)[::97, 0][np.argsort(v[::97, 2])])), .0135) * 0 + grainy(v))[:, None], (1,), .6)
# ---- boots: welt, sole edge, seam behind, creases at the ankle, wrinkled shaft
def boot(v, n, s):
    x, y, z = v[:, 0] - .133 * s, v[:, 1], v[:, 2]; o = 1 - np.abs(n[:, 2]) ** 4; ang = np.arctan2(x, -y); low = ss(.10, .04, z); h = .0016 * g(z, .0245, .0022) - .0016 * g(z, .0290, .0014) + (g(z, .0245, .0024) * ss(-.2, .5, np.sin((ang * .1) / .0052 * TAU)) * .0008); h *= ss(.055, .03, z)
    ph = z - .25 * y + .012 * np.sin(ang * 2 + s) + .006 * noise(ang * 3, z * 20, 71, 6, .7, 1.8); cr = g(z, .135, .055); h += cr * (.0024 * np.sin(ph / .031 * TAU) + .0012 * np.sin(ph / .0165 * TAU + ang * 2)); h += .0022 * g(z, .30, .09) * np.sin(ph / .055 * TAU + ang * 3) + .0014 * g(z, .30, .13) * noise(ang * 6, z * 45, 72, 8, .7, 1.8)      # soft shaft that sits down on the foot
    toe = g(y, -.120, .035) * ss(.03, .055, z) * low; h += toe * .0010 * ss(.3, .8, n[:, 2]) * np.sin((y + .30 * np.abs(x)) / .019 * TAU); h -= .0011 * np.exp(-(x / .0014) ** 2) * (y > 0) * ss(.03, .06, z) * ss(.40, .38, z); return v + n * (h * o + grainy(v, 1.3) * (z < .39))[:, None]
make('R_Boot', 4, lambda v, n: boot(v, n, -1), (1,), .8); make('L_Boot', 4, lambda v, n: boot(v, n, 1), (1,), .8)
# ---- club: one piece of wood, cut roughly to shape: long grain, facets of the knife, knots, a worn head
def club(v, n):
    x, y, z = v.T; a = np.arctan2(y, x); o = 1 - np.abs(n[:, 2]) ** 3; head = ss(.18, .33, z); twist = a + z * 1.4; h = .0005 * noise(twist * 9, z * 9, 81, 9, .7, 2.) + .0004 * noise(twist * 24, z * 16, 82, 9, .7, 2.) - .0008 * np.abs(np.sin(twist * 6 + 1.2 * noise(twist * 2, z * 12, 83, 5))) ** 18
    fac = np.abs(((twist / TAU * 9 + .18 * np.sin(z * 26)) % 1) - .5) * 2; h += (.0012 * head + .0004) * (fac - .5); hv = head * o
    for az, zz, rr in ((.6, .352, .0075), (3.4, .392, .0065), (-1.5, .300, .0055), (2.0, .180, .0045)): d = np.hypot(np.angle(np.exp(1j * (a - az))) * np.hypot(x, y), z - zz); h += .0018 * g(d, 0, rr) + .0009 * np.cos(d / .0030 * TAU) * g(d, 0, rr * 1.6)      # knots with their rings
    rng = np.random.default_rng(4)
    for _ in range(26): az, zz, rr = rng.uniform(-math.pi, math.pi), rng.uniform(.340, .425), rng.uniform(.003, .008); d = np.hypot(np.angle(np.exp(1j * (a - az))) * np.hypot(x, y), (z - zz) * rng.uniform(.6, 1.2)); h -= rng.uniform(.0006, .0016) * ss(1., .5, d / rr)      # dents of use
    return v + n * (h * (.35 + .65 * o))[:, None]
make('Club', 5, club)
print('GEAR game', {k: len(tris(load(k).lf)[0]) for k in ('Belt', 'Loop', 'Tail', 'Buckle', 'Purse', 'Flap', 'Latch', 'Stud', 'Tab-1', 'Tab1', 'R_Boot', 'L_Boot', 'Club')})
if '--pic' in sys.argv:
    import shot; shot.COL |= {'Belt': (.24, .235, .22), 'Tin': (.40, .39, .36), 'Purse': (.17, .14, .06), 'Leather': (.40, .27, .13), 'Boot': (.15, .055, .025), 'Sole': (.05, .03, .02), 'Leg': (.06, .025, .015), 'Wood': (.27, .11, .045), 'Gold': (.33, .17, .045)}
    A = shot.parts(['Robe', 'Belt', 'Loop', 'Tail', 'Buckle', 'Purse', 'Flap', 'Latch', 'Stud', 'Tab-1', 'Tab1']); shot.save(shot.hcat([shot.small(shot.view(A, shot.DIR['front'], center=(-.07, 0, .845), wide=.42, h=1500)), shot.small(shot.view(A, shot.DIR['qr'], center=(-.12, -.15, .82), wide=.36, h=1500)), shot.small(shot.view(shot.parts(['L_Boot']), shot.DIR['q'], center=(.133, -.04, .2), wide=.44, h=1500)), shot.small(shot.view(shot.parts(['Club']), shot.DIR['q'], box=None, h=1500))]), W / 'tmp/gear.png')
