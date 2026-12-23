"""Step 1c: boots, greaves, belt, baldric, scabbard, right bracer, left arm harness (pauldron, lames, vambrace), and the trim that
is only baked (side stripe, studs, knee cords). Detailed surfaces. Writes work/armour.blend."""
exec(open(__file__.replace('armour.py', 'helpers.py')).read())
def load(f, *names):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if n in names]
    for o in b.objects: sc.collection.objects.link(o)
    return b.objects
vest = load('vest', 'Vest')[0]; trou = load('cloth_trousers', 'trousers')[0]; slv = load('cloth_sleeve', 'sleeve')[0]; BT, BVS, BS = bvh_of(trou), bvh_of(vest, trou), bvh_of(slv); BALL = bvh_of(vest, trou, body)
X, Y, Z = np.eye(3); un = lambda a: np.asarray(a, float) / np.linalg.norm(a)
def ringer(p0, p1, front, S, keep=7, bv=None):
    """Rings round a limb: f(t, off) gives S points at parameter t of p0-p1, off outside the smoothed skin; column 0 = the `front` side, a quarter = its left."""
    ax = un(p1 - p0); f = un(front - ax * (front @ ax)); s = np.cross(ax, f); u = np.linspace(0, 2 * math.pi, S, endpoint=False); D = np.outer(np.cos(u), f) + np.outer(np.sin(u), s)
    def g(t, off=0.0, dirs=False):
        c = p0 + (p1 - p0) * t; r = np.array([(lambda h: .16 - h[3] if h[0] else np.nan)((bv or BV).ray_cast(Vector(c + d * .16), Vector(-d), .16)) for d in D]); r = np.where(np.isnan(r), np.nanmedian(r), r); F = np.fft.rfft(r); F[keep:] = 0; r = np.fft.irfft(F, S); q = c + D * (r + off)[:, None]; return (q, D, r) if dirs else q
    g.ax, g.D, g.u = ax, D, u; return g
