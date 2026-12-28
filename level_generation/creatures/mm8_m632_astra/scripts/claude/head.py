"""Face, eyes, brows, beard, moustache and the hair under the helmet: detailed surfaces. Method from the accepted mm6_dwa1_opus/scripts/head.py; the numbers are this dwarf's.
Worked in the head frame of body.py (metres, x his left, front -y); K() carries it into the bind pose of the rig (1.31 times, eyes at +-46 mm, 1109 mm high). Writes work/claude/head.blend.
work/claude/torso.npz (torso.py) holds mail shirt and yoke, on which the beard lies."""
exec(open(__file__.replace('head.py', 'helpers.py')).read())
rad = math.radians; un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def tree(o): return BVHTree.FromPolygons([x.co[:] for x in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
# ================================================================ face
me = body.data.copy(); o = bpy.data.objects.new('Skin', me); sc.collection.objects.link(o); o.vertex_groups.clear(); bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (f.calc_center_median().z > 1.030 and abs(f.calc_center_median().x) < .128 and (f.calc_center_median().z > 1.105 or math.hypot(f.calc_center_median().x, f.calc_center_median().y - .012) < .093))], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
for q in bm.verts: q.co = Vector(fi(np.array(q.co)))
bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 2; bpy.ops.object.modifier_apply(modifier='s'); me = o.data; me.materials.clear(); me.materials.append(mat('skin'))
for p in me.polygons: p.use_smooth = True; p.material_index = 0
v = np.array([p.co[:] for p in me.vertices]); x, y, z = v.T; ax = np.abs(x); fr = ss(-.075, -.105, y); d = np.zeros((len(v), 3))
d[:, 1] -= .0050 * np.exp(-(ax / .0115) ** 2 - ((z - 1.154) / .013) ** 2) * fr                    # a straight, broad bridge under the brow
d[:, 1] -= .0060 * np.exp(-(ax / .0145) ** 2 - ((z - 1.1135) / .0090) ** 2) * ss(-.060, -.085, y); d[:, 0] += np.sign(x) * .0030 * np.exp(-((ax - .010) / .008) ** 2 - ((z - 1.126) / .011) ** 2) * fr; wing = np.exp(-((ax - .0150) / .0090) ** 2 - ((z - 1.1205) / .0088) ** 2) * fr; d[:, 0] += np.sign(x) * .0062 * wing; d[:, 1] -= .0034 * wing      # bulb and broad wings
d[:, 1] -= .0092 * np.exp(-((ax - .047) / .017) ** 2 - ((z - 1.128) / .0145) ** 2) * fr           # full cheeks under the eyes
nl = ax - (.0255 + .60 * (1.128 - z)); d[:, 1] += .0042 * np.exp(-(nl / .0036) ** 2) * ss(1.136, 1.127, z) * ss(1.098, 1.106, z) * fr      # fold from the wing of the nose to the moustache
d[:, 1] -= .0024 * np.exp(-((ax - .031) / .016) ** 2 - ((z - 1.1425 + .10 * (ax - .03)) / .0033) ** 2) * fr      # bags
d[:, 1] -= .0044 * np.exp(-(ax / .0100) ** 2 - ((z - 1.1700) / .0075) ** 2) * fr; d[:, 1] += .0036 * np.exp(-(ax / .0125) ** 2 - ((z - 1.1585) / .0028) ** 2) * fr      # the frown: a fold pressed down over the root of the nose, a crease under it
d[:, 1] += .0036 * np.exp(-((ax - .0065 - .10 * (z - 1.172)) / .0022) ** 2 - ((z - 1.180) / .0100) ** 2) * fr         # two upright lines between the brows
br_ = lambda a: 1.1650 + .40 * (a - .010) - 8. * np.maximum(0, a - .036) ** 2                      # line of the brow
d[:, 1] -= .0052 * np.exp(-((z - br_(ax)) / .0085) ** 2) * ss(.004, .014, ax) * ss(.062, .046, ax) * fr      # brow bone, the eye lies deep under it
for zq in (1.1905, 1.1985): d[:, 1] += .0012 * np.exp(-((z - zq + .10 * (ax - .02) * np.sign(ax - .02)) / .0014) ** 2) * ss(.055, .035, ax) * fr      # lines on the forehead
d[:, 1] -= .0022 * np.exp(-(ax / .017) ** 2 - ((z - 1.0880) / .0045) ** 2) * ss(-.080, -.100, y)      # a full, pushed out lower lip
d[:, 1] += np.where(y > -.02, (y + .02) * -.16, 0)          # the skull stays inside the helmet
HC = np.array([0, -.032, 0]); HA, HD = .1165, .1240; tilt = lambda y: 1.2330 + 0 * y            # lower edge of the helmet: high in front, low at the back
k_ = ss(0, .022, z - (fi(np.c_[0 * y, y * 0, tilt(fw(v)[:, 1])])[:, 2] - .004)); d[:, 0] -= x * .13 * k_; d[:, 1] -= (y + .055) * .13 * k_; d[:, 2] -= .014 * k_ * ss(1.20, 1.25, z)
ear = ss(.066, .078, ax) * ss(-.075, -.055, y) * ss(1.09, 1.105, z) * ss(1.205, 1.19, z); d[:, 0] += np.sign(x) * ear * (.006 + .16 * (ax - .070)); d[:, 1] += ear * .14 * (y + .030); d[:, 2] += ear * .14 * (z - 1.145)      # large ears, clear of beard and hair
v2 = v + d; ed_ = np.array(me.edge_keys); dg = np.maximum(np.bincount(ed_.ravel(), minlength=len(v)), 1)[:, None]; nw = (np.exp(-(ax / .026) ** 4 - ((z - 1.1205) / .0135) ** 4) * fr)[:, None]
for _ in range(22): a_ = np.zeros_like(v2); np.add.at(a_, ed_[:, 0], v2[ed_[:, 1]]); np.add.at(a_, ed_[:, 1], v2[ed_[:, 0]]); v2 = v2 + (a_ / dg - v2) * .6 * nw      # a round, fleshy nose without edges
me.vertices.foreach_set('co', v2.ravel()); me.update()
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
for q in bm.verts: q.co = Vector(fw(np.array(q.co)))
bm.to_mesh(me); bm.free(); me.update(); BS = tree(o)
for s, k in (('.L', 1), ('.R', -1)):
    vv, f, m_ = eyeball(k, [.0010, PUPIL, .0040, .0050, IRIS, .0076, .0092, .0108, .0124, .0138, .0147], 32); o = obj('Eye' + s, fw(vv), f, 'eye'); o.data.materials.append(mat('iris')); o.data.materials.append(mat('pupil')); o.data.polygons.foreach_set('material_index', m_)
def hairs(u, v, k, seed): g = np.random.default_rng(seed); p, q = g.uniform(0, 6.28, 2); return np.abs(np.sin(math.pi * (u * k / 2 + .55 * np.sin(5.2 * v + p + 2 * u) * v + .18 * np.sin(13 * v + q)))) ** .75
def saw(u, k, seed): g = np.random.default_rng(seed); x = (u + 1) / 2 * k; i = np.floor(x).astype(int); fr = x - i; h = g.uniform(.45, 1, k + 1); return h[np.clip(i, 0, k)] * (1 - np.abs(fr * 2 - 1))
def fronty(t, x, z): h = t.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))); return h[0].y if h[0] else 9.
# ================================================================ brows: heavy black strips, low at the nose, lying on the brow bone
for s, k in (('.L', 1), ('.R', -1)):
    q = np.linspace(0, 1, 60); a_ = .0068 + (.0585 - .0068) * q; pt = fw(np.c_[a_ * k, 0 * a_, br_(a_) + .0010]); w = np.interp(q, [0, .05, .14, .32, .60, .85, 1], [.0012, .0050, .0086, .0104, .0088, .0048, .0006]) * (1 + .16 * np.sin(q * 34 + 1) * ss(0, .1, q)); hgt = np.interp(q, [0, .06, .18, .5, .85, 1], [.0004, .0036, .0064, .0066, .0036, .0002]); an = np.linspace(0, 2 * math.pi, 48, endpoint=False); rows = []
    tz = np.gradient(pt[:, 2]) / np.abs(np.gradient(pt[:, 0]))
    for i in range(60):
        y_ = [min(fronty(BS, pt[i, 0] + e_, pt[i, 2] + w[i] * u_) for e_ in (0, .002, -.002)) for u_ in (-.7, 0, .7)]; y0 = float(np.mean(y_)); sl = (y_[2] - y_[0]) / (1.4 * w[i]); ca, sa = np.cos(an), np.sin(an); st = 1 + .20 * np.sin(8 * an - 26 * q[i]) + .13 * np.sin(17 * an - 40 * q[i]); rows.append(np.c_[pt[i, 0] - k * tz[i] * sa * w[i] * .55 + 0 * an, y0 + sl * sa * w[i] - np.where(ca > 0, ca ** .7 * hgt[i] * st, ca * .004 * -1 * -1), pt[i, 2] + sa * w[i] * (1 + .25 * (st - 1))])
    vv, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Brow' + s, vv, f, 'hair'))
