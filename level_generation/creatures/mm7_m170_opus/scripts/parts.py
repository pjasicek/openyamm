"""Step 1c: what is stiff: engraved crescent, back plate, rods with hooks, tassels, shoes, nails. High detail. Writes work/parts.blend."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read())
LY = json.loads((P / 'work/rods.json').read_text())
def slab(name, F, N, th, m, gridded=True):
    """Closed plate from a relief front F (R,S,3) with normals N towards the viewer and thickness th."""
    B = F.copy(); B[1:-1, 1:-1] = F[1:-1, 1:-1]; back = F - N * th; R, S = F.shape[:2]; rows = np.concatenate([F, back[:, ::-1]], 1); v, f = grid(rows, cap0=True, cap1=True); return fix(obj(name, v, f, m))
# ---- crescent: a lune, bowed forwards at the horns, with a rolled rim and engraved scrolls (relief on both faces)
R1, c1 = .388, np.array([0, 1.803]); a1 = math.radians(28); tip = c1 + R1 * np.array([math.cos(a1), math.sin(a1)]); U, W = 560, 64; t = np.linspace(-1, 1, U); q = np.linspace(0, 1, W); th1 = -math.pi / 2 + t * (a1 + math.pi / 2); O1 = c1 + R1 * np.c_[np.cos(th1), np.sin(th1)]
half = spline([(0, 1.588, 0), (.055, 1.598, 0), (.125, 1.640, 0), (.195, 1.708, 0), (.250, 1.785, 0), (.296, 1.872, 0), (*tip, 0)], 400)[:, :2]; hs = np.r_[0, np.cumsum(np.linalg.norm(np.diff(half, axis=0), axis=1))]; I2 = np.stack([np.sign(t) * np.interp(abs(t) * hs[-1], hs, half[:, 0]), np.interp(abs(t) * hs[-1], hs, half[:, 1])], 1)
XZ = O1[:, None] * (1 - q)[None, :, None] + I2[:, None] * q[None, :, None]; mid = (O1 + I2) / 2; width = np.linalg.norm(O1 - I2, axis=1)
# scrollwork: spirals of every size packed into the plate, each with a leaf that runs into its neighbour
fld = XZ[:, 5:-5].reshape(-1, 2); de = (np.minimum(q[None], 1 - q[None]) * width[:, None])[:, 5:-5].ravel() - .016; hs_ = fld[:, 0] > .004; fld, de = fld[hs_], np.minimum(de[hs_], fld[hs_][:, 0] - .004); lines = []; circ = []; rad = de.copy()
for it in range(46):
    i = int(np.argmax(np.minimum(rad, .036) - .002 * np.abs(np.sin(fld[:, 0] * 90)))); r = min(rad[i], .036)
    if r < .0085: break
    c = fld[i]; circ.append((c, r)); rad = np.minimum(rad, np.linalg.norm(fld - c, axis=1) - r - .0022)
for i, (c, r) in enumerate(circ):
    hand_ = 1 if i % 2 else -1; o_ = [k for k in range(len(circ)) if k != i]; nb_ = min(o_, key=lambda k: np.linalg.norm(circ[k][0] - c) - circ[k][1]); d_ = circ[nb_][0] - c; a0 = math.atan2(d_[1], d_[0]); k = np.linspace(0, 1, 90); an = a0 + hand_ * k * 2 * math.pi * (1.65 if r > .016 else 1.1); rr = r * .97 * (1 - .88 * k ** .8); sp = c + np.c_[np.cos(an) * rr, np.sin(an) * rr]; lines.append(sp)
    if r > .013: k = np.linspace(.12, .62, 40); an = a0 + hand_ * k * 2 * math.pi + math.pi * .15; lines.append(c + np.c_[np.cos(an), np.sin(an)] * (r * (.97 - .55 * k))[:, None])
lines = [np.concatenate([l * m for l in lines]) for m in ([1, 1], [-1, 1])]; print('scrolls', len(circ))
D = cKDTree(np.concatenate(lines)).query(XZ.reshape(-1, 2))[0].reshape(U, W); edge = np.minimum(q[None] * width[:, None], (1 - q)[None] * width[:, None]); rim = np.exp(-((edge - .006) / .0042) ** 4); inner = ss(.012, .017, edge); rel = .0055 * rim + inner * .0046 * np.exp(-(D / .0031) ** 2) - .0016 * inner * (1 - np.exp(-(D / .0040) ** 2))
yb = lambda x: .156 - .034 * (x / .36) ** 2; thick = .0075 * np.clip(width / .06, .35, 1)[:, None]; Y = yb(XZ[..., 0]); F = np.stack([XZ[..., 0], Y - thick - rel, XZ[..., 1]], -1); Bk = np.stack([XZ[..., 0], Y + thick + rel, XZ[..., 1]], -1)
v, f = grid(np.concatenate([F, Bk[:, ::-1]], 1), cap0=True, cap1=True); fix(obj('Crescent', v, f, 'gold'))
# ---- back plate: frame and palmette
H, S = 150, 150; x = np.linspace(-1, 1, S); z = np.linspace(0, 1, H); PX, PZ = .092, .165; z0 = 1.400; X, Z = np.meshgrid(x * PX, z * PZ); lines = []
for a in np.radians([-78, -52, -26, 0, 26, 52, 78]):
    L = .092 if abs(a) < 1 else .070; k = np.linspace(0, 1, 60); w = .0125 * np.sin(np.pi * k ** .8) ** .8; d = np.array([math.sin(a), math.cos(a)]); n = np.array([d[1], -d[0]]); p0 = np.array([0, .028]); bow = n * math.copysign(.012, a) * (abs(a) > .01); c = p0 + np.outer(.012 + k * L, d) + np.outer(np.sin(np.pi * k), bow * .6); lines += [c + np.outer(w, n), c - np.outer(w, n)]
for k_ in (1, -1):
    k = np.linspace(0, 1, 90); an = k_ * (k * 2 * math.pi * 1.6) - math.pi / 2; rr = .022 * (1 - .85 * k); lines.append(np.array([k_ * .046, .030]) + np.c_[np.cos(an) * rr, np.sin(an) * rr])
    lines.append(np.array([k_ * .062, .125]) + np.c_[np.cos(an) * rr * .7, np.sin(an) * rr * .7])
D = cKDTree(np.concatenate(lines)).query(np.c_[X.ravel(), Z.ravel()])[0].reshape(H, S); edge = np.minimum(PX - abs(X), np.minimum(Z, PZ - Z)); rel = .006 * np.exp(-((edge - .006) / .0045) ** 4) + ss(.012, .016, edge) * (.0042 * np.exp(-(D / .0030) ** 2)); y0 = .186
F = np.stack([X, y0 + rel, Z + z0], -1); Bk = np.stack([X, np.full_like(X, y0 - .024), Z + z0], -1); v, f = grid(np.concatenate([F, Bk[:, ::-1]], 1), cap0=True, cap1=True); fix(obj('Plate', v, f, 'gold'))
# ---- rods, tassels
for s, k in (('L', 1), ('R', -1)):
    c = np.array(LY['rod' + s]); n = len(c); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; c = np.array([[np.interp(a, arc, c[:, i]) for i in range(3)] for a in np.linspace(0, arc[-1], 420)]); a = np.linspace(0, arc[-1], 420); rad = np.interp(a, [0, arc[-1] * .8, arc[-1]], [.0098, .0088, .0070])
    for r0 in np.linspace(.17, arc[-1] - .16, 5): rad += .0035 * np.exp(-((a - r0) / .0048) ** 4)
    rad += .0040 * np.exp(-((a - arc[-1]) / .008) ** 2); tube('Rod.' + s, c, rad, 'gold', up=(0, 1, 0), S=20)
    for i, p in enumerate(LY['tie' + s]):
        p = np.array(p); prof = [(0, .0025), (-.010, .0025), (-.0115, .0062), (-.0155, .0078), (-.0195, .0062), (-.021, .0070)]; an = np.linspace(0, 2 * math.pi, 24, endpoint=False)
        rows = np.array([p + np.c_[np.cos(an) * r, np.sin(an) * r, np.full(24, z_ - .006)] for z_, r in spline([(a_, b_, 0) for a_, b_ in prof], 26)[:, :2]]); v, f = grid(rows, cap0=True, cap1=True); fix(obj(f'TasselCap.{s}{i}', v, f, 'gold'))
        rows = []
        for q_ in np.linspace(0, 1, 26): rows.append(p + np.c_[np.cos(an), np.sin(an), 0 * an] * (np.interp(q_, [0, .1, .5, .9, 1], [.0060, .0078, .0112, .0135, .0118]) * (1 + .10 * np.sin(8 * an + i) * min(1, q_ * 3)))[:, None] + [0, 0, -.026 - .056 * q_])
        v, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj(f'Tassel.{s}{i}', v, f, 'teal'))
# ---- shoes and the shins above them (seen when he falls)
for s, k in (('.L', 1), ('.R', -1)):
    an, kn = J['foot' + s][0], J['lowerleg01' + s][0]; yaw = k * .16; fw = np.array([math.sin(yaw), -math.cos(yaw), 0]); sd = np.array([math.cos(yaw), math.sin(yaw), 0]); rows = []
    for x in np.linspace(0, 1, 40):
        y = -.070 + .255 * x; hw = np.interp(x, [0, .04, .2, .5, .7, .85, .95, 1], [.016, .032, .040, .042, .046, .040, .024, .005]); top = np.interp(x, [0, .05, .25, .42, .6, .8, .95, 1], [.070, .100, .125, .098, .070, .056, .040, .022]); a = np.linspace(0, 2 * math.pi, 32, endpoint=False); h = (top - .002) / 2; rows.append(np.array([an[0], an[1], 0]) + np.outer(np.cos(a) * hw, sd) + np.outer(np.full(32, y), fw) + np.outer(.002 + h + np.sign(np.sin(a)) * np.abs(np.sin(a)) ** np.where(np.sin(a) < 0, .4, .95) * h, (0, 0, 1)))
    v, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Shoe' + s, v, f, 'shoe')); tube('Shin' + s, np.linspace(np.array([an[0], an[1], .075]), kn, 24), np.interp(np.linspace(0, 1, 24), [0, .25, .7, 1], [.040, .044, .058, .062]), 'shoe', up=(0, -1, 0), S=20)
# ---- nails: long, dark, curved to a point
for s in ('.L', '.R'):
    for fi in range(1, 6):
        a_, b_ = J[f'finger{fi}-3' + s]; d = b_ - a_; L = np.linalg.norm(d); d /= L; p2 = J[f'finger{fi}-2' + s][0]; pr = a_ - p2; pr /= np.linalg.norm(pr); cu = d - pr * (d @ pr); cu = cu / (np.linalg.norm(cu) + 1e-9); dors = -(cu - d * (cu @ d)); dors /= np.linalg.norm(dors); wd = np.cross(d, dors); h = BV.ray_cast(Vector(b_ - d * .010 + dors * .03), Vector(-dors)); base = np.array(h[0]) if h[0] else b_ - d * .010 + dors * .006
        N_ = 22; k = np.linspace(0, 1, N_); Ln = .030 if fi > 1 else .026; c = base - dors * .0016 + np.outer(-.004 + k * Ln, d) - np.outer(.0075 * k ** 2, dors); w = np.interp(k, [0, .2, .5, .85, 1], [.0046, .0052, .0044, .0020, .0004]) * (1 if fi != 5 else .85); a = np.linspace(0, 2 * math.pi, 16, endpoint=False); v, f = grid(np.array([c[i] + np.outer(np.cos(a) * w[i], wd) + np.outer(np.sin(a) * w[i] * np.where(np.sin(a) > 0, .50, .28), dors) for i in range(N_)]), cap0=True, cap1=True); fix(obj(f'Nail{fi}{s}', v, f, 'nail'))
bpy.data.objects.remove(body); print('PARTS', len(bpy.data.objects), sum(len(o.data.polygons) for o in bpy.data.objects)); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/parts.blend'))
