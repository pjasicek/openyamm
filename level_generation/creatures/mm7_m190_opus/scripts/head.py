"""Step 1d: face, horned helmet, beard, moustache, braids, hair at the back and the cloth collar. Detailed surfaces (high). Writes work/head.blend."""
exec(open(__file__.replace('head.py', 'helpers.py')).read())
eL = J['eye.L'][0]; EZ, EY = eL[2], eL[1]; co = np.array([v.co[:] for v in body.data.vertices]); C = np.array([0, -.045, EZ]); rad = math.radians
def hit(th, z, off=0.0):                                  # face surface at the angle th (0 = front, + = his left) and height z
    d = np.array([math.sin(th), -math.cos(th), 0]); c = np.array([0, C[1], z]); h = BV.ray_cast(Vector(c + d * .3), Vector(-d)); return c + d * (.3 - h[3] + off) if h[0] else c + d * .06
def face(x, z, off=0.0): h = BV.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))); return np.array([x, -.5 + h[3] - off, z])
MZ = 1.0955; NZ = 1.116
# ---------------------------------------------------------------- face
me = body.data.copy(); o = bpy.data.objects.new('Skin', me); sc.collection.objects.link(o); o.vertex_groups.clear(); bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (f.calc_center_median().z > 1.015 and abs(f.calc_center_median().x) < .115)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 2; bpy.ops.object.modifier_apply(modifier='s'); me = o.data; me.materials.clear(); me.materials.append(mat('skin'))
for p in me.polygons: p.use_smooth = True; p.material_index = 0
v = np.array([p.co[:] for p in me.vertices]); x, y, z = v.T; ax = np.abs(x); fr = ss(-.075, -.105, y); d = np.zeros((len(v), 3))
d[:, 1] -= .0050 * np.exp(-(ax / .010) ** 2 - ((z - 1.156) / .012) ** 2) * fr                    # a straight, strong bridge under the brow
d[:, 1] -= .0038 * np.exp(-(ax / .015) ** 2 - ((z - 1.124) / .011) ** 2) * fr; wing = np.exp(-((ax - .0145) / .0085) ** 2 - ((z - 1.1205) / .0085) ** 2) * fr; d[:, 0] += np.sign(x) * .0044 * wing; d[:, 1] -= .0022 * wing      # bulb and broad wings
d[:, 1] -= .0072 * np.exp(-((ax - .046) / .016) ** 2 - ((z - 1.127) / .0135) ** 2) * fr           # heavy cheeks under the eyes
nl = ax - (.0225 + .55 * (1.128 - z)); d[:, 1] += .0034 * np.exp(-(nl / .0036) ** 2) * ss(1.134, 1.126, z) * ss(1.098, 1.106, z) * fr      # fold from the wing of the nose to the moustache
d[:, 1] -= .0020 * np.exp(-((ax - .030) / .017) ** 2 - ((z - 1.1425 + .10 * (ax - .03)) / .0035) ** 2) * fr      # bags
d[:, 1] -= .0034 * np.exp(-(ax / .0090) ** 2 - ((z - 1.1725) / .0070) ** 2) * fr; d[:, 1] += .0030 * np.exp(-(ax / .0125) ** 2 - ((z - 1.1610) / .0028) ** 2) * fr      # the frown: a fold pressed down over the root of the nose, a crease under it
d[:, 1] += .0034 * np.exp(-((ax - .0078 - .10 * (z - 1.172)) / .0024) ** 2 - ((z - 1.177) / .0100) ** 2) * fr         # two upright lines between the brows
d[:, 1] += np.where(y > -.02, (y + .02) * -.16, 0)          # the skull stays inside the helmet
k_ = ss(0, .022, z - (1.1985 - .215 * (y + .190))); d[:, 0] -= x * .13 * k_; d[:, 1] -= (y + .055) * .13 * k_; d[:, 2] -= .012 * k_ * ss(1.20, 1.25, z)
b = np.exp(-((z - (1.1668 + .30 * (ax - .010) - 13. * np.maximum(0, ax - .030) ** 2)) / .0054) ** 2) * ss(.006, .012, ax) * ss(.058, .046, ax) * fr      # bushy brows
st = np.sin(ax * 900 + z * 700) * .5 + np.sin(ax * 1700 - z * 500 + 1) * .3; d[:, 1] -= b * (.0080 + .0010 * st); d[:, 2] -= .0022 * b
me.vertices.foreach_set('co', (v + d).ravel()); at_ = me.attributes.new('brow', 'FLOAT', 'POINT'); at_.data.foreach_set('value', b); me.materials.append(mat('hair')); me.update()
for p in me.polygons: p.material_index = int(np.mean([b[i] for i in p.vertices]) > .42)
# eyes: the socket is cut out and rebuilt as lid loops that end on the ball (eyelid.py)
exec(open(__file__.replace('head.py', 'eyelid.py')).read()); bm = bmesh.new(); bm.from_mesh(me); T0 = BVHTree.FromBMesh(bm); bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(inside(f.calc_center_median(), k) for k in (1, -1))], context='FACES'); isl, seen = [], set()
for x_ in bm.faces:                                        # what is left of the pockets behind the lids
    if x_ in seen: continue
    st_, c_ = [x_], []; seen.add(x_)
    while st_:
        y_ = st_.pop(); c_.append(y_)
        for e_ in y_.edges:
            for z_ in e_.link_faces:
                if z_ not in seen: seen.add(z_); st_.append(z_)
    isl.append(c_)
