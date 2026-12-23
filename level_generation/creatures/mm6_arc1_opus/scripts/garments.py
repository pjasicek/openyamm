"""Step 1c: bodice, trousers, boots, sleeves, shoulder caps, strap, choker, bracer: detailed surfaces (high). Writes work/garments.blend."""
exec(open(__file__.replace('garments.py', 'helpers.py')).read())
V0, F0 = suit(1); N0 = normals(V0, F0); VT, FT = suit(1, 'suit_tight'); NT = normals(VT, FT); xp = lambda x, a, b: np.interp(x, a, b)
X, Y, Z = V0.T; AX = np.abs(X)
def trunk(v): return ss(-.03, .02, v[:, 1])                 # 0 front, 1 back
ZN = lambda v: xp(np.abs(v[:, 0]), [0, .012, .03, .055, .076, .087, .092], [1.268, 1.283, 1.312, 1.338, 1.362, 1.40, 1.52]) * (1 - trunk(v)) + xp(np.abs(v[:, 0]), [0, .05, .075, .087, .092], [1.352, 1.356, 1.366, 1.40, 1.52]) * trunk(v)
ZH = lambda v: xp(np.abs(v[:, 0]), [0, .02, .05, .09, .13, .18], [.885, .905, .938, .972, .992, 1.0]) * (1 - trunk(v)) + xp(np.abs(v[:, 0]), [0, .02, .05, .09, .13, .18], [.922, .934, .955, .978, .993, 1.0]) * trunk(v)
XA = lambda v: xp(v[:, 2], [1.0, 1.10, 1.235, 1.262, 1.30, 1.34, 1.38, 1.42], [.215, .200, .188, .170, .148, .138, .137, .138])
# ---------------------------------------------------------------- bodice
def arm_side(v): return np.abs(v[:, 0]) - XA(v)
V2, F2 = suit(2); N2 = normals(V2, F2); v, f, n = clip(V2, F2, XA(V2) - np.abs(V2[:, 0]), N2); v, f, n = clip(v, f, ZN(v) - v[:, 2], n); v, f, n = clip(v, f, v[:, 2] - ZH(v), n); v, f, n = biggest(v, f, n, seed=(0, -.1, 1.1)); n = smooth(n, f, 16); n /= np.linalg.norm(n, axis=1)[:, None]
d = edge_dist(v, f); x, y, z = v.T; ax = np.abs(x); bk = trunk(v)
off = .0065 + .004 * ss(1.02, .90, z) - .004 * np.exp(-((z - 1.105) / .045) ** 2)       # stiff leather: off the hips, drawn in at the waist
b = v.copy(); b = smooth(b, f, 24, fix_=None if False else np.nonzero(d < .004)[0]); v1 = b
trim = ss(.0125, .0105, d) * .0016 - .0014 * np.exp(-((d - .0125) / .0012) ** 2)
sf = xp(z, [.90, 1.0, 1.10, 1.20, 1.27, 1.33, 1.40], [.040, .060, .058, .072, .084, .098, .112]); sb = xp(z, [.90, 1.0, 1.10, 1.25, 1.40], [.040, .062, .058, .080, .108]); se = np.where(bk < .5, sf, sb)
seam = -.0018 * np.exp(-((ax - se) / .0018) ** 2) + .0008 * np.exp(-((np.abs(ax - se) - .0055) / .0018) ** 2)
side = -.0016 * np.exp(-((y - .012) / .0018) ** 2) * (ax > .09) * (z < 1.24)
wv = 1.045 - .055 * np.clip(1 - ax / .13, 0, 1) * (1 - bk) - .03 * np.clip(1 - ax / .13, 0, 1) * bk; waist = -.0017 * np.exp(-((z - wv) / .0020) ** 2) + .0010 * ss(wv + .001, wv - .003, z)      # the peplum is sewn on
mid = -.0022 * np.exp(-(x / .0016) ** 2) * (bk < .5) + .0012 * (np.exp(-((ax - .0095) / .0035) ** 2)) * (bk < .5)
puck = .0009 * noise(x * 60 + 3 * np.sin(z * 40), z * 60, 5, 6, .5, 1.6) * ss(0, .02, d)      # hide is never flat
v1 = v1 + n * (off + trim + seam + side + waist + mid + puck)[:, None]
VV, FF = hem(v1, f, n, off + .004, wide=.010); BOD = mesh('Bodice', VV, FF, 'leather'); BB = BVHTree.FromPolygons([tuple(q) for q in v1], [tuple(map(int, q)) for q in f])
BOD.data.materials.append(mat('trim')); dl = np.r_[d, np.zeros(len(VV) - len(v))]
for p in BOD.data.polygons: p.material_index = int(np.mean([dl[i] for i in p.vertices]) < .0112)
RIM = {}                                                    # the cut edge of both armholes: points, directions out over the edge, surface normals; gusset.py and low.py build the binding on it
for l in loops(f):
    p = v1[l]
    if abs(p[:, 0].mean()) > .1:
        t = np.roll(p, -2, 0) - np.roll(p, 2, 0); nn = smooth(n, f, 4)[l]; nn /= np.linalg.norm(nn, axis=1)[:, None]; o = np.cross(t, nn); RIM['LR'[int(p[:, 0].mean() < 0)]] = np.stack([p, o / np.linalg.norm(o, axis=1)[:, None], nn], 1)
