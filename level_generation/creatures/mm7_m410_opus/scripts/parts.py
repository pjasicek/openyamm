"""Step 1d: everything he wears, detailed (high): vest with standing collar, piping and studs, puffed shoulder caps, tabs, trousers, thin belt, pouch, sack, sheath, bangles, ring,
cuff, boots, knitted cap and the cloth over nose and mouth. Heights are metres in the rest pose (measured on the native stand: 1 px of the lead's sheet = 1.64 mm).
Names that contain 'bake_' exist for the bake only. low() notes the rows and columns that the game mesh keeps. Writes work/parts.blend."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read())
pi = math.pi; KN = J['lowerleg01.L'][0][2]; EZ = J['eye.L'][0][2]; un = lambda v: np.asarray(v, float) / np.linalg.norm(v); UZ = np.array([0, 0, 1.])
with bpy.data.libraries.load(str(P / 'work/suit.blend')) as (a, b): b.objects = ['Suit', 'Legs']
SUIT, LEGS = b.objects
with bpy.data.libraries.load(str(P / 'work/skin.blend')) as (a, b): b.objects = ['Skin', 'Arm.L', 'Arm.R']
SKIN, ARM = b.objects[0], {'.L': b.objects[1], '.R': b.objects[2]}
def tree(o): return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
SK = tree(SKIN); AR = {s: tree(o) for s, o in ARM.items()}
def cut(o, name, planes, m, drop=None):
    """The part of the remeshed body in front of all planes (point, normal), with clean edges."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for p, n in planes: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(p), plane_no=Vector(n), clear_inner=True, dist=1e-5)
    if drop: bmesh.ops.delete(bm, geom=[f for f in bm.faces if drop(f.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); q = bpy.data.objects.new(name, me); sc.collection.objects.link(q); me.materials.append(mat(m))
    for p in me.polygons: p.use_smooth = True; p.material_index = 0
    return q
def dome(name, p, d, r, h, m, S=12):
    d = un(d); x = un(np.cross(d, UZ if abs(d[2]) < .9 else (0, 1, 0))); y = np.cross(d, x); a = np.linspace(0, 2 * pi, S, endpoint=False)
    v, f = grid(np.array([p + d * (h * math.sin(t) - (.001 if t == 0 else 0)) + np.outer(np.cos(a), x) * r * math.cos(t) + np.outer(np.sin(a), y) * r * math.cos(t) for t in (0, .35, .7, 1.05, 1.35)]), cap0=True, cap1=True); return fix(obj(name, v, f, m))
def pipe(name, c, r, m, up, cols=(0, 3, 6, 9), n=None, closed=False, S=12):
    """A cord; the game mesh keeps n of its points."""
    o = tube(name, c, r, m, up=up, S=S, closed=closed); k = len(c); return low(o, ev(k, n) if closed else np.linspace(0, k - 1, n), cols)
sup = lambda t, e: np.sign(t) * np.abs(t) ** e
# ---------------------------------------------------------------- vest
BZ = 1.072                                                 # the belt's middle
NF, NB = np.array([0, -.088, 1.452]), np.array([0, .066, 1.532]); nn_ = un(np.cross([1, 0, 0], NB - NF)); nn_ *= -np.sign(nn_[2])      # neck opening: front notch and nape
ARMP = {}
for s, k in (('.L', 1), ('.R', -1)): A_ = J['upperarm01' + s][0]; n = un([k * .99, 0, .04]); ARMP[s] = (A_ + n * -.008, n)
VEST = cut(SUIT, 'Vest', [((0, 0, BZ - .012), UZ), (ARMP['.L'][0], -ARMP['.L'][1]), (ARMP['.R'][0], -ARMP['.R'][1]), (NF, nn_)], 'vest', lambda c: abs(c.x) > .30); 
AP = J['upperarm01.L'][0][2] - .075; XF = max(v.co.x for v in VEST.data.vertices if abs(v.co.z - (AP - .075)) < .010)      # under the arm the vest lies on the ribs: no web that sticks out
for v in VEST.data.vertices:
    lim = XF + .013 + .15 * max(0, v.co.z - AP + .01)
    if AP - .075 < v.co.z and abs(v.co.x) > lim: v.co.x = math.copysign(lim + .12 * (abs(v.co.x) - lim), v.co.x)
VEST.data.update(); VT = tree(VEST); print('flank', round(XF, 3), 'armpit', round(AP, 3))
TROU = cut(LEGS, 'Trousers', [((0, 0, BZ + .004), -UZ), ((0, 0, .330), UZ)], 'green', lambda c: abs(c.x) > .32); TT = tree(TROU)
print('vest z', min(v.co.z for v in VEST.data.vertices), max(v.co.z for v in VEST.data.vertices), 'faces', len(VEST.data.polygons), len(TROU.data.polygons))
AX = np.array([0, -.030])
def rad(a, z, src=(VT, TT)):
    d = Vector((math.sin(a), -math.cos(a), 0)); c = Vector((*AX, float(z))); r = [.32 - h[3] for h in (b.ray_cast(c + d * .32, -d, .32) for b in src) if h[0] is not None]; return max(r) if r else np.nan
def on(a, z, off=0., src=(VT, TT)): r = rad(a, z, src); return np.array([AX[0] + math.sin(a) * (r + off), AX[1] - math.cos(a) * (r + off), z])      # a: 0 in front, + to his left
def ring_r(S, z, src, n=9):
    u = np.linspace(0, 2 * pi, S, endpoint=False); r = np.array([rad(a, z, src) for a in u]); m = np.isnan(r); r[m] = np.interp(u[m], u[~m], r[~m], period=2 * pi); F = np.fft.rfft(r); F[n:] = 0; q = np.fft.irfft(F, S); return u, q + np.clip((r - q).max(), 0, .004)
# belt: thin and dark
u, r = ring_r(96, BZ, (VT, TT)); r = np.max([r] + [ring_r(96, BZ + e, (VT, TT))[1] for e in (-.009, .009)], 0); prof = [(-.0092, -.001), (-.0092, .0030), (-.0070, .0046), (0, .0050), (.0070, .0046), (.0092, .0030), (.0092, -.001)]
v, f = grid(np.array([np.c_[AX[0] + np.sin(u) * (r + o_), AX[1] - np.cos(u) * (r + o_), np.full(96, BZ + z)] for z, o_ in prof])); low(fix(obj('Belt', v, f, 'belt')), [0, 1, 5, 6], ev(96, 20)); BR = lambda a, u=u, r=r: float(np.interp(a % (2 * pi), u, r, period=2 * pi)) + .0050
for o_ in (VEST, TROU):                                     # cloth under the belt lies clearly inside it
    for x in o_.data.vertices:
        w_ = float(ss(.030, .012, abs(x.co.z - BZ)))
        if w_: d = np.array([x.co.x - AX[0], x.co.y - AX[1]]); q = np.linalg.norm(d); t = min(q, float(np.interp(math.atan2(d[0], -d[1]) % (2 * pi), u, r, period=2 * pi)) - .0045); x.co.x, x.co.y = AX[0] + d[0] * (1 + w_ * (t / q - 1)), AX[1] + d[1] * (1 + w_ * (t / q - 1))
    o_.data.update()
for sg in (1, -1): dome(f'bake_beltstud{sg}', np.array([.014 * sg, AX[1] - BR(0), BZ]), (0, -1, 0), .0045, .003, 'stud')
# collar: stands open in front in a V, higher behind. u runs from his left front edge round the back
S = 97; uu = np.linspace(0, 1, S); ab = uu * 2 * pi; vt = VT; ce = np.array([0, -.022])
nz_ = lambda y: NF[2] + (y - NF[1]) * (NB[2] - NF[2]) / (NB[1] - NF[1]); br, bz0 = [], []
for a in ab:                                               # the foot of the collar stands on the vest, 8 mm below its neck edge
    t = np.array([math.sin(a), -math.cos(a)]); r = .07
    for _ in range(12): z = nz_(ce[1] + t[1] * r) - .010; h = VT.ray_cast(Vector((*(ce + t * .20), float(z))), Vector((-t[0], -t[1], 0)), .2); r = .5 * r + .5 * (min(.2 - h[3], .110) if h[0] is not None else .07)
    br.append(r); bz0.append(z)
br, bz0 = np.array(br), np.array(bz0); F = np.fft.rfft(br[:-1]); F[7:] = 0; q = np.fft.irfft(F, S - 1); q = np.maximum(q, br[:-1] - .0004); br = np.r_[q, q[0]] + .0022; bz0 = np.array([nz_(ce[1] - math.cos(a) * r) for a, r in zip(ab, br)]); print('collar foot radius', br.min().round(3), br.max().round(3), 'heights', bz0.min().round(3), bz0.max().round(3))
TOPA = np.radians(34) + uu * (2 * pi - 2 * np.radians(34)); sk = []
for a in TOPA:
    t = np.array([math.sin(a), -math.cos(a)]); z = 1.535 + .036 * (1 - math.cos(a)) / 2; h = SK.ray_cast(Vector((*(ce + t * .2), z)), Vector((-t[0], -t[1], 0)), .2); sk.append(.2 - h[3] if h[0] is not None else .06)
sk = np.array(sk); print('neck radius at the collar top', sk.min().round(3), sk.max().round(3)); TOPR = np.maximum(.072, sk + .010); TOPR = np.convolve(np.pad(TOPR, 8, 'edge'), np.ones(17) / 17, 'valid')
TOPZ = 1.530 + .028 * (1 - np.cos(TOPA)) / 2; edge = np.clip(np.minimum(uu, 1 - uu) / .10, 0, 1); rows = []
for t in np.linspace(0, 1, 17):
    a = ab * (1 - t) + TOPA * t; R_ = br * (1 - t) + TOPR * t + .004 * math.sin(pi * t); z = (bz0 - .012 * ss(0, .06, edge)) * (1 - t) + TOPZ * t; rows.append(np.c_[ce[0] + np.sin(a) * R_, ce[1] - np.cos(a) * R_, z])
foot = rows[0].copy(); foot[:, :2] = ce + (foot[:, :2] - ce) * (1 - .009 / br[:, None]); foot[:, 2] -= .014; rows = np.array([foot] + rows)
def shell(name, rows, th, m, R=None, C=None, back=True):
    """A thin panel with an inside: rows (R,S,3) on the outside, normals away from the point `C`-less mean axis; th thickness."""
    du = np.gradient(rows, axis=0); dv = np.gradient(rows, axis=1); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; c = rows.reshape(-1, 3).mean(0) if C is None else np.asarray(C)
    if ((rows - c) * n).sum() < 0: n = -n
    full = np.concatenate([rows, (rows - n * th)[:, ::-1]], 1); v, f = grid(full, cap0=False, cap1=False); K = rows.shape[1]
    for r0, w in ((0, 1), (rows.shape[0] - 1, -1)): f += [tuple(r0 * 2 * K + x for x in ((s, s + 1, 2 * K - 2 - s, 2 * K - 1 - s)[::w])) for s in range(K - 1)]
    o = fix(obj(name, v, f, m)); o['sheet'] = 1; return o, n
o, CN = shell('Collar', rows, .0035, 'vest', C=(0, -.022, 1.45)); q = [0, 6, 13, 22, 32, 41, 48, 55, 64, 74, 83, 90, 96]; low(o, [0, 1, 9, 17], q + [193 - i for i in q[::-1]])
lp = np.concatenate([rows[2:, 0], rows[-1, 1:-1], rows[::-1, -1][:-2]]); lp = spline(lp[::3], 160); pipe('Collar_pipe', lp, .0036, 'gold', (0, 0, 1), (0, 4, 8), 25)
# piping down the front opening
zz = np.linspace(BZ + .009, NF[2] + .004, 60); c = np.array([on(0, z, -.0002) if not np.isnan(rad(0, z)) else NF for z in zz]); c[:, 0] = 0; c[:, 1] = np.convolve(np.pad(c[:, 1], 4, 'edge'), np.ones(9) / 9, 'valid') - .0006; pipe('Frontpipe', c, .0044, 'gold', (0, -1, 0), (0, 4, 8), 9)
for i, x in enumerate((-.0095, .0095)): q = c.copy(); q[:, 0] = x; q[:, 1] += .0012; tube(f'bake_seam{i}', q, .0011, 'cord', up=(0, -1, 0), S=8)
# studs in slanting rows: height falls towards the sides
n_ = 0
for z0, L in ((1.418, (.42, .95)), (1.365, (.30, .74)), (1.300, (.40, .92, 1.40)), (1.232, (.24, .72, 1.25)), (1.168, (.42, .95, 1.45)), (1.112, (.22, .70, 1.25))):
    for a in L:
        for sg in (1, -1):
            for bk in (0, 1):
                if bk and a > 1.35: continue
                A_ = sg * (a if not bk else pi - a * .92); z = z0 - .012 * (a - .5) + (.012 if bk else 0)
                if np.isnan(rad(A_, z, (VT,))): continue
                p = on(A_, z, 0, (VT,)); h, nr, _, d_ = VT.find_nearest(Vector(p))
                if h is None or d_ > .01: continue
                if min(((Vector(p) - Vector(ARMP[x][0])).dot(Vector(-ARMP[x][1])) for x in ARMP)) < .020: continue
                o = dome(f'Stud{n_}', np.array(h) - np.array(nr) * .0006, nr, .0085, .0058, 'stud', 18); low(o, [0, 4], ev(18, 6)); n_ += 1
print('studs', n_)
# ---------------------------------------------------------------- shoulder caps
for s, k in (('.L', 1), ('.R', -1)):
    A_ = J['upperarm01' + s][0]; ct = A_ + np.array([k * -.016, .004, .014]); up_ = un([-k * .36, .08, .93]); ex = un(np.array([k, 0, 0.]) - up_ * (up_ @ [k, 0, 0.])); ey = np.cross(up_, ex); a = np.linspace(0, 2 * pi, 72, endpoint=False); rows = []
    RX, RY, H = .094, .104, .086; pr = [(q, .97 * (1 - q ** 3) ** .85 + .03 * (1 - q)) for q in np.sin(np.linspace(.16, pi / 2 - .10, 26))] + [(1.020, -.09), (1.045, -.185), (1.080, -.265), (1.125, -.315), (1.150, -.325)]      # a cap, no half ball: it runs out flat to the edge
    puff = lambda q, a: 1 + .012 * np.cos(9 * a + 1) * ss(.2, .8, q) * ss(1.1, .9, q)      # soft gathers of the cloth
    ZE = lambda a: .010 * np.cos(a) - .012 * np.sin(a) * (1 if k > 0 else 1)
    for i, (q, h) in enumerate(pr):
        R_ = q * puff(q, a); w = float(ss(.35, -.2, h)); out_ = 1 + .13 * ss(-.3, .9, np.cos(a)) * min(1, q); rows.append(ct + np.outer(np.cos(a) * RX * R_ * out_, ex) + np.outer(np.sin(a) * RY * R_, ey) + np.outer(H * h + ZE(a) * w - .010, up_))
    rows = np.array(rows); inner = []
    c0 = ct + up_ * (H * .1)
    for i in range(len(pr) - 1, 5, -1): d = rows[i] - c0; inner.append(c0 + d * (1 - .0045 / np.linalg.norm(d, axis=1))[:, None] + np.outer(np.full(72, .0006), up_))
    full = np.concatenate([rows, np.array(inner)]); v, f = grid(full, cap0=True, cap1=True); o = fix(obj('Cap' + s, v, f, 'vest')); N = len(pr); low(o, [0, 7, 14, 21, 26, 28, N - 1, N + 2, N + 9, N + 18, len(full) - 1], ev(72, 14))
    pipe('Cap' + s + '_pipe', rows[-1] - np.outer(np.full(72, .0005), up_), .0044, 'gold', up_, (0, 4, 8), 14, closed=True)
    for i, (q, w_) in enumerate(((28, .0010),)): tube(f'bake_capseam{s}{i}', rows[q] + np.outer(np.full(72, .0), up_), w_, 'cord', up=up_, S=8, closed=True)
# ---------------------------------------------------------------- tabs, four short ones
TABS = {'Tab_FL': (.18, .82), 'Tab_FR': (-.82, -.18), 'Tab_BL': (pi - .80, pi - .10), 'Tab_BR': (pi + .10, pi + .80)}
for n, (a0, a1) in TABS.items():
    aa = np.linspace(a0, a1, 33); zz = np.linspace(BZ - .002, BZ - .132, 40); R_ = np.array([[rad(x, z, (TT, VT)) for x in aa] for z in zz]); R_ = np.maximum.accumulate(R_, 0); R_ = np.minimum(R_, R_[0] + np.linspace(0, .035 if abs(a0) < 2 else .075, 40)[:, None])
    for _ in range(12): R_[:, 1:-1] = (R_[:, 1:-1] * 2 + R_[:, :-2] + R_[:, 2:]) / 4
    of = np.interp(np.linspace(0, 1, 40), [0, .12, 1], [.0015, .0050, .0100])[:, None]; mid = (a0 + a1) / 2; x = np.linspace(-1, 1, 33); wd = np.linspace(.94, 1.03, 40)[:, None]; A = mid + (aa - mid)[None] * wd; W = R_ + of + .0025 * np.cos(x * pi)[None] * np.linspace(0, 1, 40)[:, None]
    rows = np.stack([AX[0] + np.sin(A) * W, AX[1] - np.cos(A) * W, np.broadcast_to(zz[:, None], A.shape)], -1); o, nr = shell(n, rows, .0032, 'vest', C=(0, -.03, 1.0)); q = [0, 10, 22, 32]; low(o, [0, 13, 26, 39], q + [65 - i for i in q[::-1]])
    b = np.concatenate([rows[6:, 0], rows[-1, 1:-1], rows[6:, -1][::-1]]); b = b + (np.concatenate([nr[6:, 0], nr[-1, 1:-1], nr[6:, -1][::-1]]) * -.0014); b = spline(b[::3], 90); tube('bake_edge' + n, b, .0024, 'gold', up=(0, 0, 1), S=8)
# ---------------------------------------------------------------- pouch, front right
def box(name, c, ex, ey, ez, sec, m, pr, pc=None, S=32, e=.28, cap=True):
    """Rounded box lofted along ez: sec = (z, half x, half y, shift y)."""
    a = np.linspace(0, 2 * pi, S, endpoint=False) + pi / S; v, f = grid(np.array([c + ez * z + np.outer(sup(np.cos(a), e) * hx, ex) + np.outer(sup(np.sin(a), e) * hy + sy, ey) for z, hx, hy, sy in sec]), cap0=cap, cap1=cap); o = fix(obj(name, v, f, m)); return low(o, pr, pc or [3, 12, 19, 28])
a0 = -.44; nr = un([math.sin(a0), -math.cos(a0), 0]); ex = np.cross(UZ, nr); base = np.array([AX[0], AX[1], BZ - .050]) + nr * (max(rad(a0 + e, BZ - .050 + z, (TT, VT)) for e in (-.2, 0, .2) for z in (.04, 0, -.04)) + .010 + .019)
box('Pouch', base, ex, nr, UZ, [(-.045, .043, .013, -.002), (-.041, .0500, .0185, 0), (-.02, .0525, .0215, .001), (.015, .0515, .0200, 0), (.036, .0500, .0165, -.001), (.043, .0475, .0120, -.002)], 'pouch', [0, 1, 2, 4, 5])
def flap(name, pts, th):                                   # the pouch's flap: a V-shaped sheet in front
    rows = np.array([[base + ex * x + nr * y + UZ * z for x, y, z in r] for r in pts]); o, _ = shell(name, rows, th, 'pouch', C=base - nr * .1); return o
xs = np.linspace(-1, 1, 25); R_ = [[(x * .0510, -.012, .0450) for x in xs], [(x * .0525, .006, .0465) for x in xs], [(x * .0530, .0195, .040) for x in xs]] + [[(x * (.0530 - .001 * t), .0240 + .0008 * math.sin(t * pi), .040 - t * (.022 + .034 * (1 - abs(x) ** 1.3))) for x in xs] for t in np.linspace(.25, 1, 8)]
o = flap('Pouch_flap', R_, .0030); q = [0, 6, 12, 18, 24]; q = [0, 12, 24]; low(o, [0, 1, 2, 10], q + [49 - i for i in q[::-1]]); dome('bake_pouchbutton', base + nr * .0262 + UZ * -.010, nr, .0050, .0035, 'gold')
# ---------------------------------------------------------------- sack at the right hip, tied at the neck
aS = -1.42; sd = un([math.sin(aS), -math.cos(aS), 0]); r_ = max(rad(aS + e, z, (TT, VT)) for e in (-.25, 0, .25) for z in (1.06, 1.0, .95, .90)); SC = np.array([*AX, 0]) + sd * (r_ + .049); fw_ = np.cross(sd, UZ); S = 60; a = np.linspace(0, 2 * pi, S, endpoint=False)
prof = [(.880, .004, 0), (.883, .026, 0), (.892, .044, 0), (.910, .0590, 0), (.936, .0665, 0), (.962, .0645, .001), (.984, .0550, .004), (.999, .0380, .010), (1.010, .0235, .016), (1.024, .0155, .021), (1.050, .0128, .024), (1.072, .0145, .026), (1.088, .0230, .026), (1.104, .0320, .025), (1.112, .0340, .024)]
PS = spline(np.array(prof), 70); PS[:, 1] = np.maximum(PS[:, 1], .004); rows = []
for z, r, sh in PS:
    q = ss(.90, 1.03, z) * (1 - .3 * ss(1.07, 1.11, z)) if z < 1.062 else .9 * ss(1.055, 1.10, z) + .4; pl = 1 + q * .13 * np.sin(7 * a + 1.3 * math.sin(z * 30)) + .035 * np.sin(3 * a + 2 + z * 22) + .02 * np.sin(5 * a - z * 40); rr = r * pl; top = .006 * np.sin(7 * a + 1) * ss(1.09, 1.112, z)
    rows.append(SC + [0, 0, 0] - sd * sh + np.outer(np.cos(a) * rr * (.92 - .10 * ss(1.02, .97, z)), sd) + np.outer(np.sin(a) * rr * (1 + .10 * ss(1.02, .97, z)), fw_) + np.outer(z - .5 * 0 + top + np.where(z < .9, 0, 0), UZ))
inn = [SC - sd * PS[i, 2] + (rows[i] - (SC - sd * PS[i, 2]) - np.outer(np.full(S, 0), UZ)) * [.90, .90, 1] for i in range(68, 52, -2)]
v, f = grid(np.array(rows + inn), cap0=True, cap1=True); o = fix(obj('Sack', v, f, 'sack')); low(o, [0, 6, 13, 22, 31, 40, 48, 53, 61, 69, 71, 75], ev(S, 12))
z0 = 1.060; i0 = int(np.abs(PS[:, 0] - z0).argmin()); cN = SC - sd * PS[i0, 2] + UZ * z0
for j, dz in enumerate((-.003, .003)): c = np.array([cN + UZ * dz + sd * math.cos(x) * .0150 + fw_ * math.sin(x) * .0155 for x in np.linspace(0, 2 * pi, 40, endpoint=False)]); (pipe('Sack_cord', c, .0036, 'cord', (0, 0, 1), (0, 4, 8), 8, closed=True) if j else tube('bake_sackcord', c, .0030, 'cord', closed=True, S=8))
bp = np.array([*AX, 0]) + sd * (BR(aS) - .002) + UZ * BZ; pipe('Sack_loop', spline([cN - sd * .012, (cN + bp) / 2 + UZ * .012, bp + UZ * .006], 20), .0038, 'cord', (0, 0, 1), (0, 4, 8), 3)
# ---------------------------------------------------------------- sheath at the left hip with the dagger's place in it
MO = np.array([.132, -.056, 1.052]); r1 = rad(math.atan2(MO[0], -(MO[1] - AX[1])), MO[2], (TT, VT)); d_ = un([.06, .30, -.95]); T0 = MO.copy(); T0[0] += max(0, r1 + .024 - np.hypot(MO[0], MO[1] - AX[1]))
def clear(p):                                              # distance of the axis from trousers and vest
    return min(h[3] * (1 if (Vector(p) - h[0]).dot(h[1]) > 0 else -1) for h in (b.find_nearest(Vector(p)) for b in (TT, VT)))
for _ in range(80):
    m = min(min(clear(T0 + d_ * t) for t in np.linspace(0, .30, 16)) - .0150, min(clear(T0 - d_ * t) for t in np.linspace(.03, .135, 8)) - .040)      # room for a fist round the grip
    if m >= 0: break
    T0[0] += .002
print('sheath mouth', T0.round(3), 'clear mm', round(1000 * m, 1)); LS = .352; ed_ = un(np.array([0, -1., 0]) - d_ * (d_ @ [0, -1., 0])); fl_ = np.cross(d_, ed_); S = 32; a = np.linspace(0, 2 * pi, S, endpoint=False)      # ed_: towards the blade's edge (forward), fl_: the flat
t = np.linspace(0, 1, 60); wd = np.interp(t, [0, .03, .10, .6, .88, .97, 1], [.0195, .0205, .0190, .0175, .0140, .0090, .0040]); tk = np.interp(t, [0, .03, .1, .8, 1], [.0105, .0112, .0100, .0085, .0036])
out = [T0 + d_ * (LS * q) + np.outer(sup(np.cos(a), .85) * w, ed_) + np.outer(np.sin(a) * h, fl_) for q, w, h in zip(t, wd, tk)]; mouth = [T0 + d_ * x + np.outer(sup(np.cos(a), .85) * .0160, ed_) + np.outer(np.sin(a) * .0068, fl_) for x in (.001, .05)]
v, f = grid(np.array(mouth[::-1] + out), cap0=True, cap1=True); o = fix(obj('Sheath', v, f, 'sheath')); low(o, [0, 1, 2, 7, 38, 54, 61], ev(S, 8)); o.data.materials.append(mat('dark'))
for i, (q, w) in enumerate(((.03, .006), (.955, .018))): qs = np.linspace(q * LS - w, q * LS + w, 5); v, f = grid(np.array([T0 + d_ * x + np.outer(sup(np.cos(a), .85) * (np.interp(x / LS, t, wd) + o_), ed_) + np.outer(np.sin(a) * (np.interp(x / LS, t, tk) + o_), fl_) for x, o_ in zip(qs, (-.0004, .0012, .0014, .0012, -.0004))])); fix(obj(f'bake_sheathband{i}', v, f, 'gold'))
bp = on(math.atan2(T0[0], -(T0[1] - AX[1])), BZ, .003); pipe('Sheath_loop', spline([bp, (bp + T0) / 2 + [.002, 0, .010], T0 + fl_ * 0 + d_ * .018 + [.0, 0, 0]], 16), .0050, 'belt', (0, -1, 0), (0, 4, 8), 3)
json.dump({'mouth': T0.tolist(), 'down': d_.tolist(), 'edge': ed_.tolist(), 'flat': fl_.tolist(), 'length': LS, 'sack': SC.tolist(), 'sacktop': cN.tolist()}, open(P / 'work/hang.json', 'w'))
# ---------------------------------------------------------------- wrists: gold bangles right, leather cuff left, ring on the right hand
def wrist(s):
    e, w = J['lowerarm01' + s][0], J['wrist' + s][0]; d = un(w - e); k = 1 if s == '.L' else -1; x = np.array([k, 0, 0.]); x = un(x - d * (x @ d)); return w, d, x, np.cross(d, x)
def wr(s, t, n=16):                                        # mean radius and the ring's centre of the skin at t along the forearm (0 = wrist joint)
    w, d, x, y = wrist(s); P_ = []
    for a in np.linspace(0, 2 * pi, n, endpoint=False):
        q = x * math.cos(a) + y * math.sin(a); h = AR[s].ray_cast(Vector(w + d * t + q * .09), Vector(-q), .09); P_.append(np.array(h[0]) if h[0] is not None else w + d * t + q * .03)
    P_ = np.array(P_); c = P_.mean(0); r = np.linalg.norm(P_ - c, axis=1); return c, r.max(), ((P_ - c) @ x).max(), np.abs((P_ - c) @ y).max()
w, d, x, y = wrist('.R'); a = np.linspace(0, 2 * pi, 48, endpoint=False)
for i, (t, ta, tb) in enumerate(((-.022, .16, -.10), (-.037, -.10, .12), (-.054, .08, .14))):
    c, _, rx, ry = wr('.R', t); nn = un(d + x * ta + y * tb); X_ = un(x - nn * (x @ nn)); Y_ = np.cross(nn, X_); c = c + x * .0010
    pipe(f'Bangle{i}', c + np.outer(np.cos(a) * (rx + .0090), X_) + np.outer(np.sin(a) * (ry + .0090), Y_), .0042, 'gold', nn, (0, 4, 8), 15, closed=True)
w, d, x, y = wrist('.L'); T0_, T1_ = -.092, -.016; rows = []
for t, o_ in spline(np.c_[[(T0_ + .004, .0004), (T0_, .0030), (T0_ + .001, .0072), (T0_ + .010, .0078), (-.054, .0064), (T1_ - .010, .0072), (T1_ - .001, .0068), (T1_, .0030), (T1_ - .004, .0004)], np.zeros(9)], 50)[:, :2]: c, _, rx, ry = wr('.L', t); rows.append(c + np.outer(np.cos(a) * (rx + o_), x) + np.outer(np.sin(a) * (ry + o_), y))
rows = np.array(rows); v, f = grid(rows); low(fix(obj('Cuff', v, f, 'leather')), [0, 8, 14, 25, 36, 42, 49], ev(48, 12))
for i, (t, o_) in enumerate(((T0_ + .004, .0078), (T1_ - .004, .0074))): c, _, rx, ry = wr('.L', t); pipe(f'Cuff_edge{i}', c + np.outer(np.cos(a) * (rx + o_), x) + np.outer(np.sin(a) * (ry + o_), y), .0030, 'gold', d, (0, 4, 8), 12, closed=True)
for i in range(9): tube(f'bake_cufflace{i}', np.array([rows[int(8 + 34 * q), int((3 + i * 48 / 9) % 48)] for q in np.linspace(.1, .9, 6)]), .0009, 'cord', up=x, S=6)
p0, p1 = J['finger4-1.R'][0], J['finger4-2.R'][0]; c = p0 * .50 + p1 * .50; d = un(p1 - p0); x = un(np.cross(d, [0, 1, 0])); y = np.cross(d, x); r = []
for q in a: h = AR['.R'].ray_cast(Vector(c + (x * math.cos(q) + y * math.sin(q)) * .02), Vector(-(x * math.cos(q) + y * math.sin(q))), .02); r.append(.02 - h[3] if h[0] is not None else .009)
r = np.minimum(np.array(r), np.median(r) * 1.25); pipe('Ring', np.array([c + (x * math.cos(q) + y * math.sin(q)) * (e_ + .0009) for q, e_ in zip(a, r)]), .0021, 'gold', d, (0, 4, 8), 7, closed=True)
# ---------------------------------------------------------------- boots
def boot(s, k):
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; name = 'Boot' + s; S = 72; u = np.linspace(0, 2 * pi, S, endpoint=False); yaw = math.atan2(k * .16, 1.0); T_ = .400
    fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.]); rows = []; AN = an[2]
    ctr = lambda z: kn + (an - kn) * min(1, (kn[2] - z) / (kn[2] - AN)) + [0, .012 if z < .2 else .012 + .004 * (.45 - z) / .25, 0]
    W = lambda z: float(np.interp(z, [.10, .13, .18, .25, .31, .36, T_ - .02, T_ + .03], [.0400, .0425, .0475, .0570, .0640, .0680, .0715, .0750])); DP = lambda z: W(z) * float(np.interp(z, [.10, .2, .34, .45], [1.24, 1.14, 1.10, 1.06]))
    def ring(z, off=0.0):
        c = ctr(z); c[2] = z; calf = .012 * np.exp(-((z - .31) / .080) ** 2) * np.clip(-np.sin(u), 0, 1); sl = ss(.24, .17, z) * ss(.095, .13, z); ph = 2 * pi * (z - .1) / .040
        f = sl * (.0022 * (1 + .8 * np.sin(u * 2 + k)) * np.sin(ph + 1.5 * np.cos(u - .6 * k) + .6 * np.sin(2 * u + 1)) + .0012 * np.sin(ph * 1.7 + 2 * np.cos(u) + k)) + .0008 * noise(u, np.full(S, z * 60), 4 + k, 5, 1, 3); return c + np.outer(np.cos(u) * (W(z) + f + off), sd) + np.outer(np.sin(u) * (DP(z) + f + calf + off), fw)
    rows = [ring(z) for z in np.linspace(T_ - .008, .105, 60)]; v, f = grid(np.array(rows)[::-1], cap0=True, cap1=True); shaft = fix(obj(name + '_shaft', v, f, 'boot'))
    L = .200; heel = -.068; secs = []
    for x in np.linspace(0, 1, 44):                          # the foot: slim, a soft pointed toe
        y = heel + (L - heel + .012) * x; hw = np.interp(x, [0, .03, .12, .30, .50, .68, .82, .92, .98, 1], [.014, .029, .038, .037, .0385, .0445, .0425, .0330, .018, .004]); top = np.interp(x, [0, .03, .10, .25, .40, .52, .66, .80, .92, .98, 1], [.070, .115, .142, .148, .120, .094, .076, .066, .054, .040, .028]); bot = .021
        a = np.linspace(0, 2 * pi, 44, endpoint=False); ca, sa = np.cos(a), np.sin(a); px = sup(ca, .78) * hw; h = (top - bot) / 2; pz = bot + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .95) * h; cr = .0018 * np.exp(-((x - .58) / .09) ** 2) * np.sin((x - .5) * 150) * np.clip(sa, 0, 1)
        secs.append(np.array([an[0], an[1], 0]) + np.outer(px - .010 * math.sin(pi * x) * k, sd) + np.outer(np.full(44, y), fw) + np.outer(pz + cr, UZ))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_foot', v, f, 'boot'))
    bpy.ops.object.select_all(action='DESELECT'); foot.select_set(True); shaft.select_set(True); bpy.context.view_layer.objects.active = shaft; bpy.ops.object.join(); o = shaft; o.name = name; del o['grid']
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .003; bpy.ops.object.modifier_apply(modifier='r'); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 6; bpy.ops.object.modifier_apply(modifier='s')
    for p in o.data.polygons: p.use_smooth = True
    out = [(heel - .003 + (L - heel + .019) * x, np.interp(x, [0, .02, .10, .30, .50, .68, .82, .92, .98, 1], [.015, .031, .0405, .0375, .040, .0475, .0460, .0365, .021, .006]), -.010 * math.sin(pi * x) * k) for x in np.linspace(0, 1, 44)]
    def slab(nm, z0, z1, sel, ins=0.0):
        r = [q for i, q in enumerate(out) if sel(i / 43)]; lp = np.array([np.array([an[0], an[1], 0]) + a * sd + b * fw for a, b in [(q[1] - ins + q[2], q[0]) for q in r] + [(-q[1] + ins + q[2], q[0]) for q in r[::-1]]])
        rows = np.array([lp + (0, 0, z0), lp + (0, 0, z0 + .002), lp + (0, 0, z1 - .002), lp + (0, 0, z1)]); c = lp.mean(0); rows[0] = c + (rows[0] - c) * .985; rows[-1] = c + (rows[-1] - c) * .985; rows[0][:, 2] = z0; rows[-1][:, 2] = z1
        n = len(lp); v = rows.reshape(-1, 3); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)] + [tuple(range(n))[::-1], tuple(3 * n + j for j in range(n))]; return fix(obj(name + nm, v, f, 'sole'))
    slab('_sole', .010, .025, lambda x: True); slab('_heel', 0, .012, lambda x: x < .30, .002); slab('_ball', .001, .012, lambda x: x > .42, .003)
    prof = [(T_ - .036, -.0020), (T_ - .034, .0001), (T_ - .012, .0004), (T_ - .002, .0016), (T_ + .002, .0016), (T_ + .001, -.0010), (T_ - .008, -.0032), (T_ - .045, -.0050)]; rows = []; TE = lambda: .020 * np.clip(np.sin(u), 0, 1) ** 1.5 + .008 * np.clip(-np.sin(u), 0, 1) ** 2 + .006 * np.cos(u) * k - .010      # the edge: a peak in front, a dip at the sides
    for z, w in spline(np.c_[np.array(prof), np.zeros(len(prof))], 40)[:, :2]:
        c = ctr(min(z, T_)); q = ss(T_ - .040, T_ - .004, z); fl = .0060 * q; rows.append(np.array([c[0], c[1], 0]) + np.outer(np.cos(u) * (W(min(z, T_)) + w + fl), sd) + np.outer(np.sin(u) * (DP(min(z, T_)) + w + fl + .001), fw) + np.outer(z + TE() * q, UZ))
    rows = np.array(rows); v, f = grid(rows); low(fix(obj(name + '_cuff', v, f, 'boot')), [2, 10, 18, 24, 30, 39], ev(72, 14)); pipe(name + '_pipe', rows[int(rows[:, :, 2].mean(1).argmax())], .0048, 'orange', UZ, (0, 4, 8), 14, closed=True)
    BT = tree(o)
    for i, z in enumerate(np.linspace(.120, .300, 6)):       # small buttons outside, a little behind the middle
        c = np.array([*ctr(z)[:2], z]); an_ = -.30; d = sd * k * math.cos(an_) + fw * math.sin(an_); h = BT.ray_cast(Vector(c + d * .3), Vector(-d)); q = dome(f'{name}_button{i}', np.array(h[0]) - d * .0004, d, .0056, .0046, 'stud'); low(q, [0, 4], ev(12, 4))
