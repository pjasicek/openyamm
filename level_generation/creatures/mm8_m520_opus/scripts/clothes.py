# run inside garments.py: necklace, arm cord, wrist wraps, two ropes, the hide with its chains
ARML = {}
for k in 'LR': s, e, w = (J[b + '.' + k] for b in ('upperarm01', 'lowerarm01', 'wrist')); ARML[k] = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.11, blur=(2.5, 3)); ARML[k].Le = np.linalg.norm(e - s); ARML[k].Lw = np.linalg.norm(w - e)
# necklace: lies on the slopes of the neck and on the chest
NK = np.array([[0, -.19, 1.412], [.060, -.18, 1.422], [.110, -.14, 1.446], [.146, -.075, 1.486], [.138, .00, 1.508], [.080, .06, 1.508], [0, .085, 1.498]]); NK = np.vstack([NK, NK[1:-1][::-1] * [-1, 1, 1]]); c = spline(np.vstack([NK[-2:], NK, NK[:2]]), 400); i0, i1 = np.linalg.norm(c - NK[0], axis=1)[:200].argmin(), 200 + np.linalg.norm(c - NK[0], axis=1)[200:].argmin(); c = c[i0:i1]
nc = Part('NeckCord', CORD); dc = Part('Disc', TIER)
for _ in range(6): d, i, q, _w, n = TB.near(c, 1.); c = q + n * .0085; c = np.stack([gaussian_filter(c[:, j], 6, mode='wrap') for j in range(3)], 1)
c = push(c, .0075); cord(nc, c, .0085, 30, 4, out_normal(c), closed=True, tw=62)
hang = lambda x, z: np.array([x, (-1. + TB.ray([[x + 3e-4, -1., z]], (0, 1, 0), 2.)[0][0]), z])
for x, L_, R_ in ((-.102, .034, .040), (.002, .050, .046), (.102, .034, .040)):
    i = np.argmin(np.abs(c[:, 0] - x) + 9 * (c[:, 1] > -.05)); a = c[i]; b = hang(x * 1.05, a[2] - L_); n = un(TB.near([hang(x * 1.05 + e_, a[2] - L_ - R_ * .8 + g_) for e_ in (-R_ * .7, 0, R_ * .7) for g_ in (-R_ * .6, R_ * .6)], 1.)[4].mean(0)); n = un(n * [.6, 1, 1]); b = b + n * .009; st = np.array([a + n * .004, (a + b) / 2 + n * .004, b, b + un([0, 0, -1] - n * (-n[2])) * R_ * .55])
    dn = un(np.array([0, 0, -1.]) - n * (-n[2])); sx = np.cross(dn, n); o = b + dn * R_ * .82; K = 13; A = np.linspace(0, 2 * PI, K, endpoint=False); rr = R_ * (1 + .025 * np.sin(3 * A + x * 40)); pl = lambda r, h, A_, R1: o + np.outer(np.cos(A_) * r * R1, dn) + np.outer(np.sin(A_) * r * R1, sx) + n * h
    q_ = np.vstack([pl(q, -.0025, A, rr) for q in (0, .5, .9, 1.02)]); d_, _i, k_, _w, m_ = TB.near(q_, 1.); sd_ = np.where(((q_ - k_) * m_).sum(1) < 0, -d_, d_); sh = max(0, .0015 - sd_.min()); o = o + n * sh; st[1:] += n * sh * np.array([.5, 1, 1])[:, None]
    cord(nc, spline(st, 40), lambda q: np.interp(q, [0, .58, .75, 1], [.0062, .0060, .0045, .0034]), 4, 4, n, tw=120, strands=2, nhi=60, Shi=10, at=np.r_[a, x, 1.])
    rows = [pl(1, -.001, A, rr), pl(1, .0045, A, rr), pl(.84, .0075, A, rr)]; vv, ff = grid(rows, cap0=True, cap1=True); dc.add('lo', vv, outward(vv, ff), np.r_[a, x, 1.])
    K = 96; A = np.linspace(0, 2 * PI, K, endpoint=False); rr = R_ * (1 + .025 * np.sin(3 * A + x * 40) + .008 * np.sin(17 * A)); hm = lambda q, h: h + .0011 * noise(q * np.cos(A) * 3.5 + x * 40, q * np.sin(A) * 3.5, seed=35) + .0005 * noise(q * np.cos(A) * 11 + x * 40, q * np.sin(A) * 11, seed=36); rows = np.array([pl(q, 0, A, rr) + np.outer(hm(q, h), n) for q, h in ((.0001, -.0025), (.86, -.0025), (.97, -.001), (1, .001), (1, .0035), (.96, .0062), (.90, .0076), (.86, .0072), (.80, .0064), (.7, .0062), (.6, .0062), (.5, .0062), (.4, .0062), (.3, .0062), (.2, .0062), (.1, .0062), (.0001, .0062))]); vv, ff = grid(rows); dc.add('hi', vv, outward(vv, ff))
    CH.setdefault('Disc', []).append([x, a.tolist(), (o - n * .0).tolist()])