print('RIM', {k: len(x) for k, x in RIM.items()}); np.savez(P / 'work/rims.npz', **RIM)
def on(x_, z_, off=0.0):
    h = BB.ray_cast(Vector((x_, -.6, z_)), Vector((0, 1, 0))); return np.array(h[0]) + np.array(h[1]) * off
def lace(name, pts, r, m='cord', S=6): tube(name, spline(pts, 10 * len(pts)), r, m, up=(0, -1, 0), S=S)
lz = np.linspace(1.245, .990, 12); HI = []
for i in range(11):
    a, c = lz[i], lz[i + 1]
    for k in (1, -1): lace(f'Lace_{i}{"LR"[k < 0]}', [on(k * .0125, a, -.0005), on(k * .0075, a * .75 + c * .25, .0022), on(0, (a + c) / 2, .0035 + .0012 * (k > 0)), on(-k * .0075, a * .25 + c * .75, .0022), on(-k * .0125, c, -.0005)], .0014)
for i, a in enumerate(lz):
    for k in (1, -1): q = on(k * .0125, a, .0006); e = np.linspace(0, 2 * math.pi, 12, endpoint=False); tube(f'Eye_{i}{"LR"[k < 0]}', q + np.c_[np.cos(e) * .0026, 0 * e, np.sin(e) * .0026], .0010, 'brass', up=(0, -1, 0), S=6, closed=True)
q = on(0, lz[0], .003)
for k in (1, -1): lace(f'Bow_{k}', [q, on(k * .012, lz[0] + .006, .007), on(k * .022, lz[0] - .002, .006), on(k * .014, lz[0] - .010, .006), q], .0013); lace(f'Bowend_{k}', [q, on(k * .008, lz[0] - .016, .005), on(k * .013, lz[0] - .040, .004)], .0013)
# ---------------------------------------------------------------- trousers
crot = J['upperleg01.L'][0][2] - .09
v, f, n = clip(VT, FT, 1.03 - VT[:, 2], NT); v, f, n = clip(v, f, np.where(np.abs(v[:, 0]) < .24, v[:, 2] - .70, -.02), n); v, f, n = biggest(v, f, n); n = smooth(n, f, 4); n /= np.linalg.norm(n, axis=1)[:, None]; x, y, z = v.T; ax = np.abs(x); sg = np.sign(x)
fan = np.zeros(len(v))
for k, zc, yc, sl, am in ((1, .86, -1, 1, 1), (2, .855, 1, 1, .9)):         # creases that run from the crotch up and out over the hip and down along the inner thigh
    r = np.hypot(ax - .0, (z - crot - .01)); th = np.arctan2(z - crot - .01, ax + 1e-6); w = ss(.02, .05, r) * ss(.17, .08, r) * (np.sign(y + .015) == yc); fan += am * w * .0019 * np.sin(9 * th + 1.6 * np.sin(18 * r) + k)