for s, k in (('.L', 1), ('.R', -1)): boot(s, k)
# the trousers go into the boots
bm = bmesh.new(); bm.from_mesh(TROU.data); 
for s, k in (('.L', 1), ('.R', -1)):
    q = np.array([x.co[:] for x in bpy.data.objects[f'Boot{s}_cuff'].data.vertices]); g_ = q.reshape(40, 72, 3); ctr_ = g_[22].mean(0); ri = np.linalg.norm(g_[26][:, :2] - ctr_[:2], axis=1); th_ = np.arctan2(g_[26][:, 1] - ctr_[1], g_[26][:, 0] - ctr_[0]); o_ = np.argsort(th_); top = g_[20][:, 2]
    for x in bm.verts:
        if x.co.x * k > 0 and x.co.z < .50:
            d = np.array([x.co.x - ctr_[0], x.co.y - ctr_[1]]); r_ = np.linalg.norm(d); t_ = math.atan2(d[1], d[0]); lim = float(np.interp(t_, th_[o_], ri[o_], period=2 * pi)) - .0045; tz_ = float(np.interp(t_, th_[o_], top[o_], period=2 * pi)); lim += .06 * max(0, (x.co.z - tz_ - .002)) / .10
            if r_ > lim: x.co.x, x.co.y = ctr_[0] + d[0] * lim / r_, ctr_[1] + d[1] * lim / r_