for c_ in sorted(isl, key=len)[:-1]: bmesh.ops.delete(bm, geom=c_, context='FACES')
bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS')
for k in (1, -1):
    vs = loop(bm, k); ph_ = [angle(q.co, k) for q in vs]
    for q, p_ in zip(vs, ph_): x_, z_ = edge(p_); h_ = T0.ray_cast(Vector((x_ * k, -.5, z_)), Vector((0, 1, 0))); q.co = Vector((x_ * k, h_[0].y if h_[0].y < -.085 else q.co.y, z_))
    R_, fs = patch(bm, k, vs, [0, .03, .07, .11, .17, .24, .32, .40, .48, .56, .66, .76, .88], smooth=2); print('lids', k, len(vs), 'points round the eye, widest gap deg', round(math.degrees(max(np.diff(ph_))), 1))
    for f_ in fs: f_.smooth = True; f_.material_index = 0
bm.to_mesh(me); bm.free(); me.update()
for s, k in (('.L', 1), ('.R', -1)):
    vv, f, m_ = eyeball(k, [.0010, PUPIL, .0040, .0050, IRIS, .0076, .0092, .0108, .0124, .0138, .0147], 32); o = obj('Eye' + s, vv, f, 'eye'); o.data.materials.append(mat('iris')); o.data.materials.append(mat('pupil')); o.data.polygons.foreach_set('material_index', m_)
# ---------------------------------------------------------------- helmet
HC = np.array([0, -.057, 0]); HA, HD = .1150, .1340; S = 128; a = np.linspace(0, 2 * math.pi, S, endpoint=False); tilt = lambda y: 1.1985 - .215 * (y + .190)                # lower edge: high in front, low at the back
def dm(t, off=0.0):                                        # 0 = rim, 1 = crown
    el = t * math.pi / 2; q = math.cos(el) ** .92; xy = HC + np.c_[np.cos(a) * (HA + off) * q, np.sin(a) * (HD + off) * q, 0 * a]; xy[:, 2] = tilt(HC[1] + np.sin(a) * HD * q) * (1 - 0) + (.112 + off) * math.sin(el) ** .95 * (1 if True else 0); return xy
T = np.r_[np.linspace(-.02, .97, 60)]; rows = [dm(max(t, 0)) - np.array([0, 0, .012]) * (t < 0) for t in T]; rows = np.array(rows); ctr = np.exp(-(rows[..., 0] / .0165) ** 8); step = .0036 * ctr * ss(.1, .18, T)[:, None]; seam = .0022 * np.exp(-((np.abs(rows[..., 0]) - .0185) / .0022) ** 2)
n = rows - (HC + [0, 0, 1.19]); n /= np.linalg.norm(n, axis=2)[..., None]; rows = rows + n * (step - seam * ss(.1, .2, T)[:, None])[..., None]; vv, f = grid(rows, cap1=True); fix(obj('Helm', vv, f, 'steel'))
pr = spline([(-.004, -.012, 0), (-.0135, .000, 0), (-.0135, .0060, 0), (-.010, .0088, 0), (.004, .0080, 0), (.012, .0092, 0), (.0165, .0060, 0), (.0165, -.0005, 0)], 34); rows = [dm(0, o_) + [0, 0, q] for q, o_, _ in pr]; inner = []
for t in np.linspace(1, 0, 4)[:-1]:                        # underside: closes to the head
    pass