long_ = .0012 * noise(x * 40, z * 14, 7, 6, .5, 2)
seamo = -.0014 * np.exp(-((y - .010) / .0016) ** 2) * (ax > .11); v = v + n * (.0032 + fan + long_ + seamo)[:, None]; mesh('Trousers', v, f, 'trousers')
# ---------------------------------------------------------------- boots
SB = BVHTree.FromPolygons([tuple(q) for q in VT], [tuple(map(int, q)) for q in FT])
def boot(s, k):
    hp, kn, an = J['upperleg01' + s][0], J['lowerleg01' + s][0], J['foot' + s][0]; name = 'Boot' + s; S = 84; u = np.linspace(0, 2 * math.pi, S, endpoint=False); yaw = math.atan2(k * .16, 1.0)
    fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.]); cen = lambda z: (kn + (hp - kn) * ((z - kn[2]) / (hp[2] - kn[2]))) if z > kn[2] else (an + (kn - an) * ((z - an[2]) / (kn[2] - an[2])))
    R = 150; tt = np.linspace(0, 1, R); rows = []; ca, sa = np.cos(u), np.sin(u)
    for t in tt:                                            # sa=+1 front; the upper edge rises to a point in front and falls to the sides
        top = .756 + .060 * (np.arcsin(np.clip(sa, 0, 1)) * 2 / math.pi) ** 1.25 + .012 * np.clip(-sa, 0, 1) ** 2; zz = top + (.105 - top) * t; row = []
        for i in range(S):
            z = zz[i]; c = cen(z); c = np.array([c[0], c[1] + .012 * float(ss(.50, .36, z)), z]); d = sd * ca[i] + fw * sa[i]; h = SB.ray_cast(Vector(c + d * .13), Vector(-d)); r = .13 - h[3] if h[0] and h[3] < .125 else .05; row.append((c, d, r))
        rows.append(row)
    C = np.array([[q[0] for q in r] for r in rows]); D = np.array([[q[1] for q in r] for r in rows]); RR = np.array([[q[2] for q in r] for r in rows]); ZZ = C[..., 2]
    for _ in range(6): RR = (np.roll(RR, 1, 1) + 2 * RR + np.roll(RR, -1, 1)) / 4; RR[1:-1] = (RR[:-2] + 2 * RR[1:-1] + RR[2:]) / 4
    A = np.broadcast_to(u, RR.shape); front = np.sin(A); kz = kn[2]
    kneeb = np.exp(-((ZZ - kz + .01) / .050) ** 2); ank = ss(.27, .17, ZZ) * ss(.105, .125, ZZ)
    fold = kneeb * np.clip(-front, 0, 1) ** .7 * .0046 * np.sin((ZZ - kz) * 2 * math.pi / .034 + .9 * np.cos(A * 2 + k) + .5 * np.sin(3 * A)) + .6 * np.exp(-((ZZ - kz + .055) / .030) ** 2) * np.clip(front, 0, 1) * .0040 * np.sin((ZZ - kz) * 2 * math.pi / .028 + 1.2 * np.cos(A))
    fold += ank * (.0052 * np.sin((ZZ - .1) * 2 * math.pi / .041 + 1.0 * np.cos(A - .7 * k) + .5 * np.sin(2 * A + 1)) + .0024 * np.sin((ZZ - .1) * 2 * math.pi / .023 + 2 * np.cos(A) + k)) + ss(.10, .60, ZZ) * .0010 * noise(A * 1.0, ZZ * 40, 9 + k, 6, 1, 3)
    loose = .0085 + .004 * ss(.66, .76, ZZ) + .006 * np.exp(-((ZZ - .16) / .05) ** 2); T = tt[:, None]; edge = np.linalg.norm(np.diff(np.concatenate([C[:1], C]), axis=0), axis=2).cumsum(0); trim_ = .0018 * ss(.0140, .0115, edge) - .0014 * np.exp(-((edge - .0140) / .0014) ** 2)
    back = -.0016 * np.exp(-(((A - 1.5 * math.pi) * RR) / .0018) ** 2)                      # the seam up the back of the leg
    out = C + D * (RR + loose + fold + trim_ + back)[..., None]; v, f = grid(out[::-1], cap0=True, cap1=True); shaft = fix(obj(name + '_shaft', v, f, 'boot')); del shaft['grid']
    L = .168; heel = -.066; secs = []; XX = np.linspace(0, 1, 46)
    for q in XX:
        yy = heel + (L - heel + .02) * q; hw = xp(q, [0, .03, .12, .30, .50, .66, .80, .90, .97, 1], [.012, .026, .036, .038, .037, .0435, .043, .036, .021, .005]); top = xp(q, [0, .03, .10, .25, .40, .52, .66, .80, .92, .98, 1], [.075, .115, .150, .155, .122, .094, .072, .061, .050, .038, .026]); bot = .019 + .012 * ss(.50, .28, q)
        a = np.linspace(0, 2 * math.pi, 44, endpoint=False); c_, s_ = np.cos(a), np.sin(a); px = np.sign(c_) * np.abs(c_) ** .75 * hw; h = (top - bot) / 2; pz = bot + h + np.sign(s_) * np.abs(s_) ** np.where(s_ < 0, .45, 1.0) * h; cr = .0020 * np.exp(-((q - .62) / .07) ** 2) * np.sin((q - .5) * 170) * np.clip(s_, 0, 1); skew = -.008 * math.sin(math.pi * q) * k
        secs.append(np.array([an[0], an[1], 0]) + np.outer(px + skew, sd) + np.outer(np.full(44, yy), fw) + np.outer(pz + cr, (0, 0, 1)))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_foot', v, f, 'boot'))
    bpy.ops.object.select_all(action='DESELECT'); foot.select_set(True); shaft.select_set(True); bpy.context.view_layer.objects.active = shaft; bpy.ops.object.join(); o = shaft; o.name = name
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0032; bpy.ops.object.modifier_apply(modifier='r'); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 4; bpy.ops.object.modifier_apply(modifier='s')
    # open the top again and turn the edge in, down into the thigh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); v = np.array([q.co[:] for q in bm.verts]); f = np.array([[q.index for q in w.verts] for w in bm.faces]); bm.free(); c = np.array([cen(q) for q in v[:, 2]]); w = v - c; ang = (w @ fw) / np.maximum(np.linalg.norm(w[:, :2], axis=1), 1e-6)
    top = .756 + .060 * (np.arcsin(np.clip(ang, 0, 1)) * 2 / math.pi) ** 1.25 + .012 * np.clip(-ang, 0, 1) ** 2; v, f = clip(v, f, top - .004 - v[:, 2]); v, f = biggest(v, f); n = normals(v, f); v, f = hem(v, f, n, .0125, wide=.020); bpy.data.objects.remove(o); o = mesh(name, v, f, 'boot')
    out = []
    for q in np.linspace(0, 1, 48): yy = heel - .003 + (L - heel + .027) * q; hw = xp(q, [0, .02, .10, .30, .50, .66, .80, .90, .97, 1], [.013, .028, .0375, .0365, .0365, .0455, .0455, .0385, .025, .008]); out.append((yy, hw, -.008 * math.sin(math.pi * q) * k, q))
    def slab(nm, lo, hi, sel, ins=0.0):
        r = [q for q in out if sel(q[3])]; lp = [(q[1] - ins + q[2], q[0], q[3]) for q in r] + [(-q[1] + ins + q[2], q[0], q[3]) for q in r[::-1]]; base = np.array([np.array([an[0], an[1], 0]) + a * sd + b * fw for a, b, _ in lp]); qs = np.array([a[2] for a in lp]); lo_, hi_ = lo(qs), hi(qs); cc = base.mean(0); rows = []
        for g, ins_ in ((0, .985), (.18, 1), (.82, 1), (1, .985)): r_ = cc + (base - cc) * ins_; r_[:, 2] = lo_ + (hi_ - lo_) * g; rows.append(r_)
        n_ = len(base); v = np.array(rows).reshape(-1, 3); f = [(i * n_ + j, i * n_ + (j + 1) % n_, (i + 1) * n_ + (j + 1) % n_, (i + 1) * n_ + j) for i in range(3) for j in range(n_)] + [tuple(range(n_))[::-1], tuple(3 * n_ + j for j in range(n_))]; LAST.pop('g', None); return fix(obj(name + nm, v, f, 'sole'))
    slab('_sole', lambda q: .0075 * 0 + .001 + .020 * ss(.52, .28, q) + .004 * ss(.88, 1, q), lambda q: .0215 + .0125 * ss(.52, .28, q) + .006 * ss(.88, 1, q), lambda q: True); slab('_heel', lambda q: 0 * q, lambda q: .026 + 0 * q, lambda q: q < .29, .0015)