bmesh.ops.delete(bm, geom=[x for x in bm.verts if x.co.z < .352], context='VERTS'); bm.to_mesh(TROU.data); bm.free(); TROU.data.update()
# ---------------------------------------------------------------- knitted cap
HC = np.array([0, -.030]); S = 96; u = np.linspace(0, 2 * pi, S, endpoint=False); hd = lambda z: np.array([(lambda h: .16 - h[3] if h[0] is not None else 0.)(SK.ray_cast(Vector((HC[0] + math.sin(a) * .16, HC[1] - math.cos(a) * .16, float(z_))), Vector((-math.sin(a), math.cos(a), 0)), .16)) for a, z_ in zip(u, np.broadcast_to(z, S))])
co = -np.cos(u)                                              # -1 in front, 1 behind
RZ = lambda c: EZ + .024 - .031 * ss(-1, 1, c) - .004 * np.sin(u) ** 2 * 0      # rim's lower edge: low over the brows, lower behind
r0 = np.max([np.minimum(hd(RZ(co) + e), .112) for e in (.004, .016, .028)], 0); ear = np.abs(np.abs(((u + pi) % (2 * pi)) - pi) - 1.72) < .42; F = np.fft.rfft(np.where(ear, np.interp(u, u[~ear], r0[~ear], period=2 * pi), r0)); F[5:] = 0; r0 = np.fft.irfft(F, S); r0 += max(0, float(np.max(np.where(ear, 0, 1) * (np.max([hd(RZ(co) + e) * (hd(RZ(co) + e) < .112) for e in (.004, .028)], 0) - r0)))); print('cap rim radius', r0.min().round(3), r0.max().round(3))
rows = []; ph = u * 1.0
RM = [(.010, .0005), (.000, .0030), (-.002, .0090), (.003, .0155), (.012, .0185), (.023, .0170), (.031, .0115), (.034, .0060)]      # the rolled rim: height over its lower edge, thickness
RM = spline(np.c_[np.array(RM), np.zeros(len(RM))], 30)[:, :2]
for z, t in RM: rows.append(np.c_[HC[0] + np.sin(u) * (r0 + t), HC[1] - np.cos(u) * (r0 + t), RZ(co) + z])
top0 = rows[-1]; TIP = np.array([0, .058, EZ + .185]); 
# the crown: sections from the rim up to a blunt point that leans back; from the side the front climbs in a full curve and the back stands nearly upright
G = [(0, 0, 0, 1, 1), (.16, 0, .004, 1.015, 1.01), (.34, 0, .010, .985, .965), (.52, 0, .0215, .850, .835), (.68, 0, .0365, .660, .655), (.81, 0, .0500, .460, .465), (.91, 0, .0610, .285, .290), (.97, 0, .0680, .205, .185), (1.0, 0, .0710, .110, .105)]
G = spline(np.array(G), 44); zb = top0[:, 2]; ZT = EZ + .172; Rm = (r0 + .006)
for i, (t, _, sh, fx, fy) in enumerate(G[1:]):
    z = zb * (1 - t) + ZT * t; sl = .0024 * np.sin(3 * u + 9 * t) * math.sin(pi * t) + .0045 * np.exp(-((t - .80 - .10 * np.cos(u)) / .055) ** 2) * (co > -.3) * -1 * ss(-.3, .4, co); q = np.c_[np.sin(u) * (Rm * fx + sl), sh - np.cos(u) * (Rm * fy + sl)]; rows.append(np.c_[HC[0] + q[:, 0], HC[1] + q[:, 1], z])
