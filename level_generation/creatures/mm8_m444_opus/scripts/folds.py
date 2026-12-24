"""Step 1b2: the folds the simulation leaves out: crescents over the gathered trouser legs and behind the knee, elbow folds and gathers of the
sleeves, the bloused waist of the jumper. Reads work/cloth_*.blend, writes work/folds.npz (vertices, faces padded with -1)."""
exec(open(__file__.replace('folds.py', 'helpers.py')).read())
from math import pi
KN = J['lowerleg01.L'][0][2]; un = lambda v: np.asarray(v, float) / np.linalg.norm(v); wrap = lambda a: (a + pi) % (2 * pi) - pi; out = {}
def mesh_of(n):
    with bpy.data.libraries.load(str(P / f'work/cloth_{n}.blend')) as (a, b): b.objects = [n]
    m = b.objects[0].data; m.update(); return np.array([v.co[:] for v in m.vertices]), np.array([v.normal[:] for v in m.vertices]), [tuple(p.vertices) for p in m.polygons]
def polar(v, a, b, fwd):
    """Length along a->b, angle round it (0 = fwd), radius."""
    d = un(b - a); X = un(np.asarray(fwd, float) - d * (np.asarray(fwd) @ d)); Y = np.cross(d, X); r = v - a; l = r @ d; return l, np.arctan2(r @ Y, r @ X), np.linalg.norm(r - np.outer(l, d), axis=1)
crest = lambda d, w: np.exp(-(np.sqrt(d * d + (.22 * w) ** 2) - .22 * w) / w)      # heavy cloth folds with a crisp crest and flat sides; round waves look like rubber
def crescent(l, a, l0, a0, wa, sag, s, amp, tilt=0.0):
    """One fold: a crest with a groove under it, sagging in the middle and dying out sideways."""
    da = wrap(a - a0); d = l - l0 - tilt * da - sag * np.clip(1 - (da / wa) ** 2, -1, 1); return 1.25 * amp * (crest(d, .85 * s) - .80 * crest(d - 1.35 * s, .45 * s)) * np.exp(-(np.abs(da) / wa) ** 3)
def pull(s, z, pts, amp, w0, w1, per=None):
    """A fold that a tight spot pulls into the cloth: strongest and narrow near its first point, broad and flat at the last. s, z: the unrolled cloth, per: its girth."""
    c = spline(np.c_[np.array(pts, float), np.zeros(len(pts))], 30)[:, :2]; best = np.full(len(s), 9.); tt = np.zeros(len(s)); sg = np.zeros(len(s))
    for sh in ((0,) if per is None else (-per, 0, per)):
        for i in range(29):
            a, b = c[i], c[i + 1]; e = b - a; L = e @ e; x, y = s + sh - a[0], z - a[1]; t = np.clip((x * e[0] + y * e[1]) / L, 0, 1); d = np.hypot(x - t * e[0], y - t * e[1]); m = d < best; best = np.where(m, d, best); tt = np.where(m, (i + t) / 29, tt); sg = np.where(m, np.sign(e[0] * y - e[1] * x), sg)
    w = w0 + (w1 - w0) * tt; return amp * (crest(best, w) - .7 * crest(best * sg * (np.sign(e[0]) or 1) + 1.5 * w, .6 * w)) * ss(-.02, .12, tt) * (1 - tt) ** .6
def buckle(l, a, lam, k, ph, amp):
    """Zigzag folds of a gathered tube: crests run up and down round the limb and meet in points."""
    x = l / lam + .42 * np.abs(((a / (2 * pi) * k + ph) % 1) * 2 - 1) + .10 * np.sin(2 * a + 7 * ph) + .13 * np.sin(l * 31 + 3 * a); f = np.abs((x % 1) * 2 - 1); return amp * (f ** 1.25 - .45) * (.72 + .28 * np.sin(3 * a + 11 * l + ph))
def relax(v, F, w, n):
    e = np.array(sorted({(min(a, b), max(a, b)) for f in F for a, b in zip(f, f[1:] + f[:1])})); c = np.bincount(e.ravel(), minlength=len(v))[:, None]
    for _ in range(n): q = np.zeros_like(v); np.add.at(q, e[:, 0], v[e[:, 1]]); np.add.at(q, e[:, 1], v[e[:, 0]]); v = v + (q / c - v) * w[:, None]
    return v