# ================================================================ beard: one closed mass. Its back lies on jaw, throat, collar and chest, its side edges grow out of the jaw and run down over the leather; eight strand masses of different width; one uneven point
t_ = np.load(P / 'work/claude/torso.npz'); co_ = BVHTree.FromPolygons(((t_['v'] - [0, -.172, 1.109]) / 1.31 + [0, -.109, 1.205]).tolist(), t_['f'].tolist()); BC_ = np.array([0, -.052]); LK = np.array([-1, -.76, -.50, -.31, -.03, .19, .47, .73, 1.]); NM_ = len(LK) - 1; NCL = 26; U, V_ = NM_ * NCL + 1, 170; lk = np.minimum(np.arange(U) // NCL, NM_ - 1); fs_ = (np.arange(U) - lk * NCL) / NCL; u = LK[lk] + (LK[lk + 1] - LK[lk]) * fs_; v = np.linspace(0, 1, V_); au = np.abs(u); th = np.radians(u * 82)
def hit(th, z, off=0.0):
    d = np.array([math.sin(th), -math.cos(th), 0]); c = np.array([0, BC_[1], z]); h = BS.ray_cast(Vector(c + d * .3), Vector(-d), .3); return c + d * (.3 - h[3] + off) if h[0] else c + d * (.085 + off)
# what lies behind the beard, seen from the front: a height field over x and z
GX, GZ = np.arange(-.120, .1201, .004), np.arange(.836, 1.2401, .004); _q = np.array([(x_, z_) for z_ in GZ for x_ in GX]); SF = np.minimum([fronty(BS, *q_) for q_ in _q], [fronty(co_, *q_) for q_ in _q]).reshape(len(GZ), len(GX)); SF = np.where((SF > -.030) & (np.abs(GX) < .062)[None] & (GZ > 1.07)[:, None], np.nan, np.where(SF > .02, -.030, SF))
for i in range(len(GX)): bad = np.isnan(SF[:, i]); SF[bad, i] = np.interp(GZ[bad], GZ[~bad], SF[~bad, i])      # the open throat under the chin
for _ in range(3): SF[1:-1, 1:-1] = np.minimum(SF[1:-1, 1:-1], (SF[:-2, 1:-1] + SF[2:, 1:-1] + SF[1:-1, :-2] + SF[1:-1, 2:]) / 4)      # hollows are bridged, bumps stay
def behind(x, z): fx, fz = np.clip((x - GX[0]) / .004, 0, len(GX) - 1.001), np.clip((z - GZ[0]) / .004, 0, len(GZ) - 1.001); i, j = np.floor(fx).astype(int), np.floor(fz).astype(int); a_, b_ = fx - i, fz - j; return (SF[j, i] * (1 - a_) + SF[j, i + 1] * a_) * (1 - b_) + (SF[j + 1, i] * (1 - a_) + SF[j + 1, i + 1] * a_) * b_
zt = np.interp(au, [0, .14, .26, .40, .54, .68, .80, .90, 1], [1.1175, 1.1190, 1.1275, 1.1440, 1.158, 1.172, 1.196, 1.238, 1.244]); E = np.array([hit(t, z_, .0005) for t, z_ in zip(th, zt)])
env = lambda q: .852 + .150 * np.abs(q - .03) ** 1.30; SG = np.random.default_rng(11).uniform(.005, .014, NM_); zb = env(u) + SG[lk] * (np.abs(fs_ - np.array([.55, .4, .6, .45, .5, .6, .42, .5])[lk]) * 2) ** 1.3 * (1 - .4 * au) + .004 * (1 - saw(u, 21, 8))
wz = lambda z: np.interp(z, [.848, .878, .912, .944, .977, 1.028, 1.08, 1.12, 1.16, 1.20, 1.24], [.014, .030, .048, .064, .079, .094, .098, .097, .094, .091, .088]); yz = lambda z: np.interp(z, [.852, .893, .969, 1.045, 1.09, 1.12, 1.15], [-.170, -.180, -.189, -.186, -.176, -.166, -.152])
_zs = np.arange(.836, 1.2441, .002); _xs = wz(_zs) * np.interp(_zs, [.88, .98, 1.08, 1.11, 1.15, 1.22], [.86, .88, .88, .80, .82, .95]); _ok = (_zs < 1.072) | (_zs > 1.112); _ys = np.interp(_zs, _zs[_ok], np.where(_zs > 1.09, np.interp(_zs, [1.10, 1.13, 1.17, 1.22], [-.074, -.068, -.057, -.062]), behind(_xs, _zs) - .003)[_ok]); _k = np.exp(-.5 * (np.arange(-14, 15) / 5) ** 2); _k /= _k.sum(); _ys = np.convolve(np.pad(_ys, 14, 'reflect', reflect_type='odd'), _k, 'valid')      # from the jaw over the rim of the collar without a step
def skx(y_, z_): h = BS.ray_cast(Vector((.3, float(y_), float(z_))), Vector((-1, 0, 0)), .25)[0]; return h.x if h else 0.
_sx = np.array([max(skx(a_, b_), skx(a_ - .004, b_)) for a_, b_ in zip(_ys, _zs)]); _t = ss(1.095, 1.118, _zs); _xs = _xs * (1 - _t) + np.maximum(_sx + .0022, .078) * _t; _xs = np.convolve(np.pad(_xs, 14, 'reflect', reflect_type='odd'), _k, 'valid')      # from the ear to the jaw the edge lies on the skin, not in it
def side(z): return np.interp(z, _zs, _xs), np.interp(z, _zs, _ys)
FR = np.zeros((V_, U, 3)); LAY = np.array([-.0035, .0020, -.0030, .0045, -.0010, .0035, -.0025, .0010])[lk]
for i, q in enumerate(v):
    uw = np.clip(u + .036 * math.sin(4.6 * q + .4) * q * (1 - au ** 4) + .018 * np.sin(9 * q + 4 * u) * q * (1 - au ** 4), -1, 1); z = zt + (zb - zt) * q; ta = np.abs(uw) * math.pi / 2; xs, ys = side(z); w_ = wz(z); xf = np.sign(uw) * np.where(np.abs(uw) < .80, w_ * np.sin(ta / .80 * .97) ** .96, 0); k_ = ss(.80, 1.0, np.abs(uw)); xf = np.sign(uw) * np.where(np.abs(uw) < .80, w_ * np.sin(np.minimum(ta / .80, math.pi / 2)) ** .96, w_ + (xs - w_) * k_); yf = ys + (yz(z) - ys) * np.cos(ta) ** .74
    Fp = np.c_[xf, yf, z]; on = np.array([hit(t, max(z_, 1.075), .004 + .034 * ss(0, .27, q) * (1 - .65 * abs(t / rad(82)) ** 3)) for t, z_ in zip(th, z)]) if q < .34 else Fp; on[:, 2] = z; w = ss(0, .30, q); FR[i] = on * (1 - w) + Fp * w; FR[i] = FR[i] * (1 - ss(.03, 0, q)) + E * ss(.03, 0, q)
for _ in range(30): FR[4:-20, 1:-1] += .5 * ss(4, 14, np.arange(4, V_ - 20))[:, None, None] * ss(0, .05, 1 - au[1:-1])[None, :, None] * ((FR[3:-21, 1:-1] + FR[5:-19, 1:-1] + FR[4:-20, :-2] + FR[4:-20, 2:]) / 4 - FR[4:-20, 1:-1])
gx = np.gradient(FR, axis=1); gy = np.gradient(FR, axis=0); N = np.cross(gx, gy); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; N *= np.sign((N * [0, -1, 0]).sum(2).mean())
for _ in range(6): N[:, 1:-1] = (N[:, :-2] + N[:, 2:] + 2 * N[:, 1:-1]) / 4
N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; vv_, uu = np.meshgrid(v, u, indexing='ij'); big = np.sin(math.pi * fs_ ** np.array([.80, 1.2, .85, 1.0, 1.25, .8, 1.1, 1.2])[lk]) ** .62
rel = (np.array([.0120, .0165, .0110, .0190, .0135, .0170, .0125, .0140])[lk][None] * (big - .62)[None] * ss(.06, .40, vv_) + LAY[None] * ss(.10, .40, vv_) + .0055 * (hairs(uu, vv_, 16, 1) - .6) * ss(.05, .22, vv_) + .0036 * (hairs(uu, vv_, 34, 2) - .6) * ss(.04, .14, vv_) + .0016 * (hairs(uu, vv_, 71, 3) - .6) * ss(.02, .08, vv_)) * (1 - .55 * ss(.90, 1, vv_)) * (1 - .55 * au ** 6)[None]
F1 = FR + N * rel[..., None]; F1[..., 1] = np.minimum(F1[..., 1], np.where((F1[..., 2] < 1.078) & (au < .97)[None], behind(F1[..., 0], F1[..., 2]) - .004, 9))      # no strand sinks into the leather
for i_, j_ in zip(*np.nonzero((F1[..., 2] > 1.10) & (au > .80)[None])):      # nor does the cheek come through the strands beside the edge
    if i_ > 1: x_ = skx(F1[i_, j_, 1], F1[i_, j_, 2]) + .0022; F1[i_, j_, 0] = np.sign(u[j_]) * max(abs(F1[i_, j_, 0]), x_) if x_ > .01 else F1[i_, j_, 0]
xb = FR[..., 0] * (1 - .05 * ss(.85, 1, au))[None]; _c = ss(1.050, 1.085, FR[..., 2]); _l = np.minimum(np.abs(F1[:, :1, 0]), np.abs(F1[:, -1:, 0])) - .0015; xb = np.sign(xb) * (np.abs(xb) * (1 - _c) + np.minimum(np.abs(xb), _l) * _c)      # above the throat the back sheet runs inside its own edges, not beside the cheek
BKy = np.where(FR[..., 2] > 1.108, behind(xb, FR[..., 2]) + .006, behind(xb, FR[..., 2]) - np.interp(FR[..., 2], [.90, .95, 1.04, 1.085, 1.105], [.014, .0085, .0060, .0030, .0010])); BKy = np.maximum(np.minimum(BKy, np.minimum(FR[:, :1, 1], FR[:, -1:, 1]) + .001), F1[..., 1] + .003)      # never farther back than its own side edges
for _ in range(12): BKy[1:-1, 1:-1] = (BKy[:-2, 1:-1] + BKy[2:, 1:-1] + BKy[1:-1, :-2] + BKy[1:-1, 2:]) / 4
BK = np.stack([xb, np.maximum(BKy, F1[..., 1] + .002), FR[..., 2]], -1); tp = ss(.70, 1, vv_)[..., None] ** 1.3; BK = BK * (1 - tp) + F1 * tp; BK[-1] = F1[-1]
rows = np.concatenate([F1, BK[:, ::-1]], 1); vv, f = grid(rows, cap0=True); o = fix(obj('Beard', vv, f, 'hair')); o['front'] = U; o['lock'] = NCL; o['masses'] = NM_; BB = tree(o); print('BEARD thickness mm at the middle', [round(float(BK[i, U // 2, 1] - F1[i, U // 2, 1]) * 1000) for i in range(0, V_, 24)], 'widest side', round(float(np.abs(F1[..., 0]).max()), 3))
# ================================================================ moustache: broad, flat, from the nose over the lip; both ends sink into the beard and leave the mouth free
def under_(x, z): return min(fronty(BS, x, z), fronty(BB, x, z))
for s, k in (('.L', 1), ('.R', -1)):
    pts = np.array([[-.0025, 1.1525, .0040], [.0120, 1.1515, .0080], [.0245, 1.1465, .0090], [.0360, 1.1385, .0080], [.0465, 1.1280, .0058], [.0555, 1.1160, .0025], [.0630, 1.1040, -.0020], [.0690, 1.0930, -.0080], [.0740, 1.0840, -.0160]])
    if k < 0: pts = pts * [1.02, 1, 1] + np.outer(np.linspace(0, 1, 9) ** 2, (.0, .010, 0))
    q = np.linspace(0, 1, 80); c2 = spline(pts, 80); g_ = lambda x, z: np.mean([under_(k * (x + a_), z + b_) for a_, b_ in ((0, 0), (.005, 0), (-.005, 0), (0, .005), (0, -.005))]); y0 = np.array([g_(x, z) for x, z in c2[:, :2]])
    for _ in range(25): y0[1:-1] = (y0[:-2] + 2 * y0[1:-1] + y0[2:]) / 4
    ny = np.array([[(under_(k * (x + .009), z) - under_(k * max(x - .009, .0005), z)) / .018, -1, (under_(k * x, z + .008) - under_(k * x, z - .008)) / .016] for x, z in c2[:, :2]]); ny[:, 0] = np.clip(ny[:, 0], -.2, 1.1); ny[:, 2] = np.clip(ny[:, 2], -.7, .7)
    for _ in range(60): ny[1:-1] = (ny[:-2] + 2 * ny[1:-1] + ny[2:]) / 4
    ny /= np.linalg.norm(ny, axis=1)[:, None]; ny[:, 0] *= k; c = np.c_[c2[:, 0] * k, y0, c2[:, 1]] + ny * c2[:, 2:3]; t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = ny - t * (ny * t).sum(1)[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None]; b = np.cross(t, nn)
    w = np.interp(q, [0, .10, .28, .50, .72, .88, 1], [.0070, .0112, .0150, .0180, .0185, .0150, .0060]); wn = np.interp(q, [0, .12, .35, .6, .85, 1], [.0070, .0088, .0095, .0085, .0060, .0040]); an = np.linspace(0, 2 * math.pi, 56, endpoint=False); ca_, sa_ = np.cos(an), np.sin(an); sec = np.sign(ca_) * np.abs(ca_) ** .7 * np.where(ca_ < 0, .6, 1); rows = []
    for i in range(80): st = 1 + .16 * np.sin(9 * an + 9 * q[i]) + .09 * np.sin(19 * an - 11 * q[i]); rows.append(c[i] + np.outer(sec * wn[i] * st, nn[i]) + np.outer(sa_ * w[i] * (1 + .35 * (st - 1)), b[i]))
    vv, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Moustache' + s, vv, f, 'hair'))
# ================================================================ hair: drawn back from the ears to the nape, three brass rings, tail over the collar
# the hair of the skull: a thick closed shell from under the helmet, ear to ear behind, over the nape, drawn together at the first ring
UH, VH = 150, 90; ah = np.linspace(-1, 1, UH); qh = np.linspace(0, 1, VH); KNT = np.array([0, .086, 1.160]); H1 = np.zeros((VH, UH, 3)); aa = np.abs(ah)
for j, a_ in enumerate(ah):
    be = a_ * rad(100); sb, cb = math.sin(be), math.cos(be); w_ = abs(a_); cc = max(cb, -.2); S0_ = np.array([.1010 * sb, -.012 + .078 * cc, 1.244]); S1_ = np.array([.1020 * sb, -.010 + .081 * cc, 1.212 - .006 * w_]); S2_ = np.array([.0920 * sb * (1 - .08 * w_), .004 + .081 * max(cb, 0), 1.190 - .012 * w_ ** 2]); S3_ = np.array([.0560 * sb, .046 + .046 * cb, 1.176 - .014 * w_ ** 2]); S4_ = KNT + np.array([.0230 * sb, -.004 + .006 * cb, .013 * math.cos(a_ * math.pi)]); H1[:, j] = spline([S0_, S1_, S2_, S3_, S4_], VH)
gx = np.gradient(H1, axis=1); gy = np.gradient(H1, axis=0); N = np.cross(gx, gy); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; N *= np.sign((N * (H1 - [0, 0, 1.20])).sum(2).mean()); QQ, AA = np.meshgrid(qh, ah, indexing='ij'); ha = lambda k, sd: hairs(AA * .97, QQ, k, sd)
rh = (.0100 * (np.abs(np.sin(math.pi * (AA * 4.5 + .35 * np.sin(4 * QQ + 1)))) ** .6 - .6) * ss(.0, .25, QQ) + .0052 * (ha(20, 14) - .6) + .0028 * (ha(46, 15) - .6)) * (1 - .55 * ss(.75, 1, QQ)); tkh = (.024 * np.sin(math.pi * np.clip(1.08 - np.abs(AA), 0, .5)) + .002) * (1 - .7 * ss(.6, 1, QQ)); O1 = H1 + N * rh[..., None]; I1 = H1 - N * tkh[..., None]
vv, f = grid(np.concatenate([O1, I1[:, ::-1]], 1), cap0=False, cap1=True); outward(fix(obj('HairCap', vv, f, 'hair')), (0, .02, 1.20))['front'] = UH
print('HEAD', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/claude/head.blend'))