sk = np.array([hit(math.atan2(math.cos(q), -math.sin(q)), 1.185 if math.sin(q) < .2 else 1.165, -.018) for q in a]); sk[:, 2] = dm(0)[:, 2] + .004; rows = [sk, (sk * .35 + rows[0] * .65)] + rows; vv, f = grid(np.array(rows)); fix(obj('Helm_rim', vv, f, 'gold'))
r = [dome('r', dm(0, .0085)[int(i)] , (dm(0, .02)[int(i)] - dm(0)[int(i)]), .0058, 'gold') for i in np.arange(0, S, 16)]; join('Helm_rim_rivets', r); r = []
for t in (.24, .42, .60):
    for i in (96, 32): p = dm(t, .0036)[i]; q = dm(t, .02)[i] - dm(t)[i]; r.append(dome('r', p, q, .0062, 'steel'))
join('Helm_rivets', r)
top = dm(.985).mean(0); ca = lambda R, z, S2=40: np.array([top + [math.cos(q) * R, math.sin(q) * R, z] for q in np.linspace(0, 2 * math.pi, S2, endpoint=False)])
pr = [(.030, -.010), (.033, -.004), (.0345, .001), (.032, .005), (.029, .008), (.030, .012), (.028, .0155), (.022, .017)]; vv, f = grid(np.array([ca(R, z) for R, z in pr])); fix(obj('Spike_ring', vv, f, 'gold')); vv, f = grid(np.array([ca(R, z) for z, R in zip(np.linspace(.012, .098, 24), np.r_[np.linspace(1, .04, 24) ** 1.12 * .0235])]), cap1=True); fix(obj('Spike', vv, f, 'steel'))
for s, k in (('.L', 1), ('.R', -1)):
    pts = np.array([[.072, -.040, 1.226], [.100, -.030, 1.243], [.134, -.016, 1.268], [.166, .000, 1.305], [.184, .012, 1.350], [.183, .012, 1.395], [.166, .002, 1.432]]) * [k, 1, 1]; c = spline(pts, 70); q = np.linspace(0, 1, 70); w = np.interp(q, [0, .1, .3, .55, .8, .94, 1], [.0405, .0400, .0360, .0275, .0150, .0055, .0012]); t, nn, b = frames(c, (0, 1, 0)); an = np.linspace(0, 2 * math.pi, 48, endpoint=False); rows = []
    for i in range(70): rr = w[i] * (1 + .020 * math.sin(q[i] * 60) * ss(.6, .1, q[i]) + .010 * np.sin(an * 7 + q[i] * 9) * ss(.8, .3, q[i])); rows.append(c[i] + np.outer(np.cos(an) * rr, nn[i]) + np.outer(np.sin(an) * rr, b[i]))
    vv, f = grid(np.array(rows), cap1=True); fix(obj('Horn' + s, vv, f, 'horn'))
    pr = [(.004, .030), (.006, .0465), (.010, .0490), (.014, .0470), (.024, .0455), (.030, .0470), (.034, .0480), (.037, .0455), (.0375, .036)]; pc, pt, pn, pb = [np.array([np.interp(x_, np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))], z_[:, j]) for j in range(3)]) for x_ in [0] for z_ in (c, t, nn, b)] if False else (None,) * 4; cl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; rows = []
    for x_, R in spline([(x_, R, 0) for x_, R in pr], 30)[:, :2]: i = min(69, int(np.searchsorted(cl, max(0, x_)))); p = c[0] + t[2] * x_; rows.append(p + np.outer(np.cos(an) * R, nn[2]) + np.outer(np.sin(an) * R, b[2]))
    vv, f = grid(np.array(rows)); fix(obj('Horn_ring' + s, vv, f, 'gold'))