# ------------------------------------------------------------ trousers
v, n, F = mesh_of('trousers'); h = np.zeros(len(v))
v = relax(v, F, .7 * np.exp(-(np.maximum(0, np.abs(v[:, 0]) - .02) / .02) ** 2) * ss(.72, .78, v[:, 2]) * ss(.95, .90, v[:, 2]), 50)
for s, k in (('.L', 1), ('.R', -1)):
    a, b, c = J['upperleg01' + s][0], J['lowerleg01' + s][0], J['foot' + s][0]; m = v[:, 0] * k > 0; l, an, r = polar(v, b, c, (0, -1, 0)); an = an * k; z = v[:, 2]      # an: 0 front, +: towards his own side
    q = np.zeros(len(v))                                    # crescents over the gather, heaviest in front and outside; the two legs differ
    P_ = [(-.022, .25, 1.25, .020, .0150, .0105, .004), (-.066, -.75, 1.0, .016, .0135, .0085, -.012), (-.078, 1.35, .95, .016, .0140, .0090, .010), (-.120, .35, .85, .015, .0130, .0062, .006), (-.030, 2.75, 1.10, .018, .0150, .0095, 0), (-.082, 2.45, .90, .014, .0125, .0085, .010), (-.128, -2.7, .80, .014, .0125, .0070, -.008), (-.172, 2.95, .75, .012, .0120, .0050, .004)] if k > 0 else [(-.030, -.15, 1.20, .022, .0155, .0110, -.006), (-.074, .85, 1.0, .017, .0140, .0090, .014), (-.092, -1.20, .95, .015, .0130, .0080, -.010), (-.140, .05, .80, .014, .0125, .0058, .004), (-.024, 2.95, 1.10, .018, .0150, .0100, 0), (-.070, -2.45, .95, .015, .0130, .0085, -.008), (-.112, 2.75, .85, .014, .0125, .0072, .010), (-.160, -2.9, .70, .012, .0120, .0048, 0)]
    for l0, a0, wa, sag, sg, amp, tl in P_: q += crescent(l, an, l0, a0, wa, sag, sg, amp, tl)
    q += .013 * np.exp(-((z - (KN - .040)) / .036) ** 2)                                                                     # the bag that hangs over the gather
    q += buckle(l, an, .052, 3, .15 + .3 * (k > 0), .0085) * ss(KN + .030, KN - .010, z) * ss(KN - .122, KN - .095, z)          # zigzag folds of the cloth that sits on the boot
    lt, at, rt = polar(v, a, b, (0, -1, 0)); at = at * k                                                                   # thigh: pulls from the crotch and the hip
    G_ = .095; S_, per = -at * G_, 2 * pi * G_; j_ = .008 * k
    for pts, am, w0, w1 in (                                 # unrolled leg: x 0 in front, + outside, +-.30 behind; the crotch lies at x -.15, z .78
        ([(-.135, .795), (-.075, .835 + j_), (.010, .862), (.090, .868)], .0085, .007, .016), ([(-.130, .775), (-.060, .792), (.030, .802 + j_), (.110, .795)], .0095, .008, .018), ([(-.128, .750), (-.070, .742 - j_), (.000, .728), (.065, .700)], .0080, .008, .017), ([(-.125, .722), (-.080, .690), (-.030, .650 + j_), (.010, .600)], .0065, .008, .016),
        ([(-.165, .800), (-.215, .838), (-.275, .858 - j_), (-.350, .868)], .0065, .008, .018), ([(-.170, .772), (-.225, .782), (-.290, .775 + j_), (-.370, .752)], .0090, .008, .018), ([(-.170, .742), (-.220, .728), (-.280, .700), (-.340, .660 - j_)], .0075, .008, .017),      # behind, under the seat
        ([(-.085, KN + .030), (-.050, KN + .070), (.000, KN + .098), (.050, KN + .150 + j_)], .0085, .007, .015), ([(.095, KN + .025), (.060, KN + .060), (.015, KN + .075), (-.050, KN + .125)], .0080, .007, .015), ([(-.090, KN + .005), (-.040, KN + .028), (.020, KN + .036 - j_), (.080, KN + .062)], .0080, .007, .014),      # from the knee
        ([(-.120, KN + .040), (-.190, KN + .060), (-.260, KN + .055 + j_), (-.330, KN + .080)], .0090, .007, .014), ([(.130, KN + .070), (.200, KN + .095), (.270, KN + .090 - j_), (.330, KN + .120)], .0085, .007, .014), ([(-.110, KN + .110), (-.180, KN + .135), (-.250, KN + .130), (-.310, KN + .155)], .0060, .008, .015),
        ([(.150, 1.010), (.140, .930), (.155, .850 + j_), (.140, .770)], .0050, .010, .020), ([(.060, 1.015), (.040, .950), (.045, .890), (.030, .840)], .0045, .009, .018)):      # hangs from the belt
        q += pull(S_, z, pts, am, w0, w1, per)
    q += .0040 * np.sin(6 * an + 1.3 * k + 3 * np.sin(an)) * ss(.62, .50, z) * ss(KN - .125, KN - .075, z)                   # gathers run up from the band
    if k < 0: q *= 1 - .9 * np.exp(-((lt - .232) / .022) ** 2)            # the strap round the leg presses the folds flat
    h += np.where(m, q, 0) * ss(.0, .03, v[:, 0] * k)