for s, k in (('.L', 1), ('.R', -1)): boot(s, k)
# ---------------------------------------------------------------- sleeves: puffed, gathered into a band above the elbow, with a frill
for s, k in (('.L', 1), ('.R', -1)):
    p0, p1 = J['upperarm01' + s][0], J['lowerarm01' + s][0]; ln = np.linalg.norm(p1 - p0); dr = (p1 - p0) / ln; ex = np.cross(dr, (0, -1, 0)); ex /= np.linalg.norm(ex); ey = np.cross(dr, ex)      # ex up/out or down, ey fore and aft
    S = 128; u = np.linspace(0, 2 * math.pi, S, endpoint=False); ca, sa = np.cos(u), np.sin(u); R = 74; rows = []; T0, T1 = -.10, .765
    up = np.sign(ex[2]) * ca                                    # +1 on the upper side
    armr = lambda t: xp(t, [-.12, .1, .5, .8, 1], [.050, .046, .040, .037, .036])
    for t in np.linspace(T0, T1, R):
        q = (t - T0) / (T1 - T0); r = xp(q, [0, .10, .25, .45, .62, .78, .90, .965, 1], [.047, .058, .067, .072, .0755, .0745, .064, .049, .0445]); puff = ss(0, .3, q) * ss(1, .7, q)
        g1 = np.exp(-(1 - q) / .16) * ss(1.0, .985, q) + .35 * (q > .985); g0 = np.exp(-q / .16)
        ph = 17 * u + 1.7 * np.sin(2 * u + k) + 1.1 * np.sin(3 * u + 2) + 2.2 * q * np.sin(u * 2 + 1.3 * k); gath = (.0034 * g1 + .0024 * g0) * np.sin(ph) + (.0022 * g1 + .0014 * g0) * np.sin(1.7 * ph + 1)
        big = puff * (.0042 * np.sin(5 * u + 5.5 * q + 1.1 * k + np.sin(2 * u)) + .0036 * np.sin(8 * u - 9 * q + 2 * np.sin(u + k)) + .0026 * np.sin(3 * u + 13 * q + k)); sag = -.0055 * up * puff
        rr = r + gath + big + sag; c = p0 + dr * ln * t + np.array([0, 0, -.004]) * puff; rows.append(c + np.outer(ca * rr, ex) + np.outer(sa * rr * 1.03, ey))
    v, f = grid(np.array(rows), cap0=False, cap1=False); fix(obj('Sleeve' + s, v, f, 'sleeve'))
    prof = [(-.012, .0425, 0), (-.012, .0475, 0), (-.008, .0490, 0), (.006, .0490, 0), (.010, .0475, 0), (.012, .0478, .1), (.018, .0520, .35), (.028, .0590, .65), (.040, .0665, .9), (.050, .0720, 1), (.0515, .0712, 1), (.0495, .0688, 1), (.038, .0606, .9), (.026, .0522, .65), (.016, .0462, .35), (.008, .0425, .05), (-.006, .0340, 0)]; rows = []
    for t, r, w in prof:
        ph = 11 * u + .9 * np.sin(2 * u + k) + .6 * np.sin(3 * u + 1); wv = w * (.0062 * np.sin(ph) + .0018 * np.sin(2 * ph + 1)); c = p0 + dr * (ln * T1 + t); rr = r + wv + (.0006 * np.sin(17 * u) if .012 > t > -.012 else 0); rows.append(c + np.outer(ca * rr, ex) + np.outer(sa * rr * 1.03, ey) + np.outer(w * .0035 * np.sin(ph + 1.4), dr))
    v, f = grid(np.array(rows)); fix(obj('Frill' + s, v, f, 'sleeve'))
