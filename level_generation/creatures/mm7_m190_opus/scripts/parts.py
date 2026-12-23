"""Step 1c: armour, cloth and leather as smooth, detailed surfaces (high). Writes work/parts.blend. Everything is a loft (grid), so low.py can thin it by its own rows."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read())
rad, deg = math.radians, math.degrees
# ---------------------------------------------------------------- cuirass: a front and a back plate, muscled as in the sprite, with rolled rims
def plate(name, back):
    U, V_ = 97, 84; Z0, Z1 = .738, 1.012 if not back else 1.028; vz = np.linspace(0, 1, V_); q = np.linspace(-1, 1, U)
    lim = spline([(0, 73), (.25, 74), (.45, 70), (.60, 58), (.78, 47), (1, 46)], 200) if not back else spline([(0, 74), (.25, 75), (.45, 71), (.60, 60), (.78, 50), (1, 47)], 200); out, rows = [], []
    for v in vz:
        ph = rad(np.interp(v, lim[:, 0], lim[:, 1])); z = Z0 + (Z1 - Z0) * v; phi = (math.pi / 2 if back else -math.pi / 2) + q * ph * (-1 if back else 1); zz = z + (.022 * np.cos(q * math.pi / 2) ** 2 - .016) * (1 - v) ** 3 * (-1 if not back else -.4); p = trunk(zz, .008, phi); ax = np.abs(p[:, 0])
        if not back: zz = zz - .013 * np.sin(math.pi * np.clip(ax / .155, 0, 1)) * np.exp(-((z - .876) / .034) ** 2); p = trunk(zz, .008, phi)      # the rows of the grid follow the lower edge of the chest
        else: zz = zz + .25 * (np.clip(ax, .03, .13) - .083) * np.exp(-((z - .872) / .030) ** 2); p = trunk(zz, .008, phi)
        x = p[:, 0]; ax = np.abs(x); zc = np.full(U, z)
        if not back:
            d = .018 * bump(ax, zc, .080, .915, .064, .040) - .0050 * np.exp(-(x / .009) ** 2) * ss(.75, .79, zc) * ss(.965, .92, zc)      # chest
            d -= .0100 * np.exp(-((zc - .873) / .0095) ** 2) * ss(.158, .115, ax)      # its lower edge
            for cz in (.842, .806, .770): d += .0135 * bump(ax, zc, .052, cz, .042, .0135)      # rows of the belly
            d += .0085 * bump(ax, zc, .112, .820, .026, .050) - .0040 * bump(ax, zc, .084, .800, .008, .050)      # flank, and the line beside the belly
        else:
            d = .017 * bump(ax, zc, .083, .925, .046, .046) - .0110 * np.exp(-(x / .014) ** 2) * ss(.75, .80, zc) + .0085 * bump(ax, zc, .042, .815, .024, .065) + .0060 * bump(ax, zc, .118, .850, .030, .055)
            d -= .0060 * np.exp(-((zc - .872) / .010) ** 2) * ss(.030, .055, ax) * ss(.135, .105, ax)      # below the shoulder blades
        n = p - [0, YC, 0]; n[:, 2] = 0; n /= np.linalg.norm(n, axis=1)[:, None]; rows.append((p, n, d))
    P0 = np.array([r[0] for r in rows]); N0 = np.array([r[1] for r in rows]); D = np.array([r[2] for r in rows])
    # distance to the border in metres: the rolled rim and the step behind it
    du = np.linalg.norm(np.diff(P0, axis=1), axis=2); cu = np.c_[np.zeros(V_), np.cumsum(du, 1)]; e = np.minimum(cu, cu[:, -1:] - cu); e = np.minimum(e, (vz * (Z1 - Z0))[:, None]); e = np.minimum(e, 9 if False else ((1 - vz) * (Z1 - Z0) + .02)[:, None])
    rim = .0052 * np.exp(-((e - .0055) / .0048) ** 2) - .0014 * np.exp(-((e - .0150) / .0030) ** 2); P1 = P0 + N0 * (D * ss(.006, .030, e) + rim)[..., None]
    # border turned in towards the mail
    top = [P1]; edge = P1.copy(); g = np.zeros((V_ + 2, U + 2, 3)); g[1:-1, 1:-1] = P1; inn = P1 - N0 * .017
    g[0, 1:-1] = inn[0]; g[-1, 1:-1] = inn[-1]; g[1:-1, 0] = inn[:, 0]; g[1:-1, -1] = inn[:, -1]; g[0, 0], g[0, -1], g[-1, 0], g[-1, -1] = inn[0, 0], inn[0, -1], inn[-1, 0], inn[-1, -1]
    v, f = grid(g, close_u=False); o = fix(obj(name, v, f, 'steel'))
    riv = []                                              # rivets along the rim
    for side in (0, -1):
        for v in np.linspace(.08, .56, 6): i = int(v * (V_ - 1)); k = np.argmin(np.abs(e[i, : U // 2] - .0235)) if side == 0 else U // 2 + np.argmin(np.abs(e[i, U // 2:] - .0235)); riv.append(dome('r', P1[i, k], N0[i, k], .0056, 'steel'))
    for t in np.linspace(.12, .88, 9): k = int(t * (U - 1)); i = np.argmin(np.abs(e[: V_ // 2, k] - .0235)); riv.append(dome('r', P1[i, k], N0[i, k], .0056, 'steel'))
    join(name + '_rivets', riv); return o
plate('Plate_front', False); plate('Plate_back', True)
for s, k in (('.L', 1), ('.R', -1)):                      # two straps close the plates at each side, over the mail
    for j_, z in enumerate((.772, .822)):
        ph = np.radians(np.linspace(-30, 30, 30)); c = trunk(z, .0085, ph) * [k, 1, 1]; c2 = trunk(z, .0125, ph) * [k, 1, 1]; w = .012; rows = np.array([[a - (0, 0, w), b - (0, 0, w * .8), b + (0, 0, w * .8), a + (0, 0, w)] for a, b in zip(c, c2)]); v, f = grid(rows, close_u=False); fix(obj(f'Strap{j_}{s}', v, f, 'belt'))

# ---------------------------------------------------------------- shoulder plates: one dome with one strong rolled rim, rivets; the mail sleeve shows below it
def pauldron(s, k):
    C, ax = PC, PAX; ex = np.cross((0, 1, 0), ax); ey = np.array([0, 1., 0]); A = 96; T = 84; az = np.linspace(0, 2 * math.pi, A, endpoint=False)
    def shell(name, t0, t1, R, off, rimw, lift=0):
        rows, nn, ee = [], [], []
        far = np.interp(np.cos(az), [-1, -.3, .3, 1], [.86, .98, 1.0, 1.0] if t0 < 5 else [.80, .97, 1.0, 1.0])                    # the inner side (towards the neck) is shorter
        for t in np.linspace(t0, t1, T):
            th = np.radians(t) * far; d = np.outer(np.sin(th) * np.cos(az), ex) + np.outer(np.sin(th) * np.sin(az), ey) + np.cos(th)[:, None] * ax; rr = PR + off - (.020 * np.clip(-np.cos(az), 0, 1)[:, None] ** 1 if t0 > 5 else 0); p = C + d * rr; n = d / rr; n /= np.linalg.norm(n, axis=1)[:, None]; rows.append(p); nn.append(n); ee.append(np.radians(t1 - t) * far * .115)
        P0, N0, e = np.array(rows), np.array(nn), np.array(ee); d = .0072 * np.exp(-((e - .0065) / .0068) ** 2) - .0016 * np.exp(-((e - .0195) / .0035) ** 2)
        if lift: d += .010 * ss(np.radians(40), 0, np.radians(np.linspace(t0, t1, T)))[:, None] * 0
        P1 = P0 + N0 * d[..., None]; g = np.concatenate([P1, (P1[-1] - N0[-1] * .010)[None], (P1[-8] - N0[-8] * .016)[None]] + ([(C + (P1[-8] - C) * .5)[None]] if t0 < 5 else []));      # a lining closes the plate from below
        g = g * [k, 1, 1]; v, f = grid(g, cap0=t0 < 5); o = fix(obj(name + s, v, f, 'steel')); return P1 * [k, 1, 1], N0 * [k, 1, 1], e
    P1, N0, e = shell('Pauldron', 1.5, 84, .1, 0, .01); r = []
    for a in np.arange(-150, 181, 30): j = int(round((a % 360) / 360 * A)) % A; i = np.argmin(np.abs(e[:, j] - .027)); r.append(dome('r', P1[i, j], N0[i, j], .0068, 'steel'))
    join('Pauldron_rivets' + s, r)
for s, k in (('.L', 1), ('.R', -1)): pauldron(s, k)

# ---------------------------------------------------------------- belt with a big brass buckle
S = 160; u = np.linspace(0, 2 * math.pi, S, endpoint=False); WZ = .712; rows = []
for dz, off in [(-.024, .004), (-.0262, .012), (-.0225, .0150), (-.018, .0142), (.018, .0142), (.0225, .0150), (.0262, .012), (.024, .004)]:
    rows.append(trunk(WZ + dz * 0, off, u) + np.c_[0 * u, 0 * u, dz - .006 * np.maximum(0, -np.sin(u)) ** 2])
v, f = grid(np.array(rows)); fix(obj('Belt', v, f, 'belt'))
def at(a, z, off): p = trunk(z, off, np.radians([a - .5, a, a + .5])); t = p[2] - p[0]; t /= np.linalg.norm(t); return p[1], np.cross(t, (0, 0, 1.)), t
p0, n0, tx = at(-90, WZ, .0175); p0 = p0 - [0, 0, .006]; hw, hh, c_ = .037, .036, .007
lp = [(-hw + c_, -hh), (hw - c_, -hh), (hw, -hh + c_), (hw, hh - c_), (hw - c_, hh), (-hw + c_, hh), (-hw, hh - c_), (-hw, -hh + c_)]; tube('Buckle', [p0 + tx * a + np.array([0, 0, b]) for a, b in lp], .0066, 'gold', up=n0, S=12, closed=True, sq=.85); tube('Buckle_pin', [p0 - tx * hw * 1.04 + n0 * .004, p0 - tx * .012 + n0 * .0075, p0 + tx * hw * .9 + n0 * .006], .0042, 'gold', up=n0, S=10)
p1, n1, t1 = at(-68, WZ, .0175); tube('Belt_loop', [p1 + (0, 0, z - .006) + n1 * d for z, d in [(-.030, -.004), (-.029, .0025), (.029, .0025), (.030, -.004)]], .0055, 'belt', up=t1, S=10, sq=.5)

# ---------------------------------------------------------------- mail skirt and the torn cloth under it (same angles, so they can share bones)
sk_a = lambda z: np.interp(z, [.41, .52, .60, .69, .72], [.262, .232, .206, .176, .166]); sk_f = lambda z: np.interp(z, [.41, .52, .60, .69, .72], [.232, .212, .194, .170, .160]); sk_b = lambda z: np.interp(z, [.41, .52, .60, .69, .72], [.205, .186, .168, .146, .136])
def ring(z, off, phi):
    a, d = sk_a(z) + off, np.where(np.sin(phi) < 0, sk_f(z), sk_b(z)) + off; c, s = np.cos(phi), np.sin(phi); n = 2.25; r = (np.abs(c / a) ** n + np.abs(s / d) ** n) ** (-1 / n); return np.c_[c * r, YC + s * r, np.broadcast_to(z, c.shape)]
wave = lambda ph: .55 * np.sin(8 * ph + .6) + .35 * np.sin(5 * ph + 2.1) + .25 * np.sin(13 * ph + 1)
M = 180; ph = np.linspace(0, 2 * math.pi, M, endpoint=False); hem = .545 - .022 * np.maximum(0, -np.sin(ph)) ** 3 + .006 * np.sin(4 * ph + 1) + .0042 * np.sin(30 * ph); rows = []
for t in np.linspace(0, 1, 40): z = .716 + (hem - .716) * t; rows.append(ring(z, .0055 + .0070 * wave(ph) * t ** 1.3 + .003 * ss(.93, 1, t), ph))
for t, o_ in ((1.0, -.006), (.965, -.0068), (.86, -.0150)): z = .716 + (hem - .716) * t; rows.append(ring(z, .0055 + .0070 * wave(ph) * t ** 1.3 + o_, ph))
v, f = grid(np.array(rows)); fix(obj('Mailskirt', v, f, 'mail'))
rng = np.random.default_rng(5); NT = 24; st = np.cumsum(rng.uniform(.55, 1.45, NT)); st = st / st[-1] * 2 * math.pi; tipz = .428 + rng.uniform(-.028, .030, NT); tipz -= .020 * np.exp(-((np.degrees(st) - 272) / 14) ** 2); nz = tipz + rng.uniform(.022, .064, NT); wd = np.diff(np.r_[st, st[0] + 2 * math.pi]); nt = st + wd * rng.uniform(.30, .70, NT); ctl = np.empty(2 * NT); cz = np.empty(2 * NT); ctl[::2], ctl[1::2], cz[::2], cz[1::2] = st, nt, tipz, (nz + np.roll(nz, -1)) / 2
SUB = 4; pc = np.r_[ctl, ctl[0] + 2 * math.pi]; zc = np.r_[cz, cz[0]]; x = np.arange(2 * NT * SUB) / SUB; ph2 = np.interp(x, np.arange(2 * NT + 1), pc); hz = np.interp(x, np.arange(2 * NT + 1), zc)
def rag(off): return [ring(.585 + (hz - .585) * t, off + (-.0065 if off > -.004 else -.0065) + .0165 * wave(ph2) * t ** 1.2 + .0065 * ss(.25, .6, t), ph2) for t in ([*np.linspace(0, 1, 26)] if off > -.004 else [1.0, .80, .45, .10])]
R_ = np.array(rag(0) + rag(-.0045) + [ring(.640, -.105, ph2)]); v, f = grid(R_); o = fix(obj('Rags', v, f, 'cloth'))
q_ = o.data.polygons[3 * len(ph2)]; c_ = q_.center
if q_.normal.x * c_.x + q_.normal.y * (c_.y - YC) < 0: o.data.flip_normals()      # the deep closing ring fools the automatic orientation
o['ctl'] = SUB; o['rows_out'] = 26

# ---------------------------------------------------------------- bracers: leather between two brass rims, studs
def fr(s): e, w = J['lowerarm01' + s][0], J['wrist' + s][0]; d = (w - e) / np.linalg.norm(w - e); x = np.cross(d, (0, -1, 0)); x /= np.linalg.norm(x); return e, w, d, x, np.cross(d, x)
def armr(s, t):                                           # how thick the arm is there, by angle
    e, w, d, x, y = fr(s); c = e + (w - e) * t; a = np.linspace(0, 2 * math.pi, 72, endpoint=False); r = []
    for q in a: h = BV.ray_cast(Vector(c), Vector(np.cos(q) * x + np.sin(q) * y)); r.append(h[3] if h[0] else .05)
    return a, np.array(r)
for s, k in (('.L', 1), ('.R', -1)):
    e, w, d, x, y = fr(s); L = np.linalg.norm(w - e); a = np.linspace(0, 2 * math.pi, 72, endpoint=False); B0, B1 = .13, 1.02; rr = np.array([armr(s, t)[1] for t in np.linspace(.12, .98, 12)]); cr = np.linspace(.12, .98, 12); print('arm radius', s, rr.mean(1).round(3), 'max', rr.max(1).round(3))
    base = lambda t: np.maximum(np.interp(t, [B0, .5, B1], [.0655, .0580, .0455]), np.array([np.interp(t, cr, rr[:, i]) for i in range(72)]).max() * 0 + np.interp(t, cr, rr.max(1)) + .003); cen = lambda t: e + d * t * L
    P_ = lambda t, off: cen(t) + np.outer(np.cos(a) * (base(t) + off), x) + np.outer(np.sin(a) * (base(t) + off), y)
    rows = [P_(t, .0010 * noise(a * 3, np.full(72, t * 20), 3, 5, 1, 3)[:, None][:, 0] if False else 0.0) for t in np.linspace(B0 + .05, B1 - .05, 30)]
    shut = lambda t, q: cen(t) + np.outer(np.cos(a), x) * q[:, None] + np.outer(np.sin(a), y) * q[:, None]; arm_ = lambda t: np.maximum(.012, np.array([np.interp(t, cr, rr[:, i]) for i in range(72)]) - .007)      # leather that closes the gap to the arm
    rows = [shut(B0 + .10, arm_(B0 + .10)), P_(B0 + .02, -.004)] + rows + [P_(B1 - .015, -.004), shut(B1 - .06, arm_(B1 - .06))]; v, f = grid(np.array(rows)); fix(obj('Bracer' + s, v, f, 'leather'))
    for nm, t0, sg in (('Bracer_top', B0, 1), ('Bracer_low', B1, -1)):
        pr = [(.062, -.004), (.060, .0055), (.052, .0088), (.030, .0098), (.010, .0092), (0, .0060), (-.002, .0010), (.004, -.0035), (.030, -.0050)]; pr = spline([(q, o_, 0) for q, o_ in pr], 30); v, f = grid(np.array([P_(t0 + sg * q, o_) for q, o_, _ in pr])); fix(obj(nm + s, v, f, 'gold'))
    r = []
    for j_, t in enumerate((.36, .76)):
        for q in np.radians(np.arange(0, 360, 60) + 30 * j_): i = int(round(q / (2 * math.pi) * 72)) % 72; r.append(dome('r', P_(t, .0002)[i], np.cos(a[i]) * x + np.sin(a[i]) * y, .0098, 'gold', .75))
    join('Bracer_rivets' + s, r)

# ---------------------------------------------------------------- steel boots
def boot(s, k):
    """Greave narrow at the ankle with a shin ridge and a flared lower edge arched over the instep; a foot of three lames and a toe cap; one sole with a clear edge."""
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; name = 'Boot' + s; S = 72; u = np.linspace(0, 2 * math.pi, S, endpoint=False); yaw = k * rad(16); fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.]); TOP = .352; c0 = np.array([an[0], an[1], 0])
    def cen(z): t = (kn[2] - z) / (kn[2] - an[2]); c = kn + (an - kn) * t; return np.array([c[0], c[1] + .012 * math.sin(math.pi * min(1, max(0, t))), z])
    front = np.angle(np.exp(1j * (u - math.pi / 2))); low = .080 + .066 * np.exp(-(front / .70) ** 4); rows = []      # lower edge: up over the instep, down at the sides and the heel
    def greave(t, off=0.0):
        z = TOP + (low - TOP) * t; w = np.interp(z, [.07, .095, .125, .160, .195, .245, .30, .35], [.0750, .0705, .0600, .0520, .0555, .0690, .0810, .0870]); dp = w * np.interp(z, [.08, .12, .15, .2, .36], [1.18, 1.30, 1.26, 1.12, 1.02])
        ridge = .0085 * np.exp(-np.abs(front) / .30) * ss(.345, .30, z) * ss(.012, .045, z - low); e = (z - low); rim = .0042 * np.exp(-((e - .006) / .0055) ** 2) - .0012 * np.exp(-((e - .017) / .003) ** 2)
        seam = -.0024 * np.exp(-((np.abs(np.abs(np.angle(np.exp(1j * (u + math.pi / 2)))) - .95) * w) / .0030) ** 2) * ss(.02, .04, e) * ss(.335, .325, z); o_ = ridge + rim + seam + off
        c = np.array([cen(q) for q in z]); return c + np.outer(np.cos(u), sd) * (w + o_)[:, None] + np.outer(np.sin(u), fw) * (dp + o_)[:, None]
    rows = [greave(t) for t in np.r_[np.linspace(0, .88, 50), np.linspace(.885, 1, 22)]] + [greave(1.0, -.006), greave(.955, -.025)]      # the last row closes the gap to the foot
    v, f = grid(np.array(rows)); shaft = fix(obj(name, v, f, 'boot'))
    LEN, heel = .205, -.088; EDG = (.545, .655, .765); q_ = np.unique(np.r_[np.linspace(0, 1, 80), [e - .0015 for e in EDG], [e + .0045 for e in EDG]]); secs = []; a = np.linspace(0, 2 * math.pi, 56, endpoint=False); ca, sa = np.cos(a), np.sin(a)
    for q in q_:                                           # the lames' edges lie on rows of the grid, bowed back at the sides
        y = heel + (LEN - heel) * (q - .055 * np.abs(ca) ** 2 * ss(.30, .46, q) * ss(1.0, .84, q)); hw = np.interp(q, [0, .02, .08, .22, .42, .60, .76, .88, .96, 1], [.022, .040, .052, .050, .052, .073, .080, .070, .048, .014]); top = np.interp(q, [0, .03, .10, .25, .40, .52, .66, .80, .90, .97, 1], [.05, .078, .100, .146, .158, .138, .111, .094, .079, .056, .038]); bot = .016
        lam = sum(.0062 * ss(e - .100, e - .010, q) * (q < e) for e in EDG) - .0012 * sum(np.exp(-((q - e + .022) / .006) ** 2) for e in EDG)
        px = np.sign(ca) * np.abs(ca) ** .74 * (hw + lam); h = (top - bot) / 2; pz = bot + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .90) * (h + lam); secs.append(c0 + np.outer(px - k * .010 * math.sin(math.pi * q), sd) + np.outer(y, fw) + np.outer(pz, (0, 0, 1)))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_foot', v, f, 'boot')); foot['edges'] = [int(np.argmin(np.abs(q_ - e + .0015))) for e in EDG]
    qs = np.linspace(0, 1, 48); wd = np.interp(qs, [0, .02, .08, .22, .42, .60, .76, .88, .96, 1], [.025, .043, .057, .060, .063, .080, .086, .076, .053, .018]); cx = -k * .010 * np.sin(math.pi * qs); yy = heel - .008 + (LEN - heel + .017) * qs
    lp = np.array([np.array([c0 + (w_ * g + c_) * sd + y_ * fw for w_, c_, y_ in list(zip(wd, cx, yy))[::g]]) for g in (1, -1)]).reshape(-1, 3); m = lp.mean(0); ring_ = lambda f_, z: np.c_[(m + (lp - m) * f_)[:, :2], np.full(len(lp), z)]
    v, f = grid(np.array([ring_(.975, 0), ring_(.995, .0025), ring_(1, .006), ring_(1, .0185), ring_(.985, .0215), ring_(.76, .0225)]), cap0=True); fix(obj(name + '_sole', v, f, 'boot'))
    pr = spline([(-.050, -.012, 0), (-.0495, .0075, 0), (-.040, .0120, 0), (-.020, .0150, 0), (-.002, .0150, 0), (.006, .0090, 0), (.006, .0010, 0), (.0, -.0050, 0), (-.02, -.0068, 0), (-.045, -.0075, 0)], 40); w = .0870; c = cen(TOP)      # brass rim, turned over the edge
    v, f = grid(np.array([c + np.outer(np.cos(u) * (w + o_), sd) + np.outer(np.sin(u) * (w + o_) * 1.0, fw) + np.outer(q * .8 + .008 * np.sin(u), (0, 0, 1)) for q, o_, _ in pr] + [c + (0, 0, -.026) + np.outer(np.cos(u) * .034, sd) + np.outer(np.sin(u) * .034, fw)])); fix(obj(name + '_rim', v, f, 'gold')); r = []
    for z, w_ in ((.290, .0765), (.135, .062), (.100, .068)):
        for a0 in (-.38, math.pi + .38): n = np.cos(a0) * sd + np.sin(a0) * fw; h = shaft.closest_point_on_mesh(cen(z) + n * w_)[1]; r.append(dome('r', np.array(h), n, .0088, 'gold', .75))
    join(name + '_rivets', r)                              # rivets only in the bake
for s, k in (('.L', 1), ('.R', -1)): boot(s, k)
print('PARTS', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/parts.blend'))