# ---------------------------------------------------------------- beard: one closed mass, big locks, uneven tips
def hairs(u, v, k, seed): g = np.random.default_rng(seed); p, q = g.uniform(0, 6.28, 2); return np.abs(np.sin(math.pi * (u * k / 2 + .55 * np.sin(5.2 * v + p + 2 * u) * v + .18 * np.sin(13 * v + q)))) ** .75
def saw(u, k, seed): g = np.random.default_rng(seed); x = (u + 1) / 2 * k; i = np.floor(x).astype(int); fr = x - i; h = g.uniform(.45, 1, k + 1); return h[np.clip(i, 0, k)] * (1 - np.abs(fr * 2 - 1))
LK = np.array([-1, -.64, -.25, .19, .62, 1.0]); TIP = np.array([.888, .806, .752, .790, .872]); NC = 42; U, V_ = 5 * NC + 1, 170; lk = np.minimum(np.arange(U) // NC, 4); fs_ = (np.arange(U) - lk * NC) / NC; u = LK[lk] + (LK[lk + 1] - LK[lk]) * fs_; v = np.linspace(0, 1, V_); au = np.abs(u); th = np.radians(u * 82)
zt = np.interp(au, [0, .18, .34, .50, .66, .82, 1], [1.081, 1.081, 1.090, 1.111, 1.130, 1.150, 1.172]); E = np.array([hit(t, z_, .0005) for t, z_ in zip(th, zt)]); NT_ = np.r_[1.015, np.maximum(TIP[:-1], TIP[1:]) + .026, 1.010]; ap = np.array([.62, .55, .50, .46, .38])[lk]; q_ = np.where(fs_ < ap, fs_ / ap, (1 - fs_) / (1 - ap)); nz_ = np.where(fs_ < ap, NT_[lk], NT_[lk + 1]); zb = nz_ + (TIP[lk] - nz_) * q_ ** .80 - .006 * saw(u, 13, 8) * (1 - q_)
wz = lambda z: np.interp(z, [.70, .76, .80, .85, .90, .96, 1.02, 1.08, 1.13, 1.18], [.020, .036, .052, .066, .078, .088, .095, .096, .092, .088]); yz = lambda z: np.interp(z, [.70, .78, .85, .90, .95, 1.0, 1.05, 1.085, 1.11], [-.257, -.261, -.259, -.250, -.236, -.215, -.191, -.170, -.150]); dz = lambda z: np.interp(z, [.72, .80, .90, .96, 1.02, 1.06, 1.10, 1.16], [.012, .024, .042, .060, .085, .105, .115, .110])
FR = np.zeros((V_, U, 3)); LAY = np.array([-.0035, .0015, .0060, .0005, -.0045])[lk]      # the middle lock lies on its neighbours, these on the outer ones
for i, q in enumerate(v):
    uw = np.clip(u + .050 * math.sin(4.6 * q + .4) * q * (1 - au ** 4) + .022 * np.sin(9 * q + 4 * u) * q * (1 - au ** 4), -1, 1); z = zt + (zb - zt) * q; sn = np.sin(uw * math.pi / 2); xf = wz(z) * np.sign(sn) * np.abs(sn) ** .92; yf = yz(z) + dz(z) * (1 - np.cos(uw * math.pi / 2)) ** 1.15; Fp = np.c_[xf, yf, z]; on = np.array([hit(t, max(z_, 1.052), .004 + .035 * min(1, q * 4)) for t, z_ in zip(th, z)]) if q < .30 else Fp; on[:, 2] = z; w = ss(0, .26, q); FR[i] = on * (1 - w) + Fp * w; FR[i] = FR[i] * (1 - ss(.03, 0, q)) + E * ss(.03, 0, q)
gx = np.gradient(FR, axis=1); gy = np.gradient(FR, axis=0); N = np.cross(gx, gy); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; N *= np.sign((N * [0, -1, 0]).sum(2).mean())
for _ in range(6): N[:, 1:-1] = (N[:, :-2] + N[:, 2:] + 2 * N[:, 1:-1]) / 4
N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; vv_, uu = np.meshgrid(v, u, indexing='ij')
thk = np.interp(v, [0, .1, .4, .8, .93, 1], [.006, .018, .030, .020, .012, .0])[:, None] * (1 - au ** 5)[None] + .004 * (1 - ss(.93, 1, vv_)); thk[-1] = 0
big = np.sin(math.pi * fs_ ** np.array([.80, .85, 1.0, 1.2, 1.25])[lk]) ** .62
rel = (.0210 * (big - .62)[None] * ss(.06, .30, vv_) + LAY[None] * ss(.10, .40, vv_) + .0052 * (hairs(uu, vv_, 13, 1) - .6) * ss(.04, .22, vv_) + .0034 * (hairs(uu, vv_, 25, 2) - .6) * ss(.02, .1, vv_) + .0013 * (hairs(uu, vv_, 61, 3) - .6)) * (1 - .65 * ss(.90, 1, vv_)) * (1 - .4 * au ** 6)[None]
thk = np.maximum(thk, (.004 - rel) * (1 - ss(.96, 1, vv_)))      # no furrow comes out at the back
F1 = FR + N * rel[..., None]; BK = FR + np.array([0, 1., 0]) * thk[..., None]; BK[-1] = F1[-1]
rows = np.concatenate([F1, BK[:, ::-1]], 1); vv, f = grid(rows, cap0=True); o = fix(obj('Beard', vv, f, 'hair')); o['front'] = U; o['lock'] = NC
# ---------------------------------------------------------------- moustache: broad and flat, lies on lip and beard, both ends sink into the beard
BB = BVHTree.FromPolygons([x.co[:] for x in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
def under_(x, z):                                          # what the moustache lies on: the farther forward of face and beard
    h = [t.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))) for t in (BV, BB)]; h = [q for q in h if q[0]]; q = min(h, key=lambda q: q[0].y); return q[0].y