nc.done(); dc.done()
# narrow double cord round the right upper arm
ac = Part('ArmCord', CORD); L = ARML['R']; a = np.linspace(0, 2 * PI, 160, endpoint=False)
for x, o in ((.445, 0), (.500, 1)): xx = x * L.Le + .010 * np.cos(a + .6 + o * .25); r = L.R(xx, a) + .0045; r = gaussian_filter(r, 3, mode='wrap'); c = L.point(xx, a, r); cord(ac, c, .0078, 16, 4, un(c - L.at(xx)), closed=True, tw=60, strands=2, nhi=180, Shi=12)
ac.done()
# wrists: worn hide wound in three uneven turns, over it thin cords in the tier colour
wr = Part('Wrap', WRAP); wc = Part('WrapCord', TIER)
for k, sg in (('L', 1), ('R', -1)):
    L = ARML[k]; X0, X1 = L.Le + .40 * L.Lw, L.Le + 1.00 * L.Lw; S = 12; ph = .7 if sg > 0 else 2.1
    def prof(x, a, hi=False):
        """radius of the wrap: three turns over one another, their edges running a little slanted"""
        u = (x - X0) / (X1 - X0) + .035 * np.sin(a + ph) + .02 * np.sin(2 * a + 1.3 * ph); st = u * 3; st_ = np.clip(st, 0, 2.999); fr = st_ - np.floor(st_); h = .0085 + .0062 * (1 - fr) ** 1.2 + .0018 * np.sin(3 * a + 2.2 * np.floor(st_) + ph); 
        if hi: h = h + .0016 * noise(np.cos(a) * 1.1, np.sin(a) * 1.1, u * 26 + sg * 9, seed=37) + .0008 * noise(np.cos(a) * 4, np.sin(a) * 4, u * 60, seed=38) + .0006 * noise(np.cos(a) * 11, np.sin(a) * 11, u * 30, seed=39) - .0022 * np.exp(-((fr - .02) / .03) ** 2)
        return L.R(x, a) + h
    XS = [0, .02, .30, .345, .63, .675, .97, 1.0]; a = np.linspace(0, 2 * PI, S, endpoint=False); xl = [X0 + (X1 - X0) * q for q in XS]; rows = [L.point(np.full(S, xl[0] + .055), a, L.R(np.full(S, xl[0] + .055), a) + .0002)] + [L.point(np.full(S, xl[0] + .004), a, L.R(np.full(S, xl[0]), a) + .004)] + [L.point(np.full(S, x), a, prof(np.full(S, x), a)) for x in xl[1:-1]] + [L.point(np.full(S, xl[-1] - .004), a, L.R(np.full(S, xl[-1]), a) + .003), L.point(np.full(S, xl[-1] - .055), a, L.R(np.full(S, xl[-1] - .055), a) + .0002)]
    vv, ff = grid(rows, close_u=True); q = ff[4 * S]; n = np.cross(vv[q[1]] - vv[q[0]], vv[q[2]] - vv[q[0]]); ff = ff if n @ (vv[q[0]] - L.at(xl[3])) > 0 else [z[::-1] for z in ff]; wr.add('lo', vv, ff)
    a = np.linspace(0, 2 * PI, 160, endpoint=False); xs = np.linspace(xl[1], xl[-2], 90); rows = [L.point(np.full(160, xl[0] + .055), a, L.R(np.full(160, xl[0] + .055), a) + .0002), L.point(np.full(160, xl[0] + .004), a, L.R(np.full(160, xl[0]), a) + .004)] + [L.point(np.full(160, x), a, prof(np.full(160, x), a, True)) for x in xs] + [L.point(np.full(160, xl[-1] - .004), a, L.R(np.full(160, xl[-1]), a) + .003)]; vv, ff = grid(rows, close_u=True); q = ff[40 * 160]; n = np.cross(vv[q[1]] - vv[q[0]], vv[q[2]] - vv[q[0]]); ff = ff if n @ (vv[q[0]] - L.at(xs[38])) > 0 else [z[::-1] for z in ff]; wr.add('hi', vv, ff)
    a = np.linspace(0, 2 * PI, 200, endpoint=False)
    for x, am, p0 in ((.17, .10, .4), (.44, -.13, 1.2), (.60, .12, .2), (.86, -.06, 2.0)): xx = X0 + (X1 - X0) * (x + am * np.cos(a - p0 * sg)); r = gaussian_filter(np.maximum(prof(xx, a), gaussian_filter(prof(xx, a), 6, mode='wrap')), 2, mode='wrap') + .0022; c = L.point(xx, a, r); cord(wc, c, .0048, 10, 3, un(c - L.at(xx)), closed=True, tw=110, strands=2, nhi=220, Shi=10)