ab = np.arctan2(v[:, 1] + .012, v[:, 0]); h += .0050 * (np.abs(((ab / (2 * pi) * 15 + .25 * np.sin(3 * ab) + .12 * np.sin(7 * ab)) % 1) * 2 - 1) ** 1.4 - .4) * ss(.925, 1.005, v[:, 2]) * (.7 + .3 * np.sin(5 * ab + 1))      # gathers under the belt
VT = BVHTree.FromPolygons(v.tolist(), F); back = lambda x, z: (lambda h_: h_[0].y if h_[0] else np.nan)(VT.ray_cast(Vector((x, .4, z)), Vector((0, -1, 0))))      # the cloth spans the seat
for i in np.nonzero((v[:, 1] > .02) & (np.abs(v[:, 0]) < .085) & (v[:, 2] > .80))[0]:
    y_ = np.nanmean([back(-.070, v[i, 2]), back(.070, v[i, 2])]) + .010 * (1 - (v[i, 0] / .085) ** 2); w_ = float(ss(.085, .050, abs(v[i, 0])) * ss(.80, .86, v[i, 2])); v[i, 1] += max(0, y_ - v[i, 1]) * w_
v = v + n * h[:, None]; v = relax(v, F, np.full(len(v), .35) * ss(KN - .115, KN - .10, v[:, 2]), 1); v[:, 2] -= .012 * np.exp(-((v[:, 2] - (KN - .055)) / .030) ** 2)

for s, k in (('.L', 1), ('.R', -1)):                       # the hem hangs over the boot, whose shaft follows the calf
    b, c = J['lowerleg01' + s][0], J['foot' + s][0]
    for i in np.nonzero((v[:, 0] * k > 0) & (v[:, 2] < KN - .05))[0]:
        ce = b + (c - b) * (b[2] - v[i, 2]) / (b[2] - c[2]) + [0, .013, 0]; d = v[i] - ce; r = np.linalg.norm(d[:2]); dr = np.array([d[0], d[1], 0]) / r; H_ = BV.ray_cast(Vector(ce), Vector(dr), .15); w = float(ss(KN - .05, KN - .09, v[i, 2])); want = max((H_[3] if H_[0] else .06) + .0150, .0725 + .0060 * max(0, -dr[1]) ** 2)
        if want > r: v[i] = v[i] + dr * (want - r) * w
v = relax(v, F, np.full(len(v), .5) * ss(KN - .06, KN - .09, v[:, 2]), 5); out['trousers'] = (v, F); print('trousers relief mm', (h.min() * 1000).round(1), (h.max() * 1000).round(1))
# ------------------------------------------------------------ jumper
v, n, F = mesh_of('jumper'); h = np.zeros(len(v)); z = v[:, 2]; arm = np.zeros(len(v))
for s, k in (('.L', 1), ('.R', -1)):
    a, b, c = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]; l1, a1, r1 = polar(v, a, b, (0, -1, 0)); l2, a2, r2 = polar(v, b, c, (0, -1, 0)); a1, a2 = a1 * k, a2 * k; L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); l = np.where(l2 > 0, l2, np.minimum(l1 - L1, 0)); m = (v[:, 0] * k > a[0] * k + .02); an = np.where(l2 > 0, a2, a1); q = np.zeros(len(v))
    # an: 0 front (inside of the elbow), +-pi behind
    for l0, a0, wa, sag, sg, amp, tl in ([(-.030, .15, 1.05, .016, .0135, .0085, .006), (.012, -.35, 1.0, .014, .0125, .0078, -.010), (.052, .45, .95, .014, .0130, .0070, .012), (-.075, -.3, .85, .012, .0130, .0055, -.014), (.105, -.2, 1.2, .018, .0140, .0078, .006), (.150, .7, 1.2, .018, .0145, .0085, -.008), (.140, -2.3, 1.1, .016, .0140, .0070, .006), (-.120, .8, .8, .010, .0130, .0045, .02), (.075, 2.6, .9, -.012, .0130, .0045, 0)] if k > 0 else [(-.040, -.1, 1.05, .016, .0135, .0085, -.006), (.004, .35, 1.0, .015, .0130, .0080, .012), (.046, -.35, .95, .014, .0125, .0068, -.012), (-.088, .35, .85, .012, .0130, .0055, .014), (.096, .3, 1.2, .018, .0140, .0080, -.008), (.146, -.5, 1.2, .018, .0145, .0085, .010), (.132, 2.4, 1.1, .016, .0140, .0072, -.006), (-.135, -.7, .8, .010, .0130, .0045, -.02), (.080, -2.7, .9, -.012, .0130, .0045, 0)]): q += crescent(l, an, l0, a0, wa, sag, sg, amp, tl)
    q += buckle(l, an, .060, 3, .2 + .35 * (k > 0), .0068) * (ss(-.085, -.020, l) * ss(.215, .130, l))                       # zigzag folds round the elbow and down the sleeve
    q += .0085 * np.exp(-((l2 - (L2 - .125)) / .038) ** 2) * (l2 > 0) + .0030 * np.sin(9 * a2 + 2 * np.sin(2 * a2 + k)) * ss(L2 - .15, L2 - .09, l2) * ss(L2 - .03, L2 - .06, l2)                  # the sleeve pouches over the cuff
    h += np.where(m, q, 0) * ss(.0, .06, l1); arm = np.maximum(arm, m * ss(.0, .06, l1))