v, f = grid(np.array(rows), cap0=False, cap1=True); o = fix(obj('Hat', v, f, 'cap')); nR = len(rows); low(o, [0, 5, 11, 17, 25, 29] + [29 + int(x) for x in (8, 15, 22, 28, 33, 38, 43)], ev(S, 18))
# ---------------------------------------------------------------- the red cloth: a tension shell over nose, cheeks and jaw, folds run back to the knot
S = 121; TH = np.linspace(-pi, pi, S); V_ = 41; MC = np.array([0, -.040])
af = np.abs(TH); tz = EZ + np.interp(af, [0, .30, .75, 1.25, 1.75, 2.3, pi], [-.0150, -.0230, -.0210, -.0290, -.0460, -.0510, -.0520]); bz_ = EZ + np.interp(af, [0, .45, .95, 1.4, 1.9, 2.5, pi], [-.1280, -.1240, -.1130, -.1000, -.0890, -.0830, -.0810])
tz = np.convolve(np.r_[tz[-9:-1], tz, tz[1:9]], np.ones(17) / 17, 'valid') * .6 + tz * .4; bz_ = np.convolve(np.r_[bz_[-9:-1], bz_, bz_[1:9]], np.ones(17) / 17, 'valid')
q = np.linspace(0, 1, V_)[:, None]; Z = tz * (1 - q) + bz_ * q; R = np.zeros((V_, S))
for i in range(V_):
    for j, th in enumerate(TH):
        d = Vector((math.sin(th), -math.cos(th), 0)); h = SK.ray_cast(Vector((MC[0], MC[1], float(Z[i, j]))) + d * .2, -d, .2); R[i, j] = min(.2 - h[3], .150) if h[0] is not None else .03