for s, k in (('.L', 1), ('.R', -1)):
    pts = np.array([[.0010, NZ - .0045, .0045], [.0120, NZ - .0065, .0075], [.0250, NZ - .0120, .0085], [.0375, 1.0925, .0080], [.0480, 1.0760, .0065], [.0555, 1.0560, .0045], [.0600, 1.0340, .0015], [.0625, 1.0120, -.0035], [.0635, .9930, -.0100]])
    if k < 0: pts = pts * [1.02, 1, 1] + np.outer(np.linspace(0, 1, 9) ** 2, (.0, .012, 0))
    q = np.linspace(0, 1, 80); c2 = spline(np.c_[pts[:, :2], pts[:, 2]], 80); g_ = lambda x, z: np.mean([under_(k * (x + a_), z + b_) for a_, b_ in ((0, 0), (.005, 0), (-.005, 0), (0, .005), (0, -.005))]); y0 = np.array([g_(x, z) for x, z in c2[:, :2]])
    for _ in range(25): y0[1:-1] = (y0[:-2] + 2 * y0[1:-1] + y0[2:]) / 4
    ny = np.array([[(under_(k * (x + .009), z) - under_(k * max(x - .009, .0005), z)) / .018, -1, (under_(k * x, z + .008) - under_(k * x, z - .008)) / .016] for x, z in c2[:, :2]]); ny[:, 0] = np.clip(ny[:, 0], -.2, 1.1); ny[:, 2] = np.clip(ny[:, 2], -.7, .7)
    for _ in range(60): ny[1:-1] = (ny[:-2] + 2 * ny[1:-1] + ny[2:]) / 4
    ny /= np.linalg.norm(ny, axis=1)[:, None]; ny[:, 0] *= k; c = np.c_[c2[:, 0] * k, y0, c2[:, 1]] + ny * c2[:, 2:3]; t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = ny - t * (ny * t).sum(1)[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None]; b = np.cross(t, nn)
    w = np.interp(q, [0, .10, .28, .50, .72, .88, 1], [.0090, .0150, .0195, .0205, .0175, .0115, .0030]); wn = np.interp(q, [0, .12, .35, .6, .85, 1], [.0070, .0085, .0090, .0080, .0060, .0040]); an = np.linspace(0, 2 * math.pi, 56, endpoint=False); ca_, sa_ = np.cos(an), np.sin(an); sec = np.sign(ca_) * np.abs(ca_) ** .7 * np.where(ca_ < 0, .6, 1) * (1 - .34 * np.exp(-((an - .10) / .22) ** 2) - .34 * np.exp(-((an - 2 * math.pi - .10) / .22) ** 2)); rows = []      # two locks side by side
    for i in range(80): st = 1 + .13 * np.sin(9 * an + 7 * q[i]) + .07 * np.sin(19 * an - 9 * q[i]); rows.append(c[i] + np.outer(sec * wn[i] * st, nn[i]) + np.outer(sa_ * w[i] * (1 + .3 * (st - 1)), b[i]))
    vv, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Moustache' + s, vv, f, 'hair'))