# ---------------------------------------------------------------- shoulder caps: stiff leather, stand out over the sleeve
for s, k in (('.L', 1), ('.R', -1)):
    c0 = np.array([k * .128, -.012, 1.345]); A = 40; B = 22; top = []; phs = np.linspace(-1, 1, A)
    for ph in phs:                                          # from the front of the armhole over the shoulder to its back
        an = math.radians(74) * ph; col = []; ln = .098 * (1 - .52 * abs(ph) ** 2.6)
        for b in np.linspace(0, 1, B):
            x_ = k * (.112 + ln * b); r0 = .062 - .004 * b; drop = -.046 * b ** 1.7 * (ln / .098); yy = -.012 + math.sin(an) * (r0 + .012 * b); zz = 1.352 + math.cos(an) * (r0 + .010 * b) + drop * math.cos(an) * 1.0; col.append((x_ - k * .012 * abs(math.sin(an)) * b, yy, zz))
        top.append(col)
    top = np.array(top)
    for i in range(A):                                       # never inside the body or the sleeve head
        for j in range(B):
            p = Vector(top[i, j]); h = SB.find_nearest(p); dd = (p - h[0]).dot(h[1]); need = .012 + .010 * j / B
            if dd < need: top[i, j] += np.array(h[1]) * (need - dd)
    for _ in range(5): top[1:-1] = (top[:-2] + 2 * top[1:-1] + top[2:]) / 4; top[:, 1:-1] = (top[:, :-2] + 2 * top[:, 1:-1] + top[:, 2:]) / 4
    du, dv = np.gradient(top, axis=0), np.gradient(top, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2)[..., None]; n *= np.sign(n[A // 2, B // 2, 2]); e = np.minimum(np.minimum(np.arange(A)[:, None], np.arange(A)[::-1][:, None]) * .0055, np.minimum(np.arange(B) + 3, np.arange(B)[::-1])[None] * .0045); rise = .0018 * ss(.012, .008, e) - .0012 * np.exp(-((e - .0125) / .002) ** 2)
    top = top + n * rise[..., None]; full = np.concatenate([top, (top - n * .0042)[:, ::-1]], axis=1); v, f = grid(full, cap0=True, cap1=True); fix(obj('Cap' + s, v, f, 'leather'))
    for i, j in ((4, B - 5), (A - 5, B - 5), (A // 2, B - 4)):
        p = top[i, j]; nn = n[i, j]; t1 = np.cross(nn, (0, 1, 0)); t1 /= np.linalg.norm(t1); t2 = np.cross(nn, t1); a = np.linspace(0, 2 * math.pi, 12, endpoint=False); v, f = grid(np.array([p + nn * h_ + np.outer(np.cos(a) * r_, t1) + np.outer(np.sin(a) * r_, t2) for h_, r_ in ((-.001, .0048), (.0012, .0046), (.0026, .0030), (.0032, .0012))]), cap1=True); fix(obj(f'Stud{s}_{i}', v, f, 'brass'))
# ---------------------------------------------------------------- strap: a slanting plane through the trunk, over the right shoulder, round the left side
P0, P1 = np.array([-.108, -.005, 1.415]), np.array([.128, -.010, 1.065]); ab = P1 - P0; pn = np.cross(ab, (0, 1, 0)); pn /= np.linalg.norm(pn); e1 = ab / np.linalg.norm(ab); e2 = np.array([0, 1., 0]); mc = (P0 + P1) / 2 + np.array([0, .0, 0]); S = 150; a = np.linspace(0, 2 * math.pi, S, endpoint=False)
OB = BVHTree.FromPolygons([tuple(q) for q in V0 + N0 * .0125], [tuple(map(int, q)) for q in F0]); pts = []
for q in a:
    d = e1 * math.cos(q) + e2 * math.sin(q); h = OB.ray_cast(Vector(mc + d * .42), Vector(-d)); pts.append((.42 - h[3]) if h[0] else .1)
rr = np.array(pts); xy = np.c_[np.cos(a) * rr, np.sin(a) * rr]
def hull(xy):
    o = sorted(range(len(xy)), key=lambda i: (xy[i][0], xy[i][1])); H = []
    for seq in (o, o[::-1]):
        h = []
        for i in seq:
            while len(h) > 1 and np.cross(xy[h[-1]] - xy[h[-2]], xy[i] - xy[h[-2]]) <= 0: h.pop()
            h.append(i)
        H += h[:-1]
    return np.array(H)
H = hull(xy); hp = xy[H]; ha = np.arctan2(hp[:, 1], hp[:, 0]); r2 = np.empty(S)
for i, q in enumerate(a):                                    # a pulled strap spans the hollows
    d = np.array([math.cos(q), math.sin(q)]); best = 0
    for j in range(len(H)):
        p, w = hp[j], hp[(j + 1) % len(H)]; m_ = np.array([d, p - w]).T
        if abs(np.linalg.det(m_)) > 1e-9:
            t, g = np.linalg.solve(m_, p)
            if t > 0 and -1e-6 <= g <= 1 + 1e-6: best = max(best, t)
    r2[i] = best
r2 = np.minimum(r2, rr + .030) + .0015; c = mc + np.outer(np.cos(a) * r2, e1) + np.outer(np.sin(a) * r2, e2); t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; o_ = np.cross(t, pn); o_ *= np.sign((o_ * (c - mc)).sum(1))[:, None]; w = .0145
prof = [(-w, .000), (-w - .0004, .0022), (-w + .0025, .0036), (-w + .0040, .0030), (0, .0031), (w - .0040, .0030), (w - .0025, .0036), (w + .0004, .0022), (w, .000)]
v, f = grid(np.array([c + pn * x_ + o_ * y_ for x_, y_ in prof])); fix(obj('Strap', v, f, 'strap')); np.save(P / 'work/strap.npy', np.stack([c, o_], 1))
i = int(np.argmin(np.linalg.norm(c - np.array([-.078, -.12, 1.345]), axis=1))); bp, bo, bt = c[i] + o_[i] * .0050, o_[i], t[i]
tube('Buckle', [bp + pn * x_ + bt * y_ for x_, y_ in [(-.0185, -.0125), (.0185, -.0125), (.0205, -.0105), (.0205, .0105), (.0185, .0125), (-.0185, .0125), (-.0205, .0105), (-.0205, -.0105)]], .0021, 'brass', up=bo, S=8, closed=True); tube('Buckle_pin', [bp - bt * .012 + bo * .001, bp + bo * .002, bp + bt * .013 + bo * .001], .0014, 'brass', up=bo, S=6)
# ---------------------------------------------------------------- choker and bracer
nk, hd = J['neck01'][0], J['head'][0]; S = 72; a = np.linspace(0, 2 * math.pi, S, endpoint=False); cz = nk + (hd - nk) * .24; axn = (hd - nk) / np.linalg.norm(hd - nk) + np.array([0, .16, 0]); axn /= np.linalg.norm(axn); e1 = np.array([1., 0, 0]); e2 = np.cross(axn, e1); rows = []
for h_, o_ in ((-.0100, -.003), (-.0100, .0015), (-.0088, .0030), (0, .0028), (.0088, .0030), (.0100, .0015), (.0100, -.003)):
    r = []
    for q in a: d = e1 * math.cos(q) + e2 * math.sin(q); h = BV.ray_cast(Vector(cz + axn * h_ + d * .12), Vector(-d)); r.append(.12 - h[3])
    r = np.array(r); G = np.fft.rfft(r); G[9:] = 0; r = np.fft.irfft(G, S); rows.append(cz + axn * h_ + np.outer(np.cos(a) * (r + o_), e1) + np.outer(np.sin(a) * (r + o_), e2))
v, f = grid(np.array(rows)); fix(obj('Choker', v, f, 'choker'))
e, w = J['lowerarm01.L'][0], J['wrist.L'][0]; d = (w - e) / np.linalg.norm(w - e); L = np.linalg.norm(w - e); e1 = np.cross(d, (0, -1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); S = 72; a = np.linspace(0, 2 * math.pi, S, endpoint=False); rows = []
prof = [(.50, -.003), (.50, .0045), (.505, .0062), (.53, .0062), (.537, .0044), *[(q, .0046) for q in np.linspace(.56, .90, 18)], (.918, .0044), (.925, .0062), (.95, .0062), (.955, .0045), (.955, -.003)]
for q, o_ in prof:
    r = []
    for g in a: dd = e1 * math.cos(g) + e2 * math.sin(g); h = BV.ray_cast(Vector(e + d * L * q + dd * .09), Vector(-dd)); r.append(.09 - h[3])
    r = np.array(r); G = np.fft.rfft(r); G[7:] = 0; r = np.fft.irfft(G, S); lac = -.0016 * np.exp(-(((a - 1.5 * math.pi) * .03) / .0022) ** 2) if o_ > 0 else 0; rows.append(e + d * L * q + np.outer(np.cos(a) * (r + o_ + lac), e1) + np.outer(np.sin(a) * (r + o_ + lac), e2))
v, f = grid(np.array(rows)); fix(obj('Bracer', v, f, 'strap'))
print('GARMENTS', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(('Lace', 'Eye_'))}); bpy.data.objects.remove(body)
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/garments.blend'))