ear = (af > 1.25) & (af < 2.0); lim = np.interp(af, [1.1, 1.3, 1.6, 2.0, 2.3], [9, .088, .083, .084, 9]); R = np.minimum(R, lim); base_ = R.copy(); R = R + .004
for it in range(500):                                       # cloth spans hollows: it never lies deeper than the skin, everywhere else it is stretched straight
    N_ = R.copy(); N_[1:-1] = .25 * (R[:-2] + R[2:]) + .5 * R[1:-1]; N_[0] = .7 * R[0] + .3 * R[1]; N_[-1] = R[-2] * .4 + R[-1] * .6; L_, Q_ = np.roll(R[:, :-1], 1, 1), np.roll(R[:, :-1], -1, 1); h_ = N_[:, :-1] * .5 + .25 * (L_ + Q_); N_[:, :-1] = h_; N_[:, -1] = N_[:, 0]; R = np.maximum(N_, base_ + .0032)
R[-1] = np.minimum(R[-1], R[-2] - .001)
def fold_(j0, z0, j1, z1, w, h): # a fold from (angle, height) to (angle, height)
    t = np.clip((np.abs(TH) - j0) / (j1 - j0), 0, 1); zc = EZ + z0 + (z1 - z0) * t; e = np.sin(pi * np.clip((np.abs(TH) - j0) / (j1 - j0), 0, 1)) ** .6; return h * np.exp(-((Z - zc) / w) ** 2) * e