at = np.arctan2(v[:, 1] + .012, v[:, 0]); tr = 1 - arm; w = tr * ss(1.055, 1.075, z)
h += w * .0190 * np.exp(-((z - 1.092 - .006 * np.sin(2 * at + 1)) / .024) ** 2)                                              # bloused over the belt
for a0, z0, wa, sg, amp, sag in ((-1.0, 1.128, .75, .012, .0062, .014), (-2.25, 1.142, .70, .012, .0068, .016), (.05, 1.135, .60, .012, .0062, .014), (3.0, 1.130, .65, .012, .0065, .012), (1.55, 1.138, .85, .013, .0070, .016), (-1.55, 1.172, .55, .012, .0040, .012), (2.45, 1.178, .55, .012, .0048, .014), (.6, 1.180, .50, .012, .0045, .012)): h += w * crescent(-z, at, -z0, a0, wa, sag, sg, amp)
h += w * .0095 * (np.abs(((at / (2 * pi) * 17 + .3 * np.sin(3 * at + 1) + .13 * np.sin(8 * at)) % 1) * 2 - 1) ** 1.3 - .42) * ss(1.150, 1.085, z) * (.65 + .35 * np.sin(5 * at + 2))
St, pt = at * .150, 2 * pi * .150                           # unrolled trunk: x -.236 in front, .236 behind, 0 his left side, +-.471 his right
for c0, d0 in ((0., 1), (.471, -1)):
    for pts, am, w0, w1 in (([(-.045, 1.330), (-.090, 1.352), (-.140, 1.385), (-.180, 1.425)], .0075, .008, .018), ([(-.050, 1.300), (-.105, 1.300), (-.165, 1.315), (-.215, 1.340)], .0090, .008, .018), ([(-.045, 1.268), (-.100, 1.245), (-.150, 1.215), (-.190, 1.170)], .0080, .009, .019), ([(-.020, 1.250), (-.040, 1.205), (-.055, 1.160), (-.050, 1.120)], .0070, .009, .017),
        ([(.045, 1.335), (.095, 1.362), (.145, 1.392), (.190, 1.420)], .0070, .008, .018), ([(.050, 1.300), (.110, 1.298), (.170, 1.290), (.230, 1.300)], .0085, .008, .019), ([(.045, 1.262), (.095, 1.232), (.140, 1.195), (.175, 1.150)], .0080, .009, .019)):
        q_ = np.array(pts) + [0, .010 * (d0 < 0)]; q_[:, 0] = c0 + d0 * q_[:, 0]; h += tr * pull(St, z, q_, am, w0, w1, pt)
v = v + n * h[:, None]; v = relax(v, F, np.full(len(v), .35) * ss(1.050, 1.062, z), 1); v[:, 2] -= .010 * tr * np.exp(-((v[:, 2] - 1.085) / .024) ** 2)
for s, k in (('.L', 1), ('.R', -1)):                       # the sleeve's end stays inside the cuff
    b, c = J['lowerarm01' + s][0], J['wrist' + s][0]; L2 = np.linalg.norm(c - b); d = (c - b) / L2; q = (v - b) @ d - L2; m = (v[:, 0] * k > .26) & (q > -.14); ce = b + np.outer(q + L2, d); r = v - ce; rr = np.linalg.norm(r, axis=1); lim = np.interp(q, [-.14, -.112, -.102, -.06], [.2, .064, .0545, .050]); v[m] = (ce + r * np.minimum(1, lim / np.maximum(rr, 1e-6))[:, None])[m]
out['jumper'] = (v, F); print('jumper relief mm', (h.min() * 1000).round(1), (h.max() * 1000).round(1))
np.savez(P / 'work/folds.npz', **{f'{k}_v': a for k, (a, f) in out.items()}, **{f'{k}_f': np.array([list(q) + [-1] * (4 - len(q)) for q in f]) for k, (a, f) in out.items()})