wr.done(); wc.done()
# the two ropes: slanting, one over the other where they cross at the hips
TR = Trunk(TB, .84, 1.12, rmax=.26, blur=(3, 3)); rp = Part('Rope', TIER); a = np.linspace(0, 2 * PI, 400, endpoint=False); BZ = 1.000
for sg in (1, -1): z = BZ + .012 * np.sin(a) + sg * .0150 * np.tanh(2.2 * np.cos(a + .25)); lift = np.exp(-((np.abs((a + .25) % PI - PI / 2)) / .30) ** 2) * (0.0165 if sg > 0 else 0) ; r = gaussian_filter(TR.R(a, z), 5, mode='wrap') + .0150 + lift; c = np.stack([np.sin(a) * r, np.interp(z, TR.z, TR.yc) - np.cos(a) * r, z], -1); cord(rp, c, .0132, 30, 4, un(c - np.c_[0 * a, np.interp(z, TR.z, TR.yc), z]), closed=True, tw=40, nhi=1400, Shi=16)
rp.done()
# the hide: a thick ragged skin round the hips, short in front, longer behind; free from the hips down
KEY = [(-173, .662), (-165, .690), (-157, .735), (-149, .760), (-140, .742), (-131, .800), (-122, .778), (-114, .838), (-106, .815), (-98, .868), (-89, .842), (-80, .872), (-71, .838), (-64, .880), (-57, .822), (-50, .790), (-43, .772), (-36, .820), (-29, .790), (-22, .846), (-14, .815), (-7, .782), (0, .800), (7, .775), (14, .828), (21, .800), (28, .868), (37, .895), (46, .872), (56, .902), (66, .880), (76, .856), (84, .880), (92, .838), (101, .858), (110, .815), (119, .840), (128, .775), (137, .802), (146, .748), (155, .768), (163, .700), (171, .672), (179, .640)]      # one torn skin, its edge read off the sprite: half the thigh bare at the sides, almost all of it on his left; a small torn flap in front, a longer tongue behind
Aa = np.radians([k[0] for k in KEY]); N = len(Aa); KEY = [(KEY[-1][0] - 360, KEY[-1][1])] + KEY + [(KEY[0][0] + 360, KEY[0][1])]
hem = lambda a: np.interp(np.degrees(a), *np.array(KEY).T)
def hide(a, s, hi=False):
    """radius offset and height at the share s of the way down (0 = under the ropes)"""
    z0 = BZ + .012 * np.sin(a) + .010; z1 = hem(a); z = z0 + (z1 - z0) * s; a2 = a; fold = .012 * np.sin(4 * a2 + 1.3 * np.sin(2 * a2) + .4) + .007 * np.sin(7 * a2 + 2.) + .003 * np.sin(15 * a2 + .7); off = .012 + .018 * s ** .8 + 1.55 * fold * ss(.06, .7, s); return z, off
def hang_at(a, z, off):
    """a hanging cloth does not follow the legs inward: from the hips down it keeps the hips' outline"""
    zq = np.maximum(z, .905); rr = np.maximum(TR.R(a, zq), TR.R(a, np.full(np.shape(a), .930))) + off; return np.stack([np.sin(a) * rr, np.interp(zq, TR.z, TR.yc) - np.cos(a) * rr, z], -1)