FD = fold_(.18, -.040, 2.9, -.062, .0042, .0036) + fold_(.42, -.058, 3.0, -.067, .0040, .0034) + fold_(.30, -.082, 2.9, -.073, .0046, .0034) + fold_(.55, -.100, 2.8, -.078, .0044, .0030) + fold_(.05, -.112, 1.5, -.094, .0050, .0022) - fold_(.30, -.049, 2.9, -.0645, .0030, .0018) - fold_(.4, -.070, 2.9, -.070, .0032, .0020) - fold_(.4, -.091, 2.8, -.0755, .0032, .0018)
FD = FD * (1 + .25 * np.sin(TH * 7)); R2 = R + FD + .0010 * noise(np.broadcast_to(TH * 1.2, Z.shape), Z * 60, 3)
def shellpt(R_, off): r = R_ + off; return np.stack([MC[0] + np.sin(TH) * r, MC[1] - np.cos(TH) * r, Z], -1)
out = shellpt(R2, 0); hem = [shellpt(R2, -.0004)[0] + [0, 0, .0022], shellpt(R2, -.0024)[0] + [0, 0, .0018], shellpt(R2, -.0036)[0] - [0, 0, .004]]; hemb = [shellpt(R2, -.0016)[-1] - [0, 0, .0020], shellpt(R2, -.0034)[-1] - [0, 0, .0006], shellpt(R2, -.0042)[-3], shellpt(R2, -.0050)[-9], shellpt(R2, -.0060)[-15]]
full = np.concatenate([np.array(hem[::-1]), out, np.array(hemb)])[:, :-1]; v, f = grid(full); o = fix(obj('Mask', v, f, 'mask')); jj = [0, 6, 12, 18, 23, 28, 34, 40, 46, 51, 55, 60, 65, 69, 74, 80, 86, 92, 97, 102, 108, 114]; low(o, [0, 2, 3, 12, 18, 24, 31, 38, 43, 45, 48], jj)
np.savez(P / 'work/mask.npz', TH=TH, tz=tz, bz=bz_, R=R, MC=MC)
# the knot: a wrapped lump and two short ends
kc = np.array([0, MC[1] + R[20, 0] + .007, (tz[0] + bz_[0]) / 2 + .026]); a = np.linspace(0, 2 * pi, 32, endpoint=False); rows = []
for t in np.linspace(-1, 1, 21): r = math.sqrt(max(0, 1 - abs(t) ** 2.6)) * (1 + .10 * math.sin(t * 5 + 1)); rows.append(kc + np.array([t * .021, 0, .002 * math.sin(t * 3)]) + np.outer(np.cos(a) * r * .0125 * (1 + .10 * np.cos(3 * a + t * 3)), (0, 1, 0)) + np.outer(np.sin(a) * r * .0140, UZ))
v, f = grid(np.array(rows), cap0=True, cap1=True); low(fix(obj('Knot', v, f, 'mask')), [1, 5, 10, 15, 19], ev(32, 7))
for sg, n in ((1, 'L'), (-1, 'R')):
    c = spline([kc + [sg * .004, .004, -.002], kc + [sg * .016, .010, .004], kc + [sg * .026, .011, .008], kc + [sg * (.036 if sg > 0 else .032), .009, .012 + .003 * sg]], 24); t, nr, b_ = frames(c, (0, 1, 0)); X = np.linspace(-1, 1, 13); rows = [c[i] + np.outer(X * np.interp(i / 23, [0, .3, 1], [.0070, .0125, .0150]), b_[i]) + np.outer(.0022 * np.cos(X * 5 + i * .15), nr[i]) + np.outer(X * .007 * (i / 23) ** 3 * sg, t[i]) for i in range(24)]
    o, _ = shell('Knot_end' + n, np.array(rows), .0030, 'mask', C=kc - [0, .2, 0]); q = [0, 6, 12]; low(o, [0, 8, 16, 23], q + [25 - i for i in q[::-1]])
for o in (body,): bpy.data.objects.remove(o)
print('PARTS', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and 'bake' not in o.name}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/parts.blend'))