def tubeR(name, g, prof, m): v, f = grid(np.array([g(t, o) for t, o in prof])); return fix(obj(name, v, f, m))
def solid(o, th): app(o, 'SOLIDIFY', thickness=th, offset=-1); fix(o); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
EDGE = {}
# ================================================================ boots and greaves
for s, k in (('.L', 1), ('.R', -1)):
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; S = 72; yaw = math.atan2(k * .16, 1); fw = np.array([math.sin(yaw), -math.cos(yaw), 0]); sd = np.array([math.cos(yaw), math.sin(yaw), 0])
    an2 = an + (0, .004, 0); g = ringer(np.array([kn[0], kn[1] + .006, kn[2]]), np.array([an2[0], an2[1] - .004, an2[2]]), fw, S, 6); zt = lambda z: (kn[2] - z) / (kn[2] - an[2]); u = g.u; rows = []
    for z in np.linspace(.455, .115, 46):
        q, D, r = g(zt(z), 0, True); low_ = ss(.24, .15, z); off = .0135 + .003 * low_; r2 = np.maximum(r, .046) + off; fold = ss(.26, .20, z) * ss(.115, .14, z) * (.0040 * np.sin(2 * math.pi * (z - .1) / .040 + 1.1 * np.cos(u - .5 * k) + .4 * np.sin(2 * u)) + .0015 * np.sin(2 * math.pi * z / .023 + 2 * np.cos(u))); c = q - D * r[:, None]; rows.append(c + D * (r2 + fold)[:, None])
    v, f = grid(np.array(rows)[::-1], cap0=True, cap1=True); shaft = fix(obj('Boot' + s, v, f, 'leather')); L, heel = .222, -.086; secs = []
    for x in np.linspace(0, 1, 40):
        y = heel + (L - heel) * x; hw = 1.10 * np.interp(x, [0, .03, .12, .30, .50, .68, .82, .92, .98, 1], [.014, .032, .045, .048, .046, .051, .050, .040, .022, .004]); tp = np.interp(x, [0, .03, .10, .25, .40, .52, .66, .80, .92, .98, 1], [.070, .120, .150, .158, .132, .102, .081, .072, .060, .044, .028]); a = np.linspace(0, 2 * math.pi, 40, endpoint=False); ca, sa = np.cos(a), np.sin(a); h = (tp - .020) / 2
        px = np.sign(ca) * np.abs(ca) ** .72 * hw; pz = .020 + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .95) * h; cr = .0024 * np.exp(-((x - .60) / .10) ** 2) * np.sin((x - .5) * 150) * np.clip(sa, 0, 1); secs.append(np.array([an[0], an[1], 0]) + np.outer(px - .010 * math.sin(math.pi * x) * k, sd) + np.outer(np.full(40, y), fw) + np.outer(pz + cr, Z))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj('ft', v, f, 'leather')); o = join('Boot' + s, [shaft, foot]); app(o, 'REMESH', mode='VOXEL', voxel_size=.0035); app(o, 'SMOOTH', factor=.5, iterations=7); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    out = [(heel - .004 + (L - heel + .010) * x, 1.10 * np.interp(x, [0, .02, .10, .30, .50, .68, .82, .92, .98, 1], [.014, .031, .044, .043, .046, .055, .054, .044, .026, .006]), -.010 * math.sin(math.pi * x) * k) for x in np.linspace(0, 1, 44)]
    def slab(nm, z0, z1, sel, ins=0.0):
        r = [q for i, q in enumerate(out) if sel(i / 43)]; loop = [(q[1] - ins + q[2], q[0]) for q in r] + [(-q[1] + ins + q[2], q[0]) for q in r[::-1]]; lp = np.array([np.array([an[0], an[1], 0]) + a * sd + b * fw for a, b in loop]); c = lp.mean(0); R = []
        for z, sc_ in ((z0, .985), (z0 + .002, 1), (z1 - .002, 1), (z1, .985)): q = c + (lp - c) * sc_; q[:, 2] = z; R.append(q)
        n = len(lp); return fix(obj(nm, np.array(R).reshape(-1, 3), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)] + [tuple(range(n))[::-1], tuple(3 * n + j for j in range(n))], 'sole'))
    join('Sole' + s, [slab('a', .012, .025, lambda x: True), slab('b', 0, .014, lambda x: x < .30, .002), slab('c', .002, .014, lambda x: x > .42, .003)])
    # gold rim round the top of the shaft
    tubeR('Boot_rim' + s, g, [(zt(z), .0135 + w) for z, w in ((.438, -.002), (.436, .003), (.438, .0055), (.444, .0065), (.452, .0065), (.458, .0055), (.460, .003), (.458, -.004), (.450, -.006))], 'gold')
    # greave: a plate over the front of the shin; layered chevrons below, a flared, three-pointed shield over the knee above
    M, N = 97, 240; U = np.linspace(-1, 1, M); G = np.zeros((N, M, 3)); gf_ = ringer(np.array([kn[0], kn[1] + .006, kn[2]]), np.array([an2[0], an2[1] - .004, an2[2]]), fw, S, 5)
    au = np.abs(U); zb = .142 - .024 * (1 - au) ** 1.2 + .016 * au ** 3; zt_ = .560 + .052 * np.clip(1 - au / .34, 0, 1) ** 1.1 + .046 * np.clip((au - .52) / .48, 0, 1) ** 1.3 - .016 * np.exp(-((au - .46) / .14) ** 2); cache = {}
    for i, w in enumerate(np.linspace(0, 1, N)):
        for j in range(M):
            z = zb[j] + (zt_[j] - zb[j]) * w; zz = round(min(z, .50) / .004) * .004
            if zz not in cache: cache[zz] = gf_(zt(zz), 0, True)
            q, D, r = cache[zz]; span = np.interp(z, [.12, .20, .36, .44, .60], [1.05, 1.20, 1.30, 1.30, 1.06]); a = U[j] * span * k * -1 if False else U[j] * span; rr = np.interp(a % (2 * math.pi), np.r_[u, 2 * math.pi], np.r_[r, r[0]]); d = math.cos(a) * D[0] + math.sin(a) * D[S // 4]; c = (q - D * r[:, None])[0] + (0, 0, z - zz)
            ph = (z - .168 + .070 * au[j] ** 1.0) / .054; fr_ = ph % 1; saw = ((1 - fr_) * min(1, fr_ / .16) if .0 < ph < 5.0 else 0) * .0060; keel = .0085 * math.exp(-(U[j] / .20) ** 2) + .0040 * (1 - au[j]); fl = np.interp(z, [.41, .47, .53, .61], [0, .004, .013, .034]) + .020 * ss(.53, .62, z) * au[j] ** 2
            edge = min((1 - au[j]) * .085, (w) * .42, (1 - w) * .42); rim = .0036 * ss(.0125, .0085, edge); shield = .0050 * ss(.436, .446, z + .030 * au[j] - .012 * 0); R = max(rr, .046) + .0190 + saw * (z < .45) + keel + fl + rim + shield; G[i, j] = c + d * R
    o = obj('Greave' + s, *grid(G, close_u=False), 'gold'); fix(o); me = o.data; me.update()
    if (arr(o)[N // 2 * M + M // 2] - np.array([an[0], an[1], .3])) @ nrm(o)[N // 2 * M + M // 2] < 0: me.flip_normals()
    solid(o, .0055); sp = []; pt = lambda w, a: (G[int(w * (N - 1)), int((a + 1) / 2 * (M - 1))])
    def on(w, a):
        i, j = min(N - 2, max(1, int(w * (N - 1)))), min(M - 2, max(1, int((a + 1) / 2 * (M - 1)))); n = np.cross(G[i, j + 1] - G[i, j - 1], G[i + 1, j] - G[i - 1, j]); n /= np.linalg.norm(n); c = np.array([an[0], an[1], G[i, j][2]]); return G[i, j], (n if n @ (G[i, j] - c) > 0 else -n)
    for sg in (1, -1):
        p, n = on(.80, .84 * sg); sp.append(cone('x', p - n * .001, un(n + (0, 0, .35) + sd * sg * .3), .0165, .052))
        for w, r, l in ((.64, .0105, .030), (.51, .0100, .028), (.39, .0095, .026), (.27, .0090, .024), (.15, .0085, .021)): p, n = on(w, .86 * sg); sp.append(cone('x', p - n * .001, un(n + sd * sg * .35 + (0, 0, .10)), r, l))
    join('Greave_spikes' + s, sp)
    # baked trim on the trousers: stripe down the outside with four ringed studs, two cords over the knee
    hp = J['upperleg01' + s][0]; zz = np.linspace(.985, .660, 60); c, n = [], []
    for z in zz: t = (hp[2] - z) / (hp[2] - kn[2]); ce = hp + (kn - hp) * t + (0, .012, 0); p, m = surf(ce, un([k, .10, 0]), .0004, BT); c.append(p); n.append(m)
    band('Stripe' + s, np.array(c), np.array(n), 'cord', .034, .0030); st = []
    for z in (.945, .862, .780, .700): i = int(np.argmin(abs(zz - z))); st += [stud('x', c[i] + n[i] * .0025, n[i], .0115, .35, S=20), stud('x', c[i] + n[i] * .0050, n[i], .0062, .8, S=16)]
    join('Stripe_studs' + s, st); gl = ringer(hp, kn, fw, 96, 9, BT)
    for i, z in enumerate((.640, .612)): c = gl((hp[2] - z) / (hp[2] - kn[2]), .0018); tube(f'Cord{i}' + s, c, .0052, 'cord', up=Z, S=12, closed=True)
# ================================================================ belt, buckle, baldric, scabbard
WZ, S = 1.030, 160; u = np.linspace(0, 2 * math.pi, S, endpoint=False); CW = np.array([0, .004, 0])
def waist(z, off=0.0):
    r = np.array([(lambda h: .30 - h[3])(BVS.ray_cast(Vector((CW[0] + math.cos(a) * .30, CW[1] + math.sin(a) * .30, z)), Vector((-math.cos(a), -math.sin(a), 0)))) for a in u]); F = np.fft.rfft(r); F[6:] = 0; r = np.fft.irfft(F, S) + off; return np.c_[CW[0] + np.cos(u) * r, CW[1] + np.sin(u) * r, np.full(S, z)]
W0 = np.maximum.reduce([np.linalg.norm((waist(WZ + d) - CW)[:, :2], axis=1) for d in (-.028, -.014, 0, .014, .028)]); belt = lambda dz, off: np.c_[CW[0] + np.cos(u) * (W0 + off), CW[1] + np.sin(u) * (W0 + off), WZ + dz + .006 * np.sin(u)]      # dips a little in front
v, f = grid(np.array([belt(d, o) for d, o in ((-.026, -.004), (-.026, .0085), (.026, .0085), (.026, -.004))])); fix(obj('Belt', v, f, 'belt')); rim_ = lambda n, z: fix(obj(n, *grid(np.array([belt(z + d, o) for d, o in ((-.0062, -.003), (-.0066, .009), (-.0045, .0128), (0, .0142), (.0045, .0128), (.0066, .009), (.0062, -.003))])), 'gold')); rim_('Belt_rim_up', .0255); rim_('Belt_rim_low', -.0255)
st = []
for i in range(18):
    a = -90 + 360 * (i + .5) / 18; j = int(round((a % 360) / 360 * S)) % S; p = belt(0, .0085)[j]; st.append(stud('x', p, (math.cos(u[j]), math.sin(u[j]), 0), .0085, .55, S=16))
join('Belt_studs', st); j = S * 3 // 4; p = belt(0, .010)[j]; q = []
for sc_, y in ((1, .006), (1, -.004), (.80, -.0085), (.74, -.0060), (.52, -.0060), (.20, -.0150)): q += [p + (a * sc_, y, b * sc_) for a, b in ((.040, 0), (0, .044), (-.040, 0), (0, -.044))]
fix(obj('Buckle', q, [(i + 4 * r, (i + 1) % 4 + 4 * r, (i + 1) % 4 + 4 * r + 4, i + 4 * r + 4) for r in range(5) for i in range(4)] + [(3, 2, 1, 0), (20, 21, 22, 23)], 'gold', smooth=False))
a0, a1 = np.array([.150, 0, 1.52]), np.array([-.165, 0, 1.062]); l = un(a0 - a1); cc = (a0 + a1) / 2 + (0, .008, 0); T = 200; ph = np.linspace(0, 2 * math.pi, T, endpoint=False); R = []
for a in ph:
    d = math.cos(a) * l + math.sin(a) * Y; h = BALL.ray_cast(Vector(cc + d * .33), Vector(-d), .33); R.append(.33 - h[3] if h[0] else np.nan)
R = np.array(R); R = np.where(np.isnan(R), np.nanmedian(R), R); R = np.minimum(R, .285); conv = R.copy()                      # a strap under tension spans hollows
D = np.outer(np.cos(ph), l) + np.outer(np.sin(ph), Y); Q = np.c_[np.cos(ph) * R, np.sin(ph) * R]
H2 = hull2(Q); H3 = np.roll(H2, -1, 0)
def hull_r(a):
    """Where the ray at angle a leaves the hull."""
    d = np.array([math.cos(a), math.sin(a)]); e = H3 - H2; den = d[0] * e[:, 1] - d[1] * e[:, 0]; den = np.where(abs(den) < 1e-12, 1e-12, den); t = (H2[:, 0] * e[:, 1] - H2[:, 1] * e[:, 0]) / den; w = (H2[:, 0] * d[1] - H2[:, 1] * d[0]) / den; return t[(t > 0) & (w >= -1e-6) & (w <= 1 + 1e-6)].min()
Rh = np.array([hull_r(a) for a in ph]); R = np.maximum(R, Rh * .985); R = np.maximum(smooth_closed(R, 22), R - .002) + .002; c = cc + D * R[:, None]; nm = [near(p, 0, BALL)[1] for p in c]; nm = smooth_closed(np.array(nm), 10); nm = nm / np.linalg.norm(nm, axis=1)[:, None]; nm = nm * .5 + D * .5
c = c.copy(); c[:, 2] -= .040 * ss(1.30, 1.06, c[:, 2])      # the hip end lies behind the belt
band('Baldric', c, nm, 'belt', .036, .0055, True); fr = np.argmin(np.linalg.norm(c - np.array([.028, -.16, 1.33]), axis=1)); t = un(c[fr + 1] - c[fr - 1]); n = un(nm[fr] - t * (nm[fr] @ t)); b = np.cross(t, n); p = c[fr] + n * .0075
tube('Baldric_buckle', [p + t * x + b * y for x, y in [(-.021, -.024), (.021, -.024), (.0245, -.0205), (.0245, .0205), (.021, .024), (-.021, .024), (-.0245, .0205), (-.0245, -.0205)]], .0038, 'gold', up=n, S=10, closed=True)
# scabbard on the left hip: brown leather in a gold frame, slanted tip
top = belt(0, .010)[int(S * .035)]; d = un([.36, .30, -.86]); sn = un(np.array([1, -.10, .35]) - d * (np.array([1, -.10, .35]) @ d)); sw = np.cross(d, sn); H0 = top + np.array([.030, .010, .004]); Ls = .64
def plate(off, wd, z0=0.0, z1=1.0, slant=.055):
    a = [(-wd, z0 * Ls), (wd, z0 * Ls), (wd * .92, z1 * Ls - slant - off), (-wd * .92, z1 * Ls - off)]; return a
def slabq(name, layers, m):
    q = []
    for pts, h_ in layers: q += [H0 + sw * a + d * b + sn * h_ for a, b in pts]
    n = 4; F = [(i + n * r, (i + 1) % n + n * r, (i + 1) % n + n * r + n, i + n * r + n) for r in range(len(layers) - 1) for i in range(n)] + [(3, 2, 1, 0), tuple(n * (len(layers) - 1) + i for i in range(n))]; return fix(obj(name, q, F, m, smooth=False))
H0 = H0 + sn * .010; T_ = .0165; SW = lambda z: np.interp(z / Ls, [0, .15, .55, .88, 1], [.0355, .0345, .0370, .0410, .0400])
def scab(name, zs, sec, low):
    """zs: (place 0..1, scale, collar?); sec: (share of the half width, share of the thickness, gold?) round the section. The end is cut on a slant."""
    q, F, M_ = [], [], []; n_ = len(sec)
    for z, sc_, g_ in zs:
        z_ = z * Ls; w = SW(z_)
        for a, h, gg in sec: hh = h if not (g_ and abs(h) < 1 and abs(a) < .9) else math.copysign(1, h); q.append(H0 + sw * a * w * sc_ + sn * hh * T_ * sc_ + d * (z_ - .055 * (a + 1) / 2 * ss(.80, 1, z)))
    for r in range(len(zs) - 1):
        for i in range(n_): F.append((i + n_ * r, (i + 1) % n_ + n_ * r, (i + 1) % n_ + n_ * r + n_, i + n_ * r + n_)); M_.append(1 if (zs[r][2] and zs[r + 1][2]) or (sec[i][2] and sec[(i + 1) % n_][2]) else 0)
    F += [tuple(range(n_))[::-1], tuple(n_ * (len(zs) - 1) + i for i in range(n_))]; M_ += [0, 1]; o = obj(name, q, F, 'scab', smooth=False); o.data.materials.append(mat('gold')); [setattr(p_, 'material_index', m_) for p_, m_ in zip(o.data.polygons, M_)]; return fix(o)
half = [(1, -.30, 1), (1, .30, 1), (.95, .72, 1), (.88, 1, 1), (.70, 1, 1), (.64, .74, 1), (.60, .72, 0), (0, .84, 0), (-.60, .72, 0), (-.64, .74, 1), (-.70, 1, 1), (-.88, 1, 1), (-.95, .72, 1)]; sec = half + [(-a, -h, g_) for a, h, g_ in half]
body_z = [(z, 1.0 + (.05 if k_ % 2 else 0) * 0, 0) for k_, z in enumerate(np.linspace(.078, .845, 14))]
scab('Scabbard', [(0, 1.02, 1), (.004, 1.16, 1), (.012, 1.20, 1), (.020, 1.14, 1), (.052, 1.12, 1), (.060, 1.20, 1), (.068, 1.18, 1), (.074, 1.02, 1)] + body_z + [(.850, 1.02, 1), (.856, 1.16, 1), (.868, 1.17, 1), (.878, 1.09, 1), (.975, 1.07, 1), (.992, 1.02, 1), (1, .90, 1)], sec, 0)
half = [(1, -.42, 1), (1, .42, 1), (.80, 1, 1), (.68, .95, 0), (-.68, .95, 0), (-.80, 1, 1)]; half = [(1, .42, 1), (.74, 1, 1), (-.74, 1, 1), (-1, .42, 1)]
lo_ = scab('LOW_Scabbard', [(0, 1.14, 1), (.072, 1.17, 1), (.0725, 1.0, 0), (.46, 1.0, 0), (.850, 1.0, 0), (.8505, 1.15, 1), (1, 1.02, 1)], half + [(-a, -h, g_) for a, h, g_ in half], 1)
for p_ in lo_.data.polygons:                               # the flat of the blade side is leather between the collars
    if p_.material_index == 1 and abs(p_.normal.dot(Vector(sn))) > .9 and .075 < (np.array(p_.center) - H0) @ d / Ls < .84: p_.material_index = 0
tube('Scabbard_ring', [H0 + d * .185 + sw * a + sn * b for a, b in ((-.037, -.012), (-.028, -.0185), (.028, -.0185), (.037, -.012), (.037, .012), (.028, .0185), (-.028, .0185), (-.037, .012))], .0045, 'gold', up=d, S=10, closed=True)
pin = H0 - sn * .016; q = [belt(0, .0145)[int(S * .035) - 3], pin + d * .012 + sn * .004]; tube('Frog', spline([top + (0, 0, .010), top + (.014, 0, .004), H0 - sn * .019 + d * .02, H0 - sn * .019 + d * .05], 14), .0090, 'belt', up=Y, S=10)
# ================================================================ right bracer
e, w_ = J['lowerarm01.R'][0], J['wrist.R'][0]; g = ringer(e, w_, np.array([-1., -.2, .3]), 80, 5); Ln = np.linalg.norm(w_ - e); tt = lambda m: 1 - m / Ln      # metres up from the wrist
tubeR('Bracer.R', g, [(tt(m), o) for m, o in ((.004, .001), (.002, .0065), (.02, .0085), (.07, .0095), (.13, .0105), (.168, .0140), (.170, .0060))], 'navy'); rr = lambda n, m, o: tubeR(n, g, [(tt(m + a), o + b) for a, b in ((-.0095, -.004), (-.0100, .003), (-.0075, .0075), (0, .0088), (.0075, .0075), (.0100, .003), (.0095, -.004))], 'gold'); rr('Bracer_rim_low.R', .012, .0065); rr('Bracer_rim_up.R', .166, .0125); st = []
for c_ in range(6):
    for m in (.050, .090, .130): q, D, r = g(tt(m), .0095, True); i = int((c_ + (.5 if m == .090 else 0)) / 6 * 80) % 80; st += [stud('x', q[i], D[i], .0088, .55, S=14)]
join('Bracer_studs.R', st)
# ================================================================ left arm: bracer, vambrace with elbow point, lames, pauldron
sh, e, w_ = (J[n][0] for n in ('upperarm01.L', 'lowerarm01.L', 'wrist.L')); Ln = np.linalg.norm(w_ - e); outd = un([.90, .42, .30]); g = ringer(e, w_, outd, 96, 5, BS); rr('Bracer_rim_low.L', .012, .0050) if False else tubeR('Bracer_rim_low.L', g, [(tt(m), o) for m, o in ((.0015, .000), (.001, .0080), (.0035, .0125), (.011, .0138), (.0185, .0125), (.021, .008), (.0205, .000))], 'gold')
def wrap(name, g, ts, te, half, off, U_=65, V_=80, shape=lambda u, w: (0., 0.), rim=.0036, th=.005, border=.0115, size=.1):
    """A plate wrapped round a limb: t from ts to te, +-half radians about the ring's column 0. shape(u, w) -> (extra t, extra stand-off)."""
    G = np.zeros((V_, U_, 3)); S_ = len(g.u); TS = np.linspace(.02, .97, 48); RR = [g(t, 0, True) for t in TS]; CC = np.array([(q - D * r_[:, None])[0] for q, D, r_ in RR]); RM = np.array([r_ for _, _, r_ in RR]); RM = gauss(RM, (3.0, 0)); D = g.D; aa = np.r_[g.u, 2 * math.pi]; RM = np.c_[RM, RM[:, 0]]
    for i, w in enumerate(np.linspace(0, 1, V_)):
        for j, uu in enumerate(np.linspace(-1, 1, U_)):
            dt, dof = shape(uu, w); t = ts + (te - ts) * w + dt; tc = min(.97, max(.02, t)); fi = (tc - .02) / .95 * 47; i0_ = min(46, int(fi)); fr_ = fi - i0_; a = uu * half; rr_ = np.interp(a % (2 * math.pi), aa, RM[i0_] * (1 - fr_) + RM[i0_ + 1] * fr_); dd = math.cos(a) * D[0] + math.sin(a) * D[S_ // 4]; c = CC[0] + (CC[-1] - CC[0]) * (t - .02) / .95; ed = min((1 - abs(uu)) * half * .06, min(w, 1 - w) * size); G[i, j] = c + dd * (rr_ + off + dof + rim * ss(border, border * .65, ed))
    o = obj(name, *grid(G, close_u=False), 'gold'); fix(o); c0 = np.mean(G[:, U_ // 2], 0); i0 = V_ // 2 * U_ + U_ // 2
    if (g(np.clip((ts + te) / 2, .02, .97)).mean(0) - G[V_ // 2, U_ // 2]) @ nrm(o)[i0] > 0: o.data.flip_normals()
    solid(o, th)
    def at(uu, w): i, j = min(V_ - 2, max(1, int(w * (V_ - 1)))), min(U_ - 2, max(1, int((uu + 1) / 2 * (U_ - 1)))); n = un(np.cross(G[i, j + 1] - G[i, j - 1], G[i + 1, j] - G[i - 1, j])); dd = G[i, j] - g(np.clip(ts + (te - ts) * w, .02, .97)).mean(0); return G[i, j], (n if n @ dd > 0 else -n)
    return o, at
g.L = Ln
def vsh(u_, w):                                            # three overlapping steps; the upper end runs out in a flared point beyond the elbow
    a = abs(u_); tip = np.clip(1 - a / .75, 0, 1) ** 1.25; st0 = (w * 3.0 + .30 * a) % 1.0; step = st0 if st0 < .90 else (1 - st0) * 9.0; return -(1 - w) ** 2.2 * .30 * tip - .02 * a * (w > .9), .0045 * step + .038 * (1 - w) ** 2.6 * tip + .006 * (1 - a) + .003 * (1 - w)
_, at = wrap('Vambrace', g, .10, .86, 1.10, .0085, shape=vsh, size=.19); sp = []
for uu, w, r, l in ((0, .22, .0135, .046), (0, .50, .0120, .038), (0, .78, .0105, .032), (.52, .30, .0100, .028), (-.52, .30, .0100, .028)): p, n = at(uu, w); sp.append(cone('x', p - n * .001, un(n - g.ax * .25), r, l))
join('Vambrace_spikes', sp); gu = ringer(sh, e, un([.92, .12, .55]), 96, 5, BS); gu.L = np.linalg.norm(e - sh); sp = []
for i, (ts, te, of) in enumerate(((.38, .60, .0240), (.54, .73, .0180), (.67, .85, .0120))): _, at = wrap(f'Lame{i + 1}', gu, ts, te, 1.42 - .06 * i, of, V_=36, shape=lambda u_, w: (.035 * (1 - abs(u_)) ** 1.5 * w + .02 * abs(u_) * (1 - w) * 0, .0070 * w), size=.055, border=.0085); p, n = at(0, .52); sp.append(cone('x', p - n * .001, un(n + (0, 0, .35)), .0125, .038)) if i else None
join('Lame_spikes', sp)
C_ = np.array([.222, -.004, 1.408]); Rx, Ry, Rz = .172, .172, .165; M, N = 81, 96; G = np.zeros((N, M, 3)); th0, th1 = math.radians(116), math.radians(-8)
for i, w in enumerate(np.linspace(0, 1, N)):
    for j, uu in enumerate(np.linspace(-1, 1, M)):
        a = abs(uu); th = th0 + (th1 - th0) * w; ph = uu * math.radians(74); wav = .10 * w ** 3 * math.cos(uu * 2.2 * math.pi) * (1 - .3 * a); th -= wav * 1.0; edge = min((1 - a) * .17, min(w, 1 - w) * .34); lip = .0048 * ss(.0145, .0095, edge); st_ = (1 - ss(0, .13, w)); rad = 1.0; p = np.array([math.cos(th) * Rx * math.cos(ph) ** .8, math.sin(ph) * Ry, math.sin(th) * Rz * math.cos(ph) ** .8]); n = un(p / np.array([Rx, Ry, Rz]) ** 2); ridge = .0045 * math.exp(-((w - .60) / .022) ** 2) + .0045 * math.exp(-((w - .80) / .022) ** 2); G[i, j] = C_ + p + n * (lip + ridge) + np.array([.004, 0, .030]) * st_ ** 1.5 * (1 - .35 * a)
with bpy.data.libraries.load(str(P / 'work/vest.blend')) as (a_, b_): b_.objects = [n for n in a_.objects if n in ('Vest', 'Trim_neck', 'Trim_arm.L')]
VB_ = [bvh_of(x) for x in b_.objects]; [bpy.data.objects.remove(x) for x in list(b_.objects)]; up_ = np.array([.30, 0, .954]); li = np.zeros((N, M))      # the plate lies over the vest's strap and its trims, never through them
for i in range(N):
    for j in range(M):
        for t_ in VB_:
            h = t_.find_nearest(Vector(G[i, j]), .06)
            if h[0] is None or h[1][2] < .25: continue
            li[i, j] = max(li[i, j], (.0125 - (G[i, j] - np.array(h[0])) @ np.array(h[1])) / max(.45, float(np.array(h[1]) @ up_)))
print('pauldron lifted by mm', round(li.max() * 1e3, 1)); li0 = li.copy()
for _ in range(40): e_ = np.pad(li, 1, mode='edge'); li = np.maximum(li0, .2 * (e_[1:-1, 1:-1] + e_[:-2, 1:-1] + e_[2:, 1:-1] + e_[1:-1, :-2] + e_[1:-1, 2:]))
G = G + li[..., None] * up_
o = obj('Pauldron', *grid(G, close_u=False), 'gold'); fix(o); i0 = N // 2 * M + M // 2
if (G[N // 2, M // 2] - C_) @ nrm(o)[i0] < 0: o.data.flip_normals()
solid(o, .006); sp = []
for w, uu, r, l in ((.34, -.05, .0205, .066), (.52, -.50, .0170, .050), (.52, .50, .0170, .050), (.66, 0, .0190, .060), (.90, -.32, .0150, .044), (.90, .32, .0150, .044)):
    i, j = int(w * (N - 1)), int((uu + 1) / 2 * (M - 1)); n = un(np.cross(G[i, j + 1] - G[i, j - 1], G[i + 1, j] - G[i - 1, j])); n = n if n @ (G[i, j] - C_) > 0 else -n; sp.append(cone('x', G[i, j] - n * .001, un(n + (0, 0, .30)), r, l, S=10))
join('Pauldron_spikes', sp)
for x in (vest, trou, slv, body): bpy.data.objects.remove(x)
save('armour')