hd_ = Part('Hide', HIDE); hi_ = Part('HideIn', LINE); SS_ = [0, .22, .58, 1.]; rows = []; at = []
def LEGS(p, gap): return push(p, gap, TB, 3)
for s in SS_: z, off = hide(Aa, s); p = LEGS(hang_at(Aa, z, off), .011 + float(ss(.03, .22, s)) * (.006 + .010 * np.exp(-((np.degrees(Aa) + 34) / 20.) ** 2))); rows.append(p); at.append(np.c_[hang_at(Aa, np.full(N, .97), 0 * Aa), np.degrees(Aa), BZ - p[:, 2]])
TH = .014; rows = np.array(rows); inn = []
for i, s in enumerate(SS_[::-1][:-1]): p = rows[len(SS_) - 1 - i]; c0 = np.c_[0 * p[:, 0], np.full(N, -.01)]; d = p[:, :2] - c0; d /= np.linalg.norm(d, axis=1)[:, None]; q = p.copy(); q[:, :2] -= d * TH * (.55 if i == 0 else 1); q[:, 2] += .006 if i == 0 else 0; inn.append(LEGS(q, .0025))
vv, ff = grid(np.vstack([rows, inn[:1]]), close_u=True); q = ff[N]; n = np.cross(vv[q[1]] - vv[q[0]], vv[q[2]] - vv[q[0]]); fl = n @ (vv[q[0]] * [1, 1, 0]) < 0; ff = [z[::-1] for z in ff] if fl else ff; hd_.add('lo', vv, ff, np.vstack(at + [at[-1]]))
TM = Tree(vv, tri(ff))
def flap(az, zb, s1, o1):
    """a broad torn piece lying over the skin: its top under the ropes, both sides pressed onto the hide, the lower edge free and turned in"""
    az = np.radians(np.array(az, float)); zb = np.array(zb, float); n = len(az); sd = np.r_[0, np.full(n - 2, 1.), 0]; R_, A_ = [], []
    for s in (0, .30, .66, 1.):
        z = .992 + (zb - .992) * s; q = np.clip((BZ - z) / (BZ - hem(az)), 0, 1); o = hide(az, q)[1] + (o1 * (.35 + .65 * s) + .004 * np.sin(np.arange(n) * 2.1 + s1 + 1.5 * s)) * sd - .006 * (1 - sd); p = LEGS(hang_at(az, z, o), .0170 + .004 * sd); p = push(p, np.where(sd > 0, .0065, -.0035), TM, 5) if s > 0 else p; R_.append(p); A_.append(np.c_[hang_at(az, np.full(n, .97), 0 * az), np.degrees(az), BZ - p[:, 2]])
    p = R_[-1].copy(); d = un(p * [1, 1, 0] + [0, .01, 0]); R_.append(p - d * .011 + [0, 0, .010]); A_.append(A_[-1]); V_, F_ = grid(np.array(R_), close_u=False); q = tri(F_); m_ = np.cross(V_[q[:, 1]] - V_[q[:, 0]], V_[q[:, 2]] - V_[q[:, 0]]); m_ = (m_ * (V_[q].mean(1) * [1, 1, 0] + [0, .01, 0])).sum() < 0; F_ = [x[::-1] for x in F_] if m_ else F_; hd_.add('lo', V_, F_, np.vstack(A_))
    if HI: V_, F_ = cc(V_, F_, 5); n_ = vnorm(V_, tri(F_)); hd_.add('hi', V_ + n_ * pelt(V_, .34, 1.5)[:, None], F_)