# ---------------------------------------------------------------- plaits from the temples with brass beads and a tuft
for s, k in (('.L', 1), ('.R', -1)):
    ty = lambda x, z, o_: trunk(z, 0, [math.radians(-90 + k * d_) for d_ in range(0, 80, 2)]); pts = [(.088, -.092, 1.186), (.0935, -.100, 1.140), (.0985, -.120, 1.085), (.1035, -.156, 1.030), (.1055, -.194, .985), (.1045, -.220, .935), (.1025, -.233, .890)]; pts = [np.array(p) * [k, 1, 1] for p in pts]; c = spline(pts, 150); t, nn, b = frames(c, (0, -1, 0)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; W = 2 * math.pi / .081; os_ = []
    g = np.interp(L, [0, .05, L[-1]], [.92, 1.05, .82])
    for j in range(3): ph = W * L + j * 2 * math.pi / 3; cc = c + b * (.0082 * g * np.sin(ph))[:, None] + nn * (.0050 * np.sin(2 * ph))[:, None]; os_.append(tube('r', cc, .0074 * g * (1 + 0 * L), 'hair', up=(0, -1, 0), S=14))
    join('Braid' + s, os_); ph = W * L; an = np.linspace(0, 2 * math.pi, 24, endpoint=False)
    side_ = lambda sg: np.max([sg * .0082 * np.sin(ph + j * 2 * math.pi / 3) for j in range(3)], 0) + .0074      # how far the strands reach on this side: a bow per turn, the two sides in turn
    lo_, hi_ = side_(-1), side_(1); swell = lambda x: x.mean() + (x - x.mean()) * 1.9; lo_, hi_ = swell(lo_), swell(hi_); vv, f = grid(np.array([c[i] + np.outer(np.cos(an) * .0112 * g[i], nn[i]) + np.outer(np.where(np.sin(an) > 0, hi_[i], lo_[i]) * np.sin(an) * g[i], b[i]) for i in range(150)]), cap0=True, cap1=True); o = fix(obj('BraidSrc' + s, vv, f, 'hair')); d2 = hi_ - lo_; o['turns'] = [0] + [i for i in range(1, 149) if (d2[i] - d2[i - 1]) * (d2[i + 1] - d2[i]) <= 0 and d2[i] != d2[i - 1]] + [149]
    e, d_ = c[-1], t[-1]; rows = []
    for q, R in spline([(q, R, 0) for q, R in [(-.030, .010), (-.031, .0145), (-.027, .0160), (-.022, .0145), (-.012, .0142), (-.007, .0162), (-.003, .0145), (.012, .0142), (.017, .0165), (.021, .0145), (.021, .008)]], 40)[:, :2]: rows.append(e + d_ * q + np.outer(np.cos(an) * R, nn[-1]) + np.outer(np.sin(an) * R, b[-1]))
    vv, f = grid(np.array(rows)); fix(obj('Bead' + s, vv, f, 'gold')); rows = []; an = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    for q in np.linspace(0, 1, 44): R = float(np.interp(q, [0, .12, .4, .7, .92, 1], [.0105, .0150, .0190, .0150, .0055, .0008])); sr = 1 + (.10 * np.sin(7 * an + 3 * q) + .06 * np.sin(15 * an - 4 * q)) * min(1, q * 5); rows.append(e + d_ * (.016 + .082 * q) + np.outer(np.cos(an) * R * .85 * sr, nn[-1]) + np.outer(np.sin(an) * R * sr, b[-1]))
    vv, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Tuft' + s, vv, f, 'hair'))
# ---------------------------------------------------------------- cloth collar: laid over plates and shoulders, seen from a point inside the chest
with bpy.data.libraries.load(str(P / 'work/parts.blend')) as (A_, B_): B_.objects = [n for n in A_.objects if n in ('Plate_front', 'Plate_back', 'Pauldron.L', 'Pauldron.R')]
with bpy.data.libraries.load(str(P / 'work/mail.blend')) as (A_, Bm): Bm.objects = ['Mail']
dg = bpy.context.evaluated_depsgraph_get(); tr = [BVHTree.FromPolygons([x.co[:] for x in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for o in B_.objects + Bm.objects] + [BV]
Q = np.array([0, -.005, .900]); A, M = 176, 64; phi = np.linspace(0, 2 * math.pi, A, endpoint=False); s = np.linspace(0, 1, M); sn = np.sin(phi)
e0 = np.interp(np.degrees(phi), [0, 40, 90, 140, 180, 225, 255, 270, 285, 315, 360], [30, 27, 16, 27, 30, 28, 13, 6, 13, 28, 30]); k_ = np.exp(-.5 * (np.arange(-12, 13) / 4) ** 2); k_ /= k_.sum(); e0 = np.convolve(np.r_[e0[-12:], e0, e0[:12]], k_, 'valid'); e1 = 62 - 3 * np.maximum(0, -sn)
R0 = np.zeros((M, A)); D = np.zeros((M, A, 3))
for i, q in enumerate(s):
    el = np.radians(e0 + (e1 - e0) * q); D[i] = np.c_[np.cos(phi) * np.cos(el), np.sin(phi) * np.cos(el), np.sin(el)]
    for j in range(A):
        for b in tr:
            h = b.ray_cast(Vector(Q + D[i, j] * .5), Vector(-D[i, j]), .5)
            if h[0] and h[0].z < 1.075 and not (b is BV and h[0].z > 1.05): R0[i, j] = max(R0[i, j], .5 - h[3])
        d_ = D[i, j]; hz = math.hypot(d_[0], d_[1]); r_ = .092 / hz; R0[i, j] = max(R0[i, j], r_) if Q[2] + r_ * d_[2] > 1.03 else R0[i, j]
R1 = R0.copy(); Rh = R0.copy()
for _ in range(20): Rh = np.maximum((np.roll(Rh, 1, 1) + np.roll(Rh, -1, 1) + 2 * Rh) / 4, R0)
for _ in range(6): Rh = (np.roll(Rh, 1, 1) + np.roll(Rh, -1, 1) + 2 * Rh) / 4      # what carries the hem
for _ in range(60):                                        # cloth spans the hollows, it never sinks below what carries it
    m_ = (np.roll(R1, 1, 1) + np.roll(R1, -1, 1) + np.r_[R1[:1], R1[:-1]] + np.r_[R1[1:], R1[-1:]]) / 4; R1 = np.maximum(m_, R0)
for _ in range(14): R1 = (np.roll(R1, 1, 1) + np.roll(R1, -1, 1) + 2 * R1) / 4
S_, PH = np.meshgrid(s, phi, indexing='ij'); R1 = R1 + (Rh - R1) * ss(.22, .02, S_); sd_ = 1 - .55 * np.abs(np.cos(PH)) ** 2; am1, am2 = (.75 + .25 * np.sin(PH + .6)) * sd_, (.72 + .28 * np.sin(PH * 2 + 2.2)) * sd_; fold = .0135 * am1 * np.exp(-((S_ - .30) / .085) ** 2) + .0125 * am2 * np.exp(-((S_ - .60) / .085) ** 2) + .0016 * np.sin(2 * math.pi * (5.2 * S_ + .30 * np.sin(PH + 1) + .12 * np.sin(5 * PH))) * ss(.08, .2, S_) * ss(.95, .8, S_)
hem_ = .0050 * sd_ ** 2 * np.exp(-((S_ - .075) / .035) ** 2); R2 = R1 + .0090 * sd_ * ss(0, .06, S_) + fold + hem_ + .012 * ss(.70, .95, S_)
R2[0] = R1[0] + .0025; Pc = Q + D * R2[..., None]; nk = J['neck01'][0]; roll = []
for q in np.linspace(0, 1, 9)[1:]: r_ = Pc[-1] - [0, nk[1] - .01, 0]; r_[:, 2] = 0; rl = np.linalg.norm(r_, axis=1)[:, None]; roll.append(Pc[-1] - r_ / rl * (.034 * math.sin(q * 1.9)) + np.array([0, 0, .011 * math.sin(q * math.pi * 1.35)]))
inn = Q + D[:2] * (R1[:2] + np.array([.0005, .0008])[:, None])[..., None]; tk = Q + D[8:9] * (np.minimum(R1[8], R2[8]) - .0035)[None, :, None]; rows = np.concatenate([tk, inn[1:2], inn[:1], Pc, np.array(roll)]); vv, f = grid(rows); fix(obj('Collar', vv, f, 'cloth'))
for o in B_.objects + Bm.objects: bpy.data.objects.remove(o)
# ---------------------------------------------------------------- hair at the back, over the collar
U, V_ = 150, 90; u = np.linspace(-1, 1, U); au = np.abs(u); th = np.radians(180 + u * 80); v = np.linspace(0, 1, V_); zt = np.full(U, 1.185) - .012 * (1 - au); zb = .992 + .100 * au ** 2.4 - .034 * saw(u, 6, 8) * (1 - .6 * au ** 3); ct = [o for o in bpy.data.objects if o.name == 'Collar'][0]; CB = BVHTree.FromPolygons([x.co[:] for x in ct.data.vertices], [p.vertices[:] for p in ct.data.polygons]); FR = np.zeros((V_, U, 3))
for i, q in enumerate(v):
    z = zt + (zb - zt) * q
    for j in range(U):
        d_ = np.array([math.sin(th[j]), -math.cos(th[j]), 0]); c = np.array([0, C[1], z[j]]); r_ = np.interp(z[j], [1.05, 1.10, 1.14, 1.19], [.128, .124, .116, .104]); h1 = BV.ray_cast(Vector(c + d_ * .4), Vector(-d_), .4); r_ = max(r_, .4 - h1[3] + .010) if h1[0] and z[j] > 1.08 else r_; am = math.atan2(d_[1], d_[0]); r_ = min(r_, .100 / (abs(math.cos(am) / 1.0) ** 2 + abs(math.sin(am) * .100 / .106) ** 2) ** .5) if z[j] > 1.125 else r_; p1 = c + d_ * r_
        x_ = -u[j] * np.interp(z[j], [.95, 1.0, 1.06, 1.10], [.080, .088, .094, .100]); h2 = CB.ray_cast(Vector((x_, .5, z[j])), Vector((0, -1, 0))); p2 = np.array([x_, (h2[0].y if h2[0] else .05) + np.interp(q, [.45, .85, 1], [.019, .010, .0035]), z[j]]); p2[1] = max(p2[1], (.062 if z[j] > 1.03 else .05) - .07 * abs(u[j]) ** 3); w_ = ss(1.130, 1.075, z[j]); FR[i, j] = p1 * (1 - w_) + p2 * w_
for _ in range(14): FR[1:-1, 1:-1] = (FR[:-2, 1:-1] + FR[2:, 1:-1] + FR[1:-1, :-2] + FR[1:-1, 2:]) / 4
gx = np.gradient(FR, axis=1); gy = np.gradient(FR, axis=0); N = np.cross(gx, gy); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; N *= np.sign((N * [0, 1, 0]).sum(2).mean()); vv_, uu = np.meshgrid(v, u, indexing='ij'); rel = .0085 * (hairs(uu, vv_, 11, 4) - .6) * ss(0, .2, vv_) + .0032 * (hairs(uu, vv_, 27, 5) - .6) + .0012 * (hairs(uu, vv_, 63, 6) - .6); rel *= 1 - ss(.95, 1, vv_); th_ = np.interp(v, [0, .2, .8, 1], [.010, .015, .012, 0])[:, None] * (1 - au ** 6)[None]
rows = np.concatenate([FR + N * rel[..., None], (FR - N * (th_ + .001 * (vv_ < 1))[..., None])[:, ::-1]], 1); vv, f = grid(rows, cap0=True); fix(obj('Hair', vv, f, 'hair'))
print('HEAD', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/head.blend'))