flap((-222, -206, -194, -180, -168, -152, -141), (.872, .828, .770, .728, .782, .820, .876), 0., .016)      # behind: a second skin with a rounded tongue
flap((-74, -62, -50, -38, -27), (.892, .845, .815, .850, .898), 1.2, .014)                                  # over the right thigh
flap((48, 60, 73, 86, 98), (.930, .905, .888, .908, .938), 2.6, .013)                                       # over the left hip
NR_ = len(SS_); vv2 = vv[N:NR_ * N] - .0016 * vnorm(vv, tri(ff[:(NR_ - 1) * N]))[N:NR_ * N]; vv2[-N:] = vv[NR_ * N:(NR_ + 1) * N]; f2 = [[q[0] - N, q[3] - N, q[2] - N, q[1] - N] for q in ff[N:(NR_ - 1) * N]]; hi_.add('lo', vv2, f2, np.vstack(at[1:]))      # the lining is the hide itself seen from inside, 1.6 mm behind the same points: it can never come out in front; its lower edge is the inner rim of the hide itself, no gap between them
# shaggy tufts that hang over the torn edge and out of the skin: they break the outline
rt_ = np.random.default_rng(77); TF_ = Tree(np.vstack([x for x in hd_.q['lo'][0]]), tri(hd_.q['lo'][1]))
for j_, dg_ in enumerate((-178, -160, -143, -126, -109, -92, -76, -60, -44, -31, -16, -3, 11, 25, 48, 71, 88, 105, 123, 141, 159, 172)):
    dg_ = dg_ + rt_.uniform(-4, 4); a0 = math.radians(dg_); zh = float(hem(a0)); ln_ = rt_.uniform(.075, .110) * (1.1 if abs(dg_) > 120 else .8); z_ = np.linspace(zh + ln_ * rt_.uniform(.60, .80), zh - ln_ * rt_.uniform(.20, .36), 4); a_ = a0 + np.radians(rt_.uniform(-7, 7)) * np.linspace(0, 1, 4); q_ = np.clip((BZ - z_) / (BZ - zh), 0, 1); c = hang_at(a_, z_, hide(a_, q_)[1]); n_ = un(c * [1, 1, 0] + [0, .01, 0]); t0 = TF_.ray(c + n_ * .12, -n_, .2)[0]; c = c + n_ * np.where(np.isfinite(t0), .12 - np.nan_to_num(t0), 0)[:, None]; c[2:] = c[1] + (c[2:] - c[1]) * [1, 1, 1]; w_ = rt_.uniform(.015, .022); c = c + n_ * (np.array([-.0050, -.0005, .0010, .0020]))[:, None]; c[2:] += (c[1] - c[0]) * [1, 1, 0] * .3; clump(hd_, c, n_, w_, .0050, rings=2, root=.9, crest=.6, curl=.12, lean=rt_.uniform(-.5, .5)); hd_.at[-1][:] = np.c_[np.repeat(hang_at(np.array([a0]), np.array([.97]), np.zeros(1)), 7, 0), np.full(7, (dg_ + 180) % 360 - 180), BZ - hd_.q['lo'][0][-1][:, 2]]
# hi: fur in rows of short strokes, torn points between the columns
nh, ns = (1500, 170) if HI else (60, 6); ah = np.linspace(-PI, PI, nh, endpoint=False); G_ = []; DN_ = []; tear = .007 * np.abs(noise(np.cos(ah) * 13, np.sin(ah) * 13, seed=41)) + .005 * np.abs(noise(np.cos(ah) * 45, np.sin(ah) * 45, seed=42)); 
ra = np.concatenate([Aa - 2 * PI, Aa, Aa + 2 * PI]); RW = np.concatenate([rows, rows, rows], 1)
for s in np.linspace(0, 1, ns): 
    k = np.interp(s, SS_, range(len(SS_))); i = min(int(k), len(SS_) - 2); q = RW[i] * (1 - k + i) + RW[i + 1] * (k - i); p = np.stack([np.interp(ah, ra, q[:, j]) for j in range(3)], 1); p[:, 2] += tear * s ** 3; d = un(p * [1, 1, 0] + [0, .01, 0]); G_.append(p); DN_.append(d)
G_ = list(np.array(G_) + np.array(DN_) * (pelt(np.array(G_).reshape(-1, 3), .24, 1.6) if HI else np.zeros(nh * ns)).reshape(ns, nh, 1)); G_.append(G_[-1] - un(G_[-1] * [1, 1, 0]) * TH * .6); vv, ff = grid(np.array(G_), close_u=True); ff = [z[::-1] for z in ff] if fl else ff; hd_.add('hi', vv, ff); hi_.add('hi', vv2, f2); hd_.done(); hi_.done()
for n_, deg, zs in (('LoinFL', 38, (.915, .890, .860)), ('LoinFM', 0, (.905, .848, .785)), ('LoinFR', -38, (.905, .848, .785)), ('LoinSL', 92, (.915, .880, .842)), ('LoinSR', -92, (.915, .880, .842)), ('LoinBL', 138, (.900, .842, .775)), ('LoinBM', 180, (.900, .775, .650)), ('LoinBR', -138, (.900, .842, .775))):
    a = math.radians(deg); pt = []
    for z in zs: s = np.clip((BZ - z) / (BZ - hem(a)), 0, 1.05); o = hide(np.array(a), min(s, 1))[1]; pt.append(hang_at(np.array([a]), np.array([z]), np.array([o]))[0].tolist())
    CH[n_] = ['B_Pelvis', pt, deg]
