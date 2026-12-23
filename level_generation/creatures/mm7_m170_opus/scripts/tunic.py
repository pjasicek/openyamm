"""Step 1b: the heavy loose blouse of the sprite and the collar that lies on it. The body part is cut from the suit, eased out and draped: a cowl of broad
swags that hang from both shoulders, cloth bloused over the rope belt all round. The sleeves are lofted round the bent arm: gathered in deep folds at the
elbow, wide at the hem, one clean hem curve. Writes work/drape_tunic.blend (Tunic, Sleeve.L, Sleeve.R; the sleeves start on the tunic's own arm rings) and
work/collar.npz (the surface of the collar; the cloth under it is pressed flat)."""
exec(open(__file__.replace('tunic.py', 'helpers.py')).read())
with bpy.data.libraries.load(str(P / 'work/suit.blend')) as (a, b): b.objects = ['Suit']
o = b.objects[0]; sc.collection.objects.link(o); me = o.data; bm = bmesh.new(); bm.from_mesh(me)
def cut(point, normal, where=lambda c: True):
    n = Vector(normal).normalized(); point = Vector(point); g = {f for f in bm.faces if where(f.calc_center_median())}; fs = list(g)
    for f in fs: g.update(f.verts); g.update(f.edges)
    bmesh.ops.bisect_plane(bm, geom=list(g), dist=1e-5, plane_co=point, plane_no=n); bmesh.ops.delete(bm, geom=[f for f in bm.faces if where(f.calc_center_median()) and (f.calc_center_median() - point).dot(n) > 0], context='FACES')
ARM = {}; T0 = .46
for s, k in (('L', 1), ('R', -1)):
    a, e, w = (J[x + '.' + s][0] for x in ('upperarm01', 'lowerarm01', 'wrist')); d = (e - a) / np.linalg.norm(e - a); p = a + (e - a) * T0; ARM[s] = (a, e, w, p, d); cut(p, d, lambda c, k=k: c.x * k > .24)
neck = J['neck01'][0]; cut((0, 0, BELT - .035), (0, 0, -1)); cut((0, neck[1], neck[2] - .012), (0, -.45, 1), lambda c: abs(c.x) < .2 and c.z > 1.45); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002)
left = set(bm.faces); isl = []
while left:
    st = [left.pop()]; c = []
    while st:
        f = st.pop(); c.append(f)
        for e in f.edges:
            for q in e.link_faces:
                if q in left: left.discard(q); st.append(q)
    isl.append(c)
isl.sort(key=len); [bmesh.ops.delete(bm, geom=c, context='FACES') for c in isl[:-1]]; bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 2; bpy.ops.object.modifier_apply(modifier='s')
def arr(what): q = np.empty(len(me.vertices) * 3); me.vertices.foreach_get(what, q); return q.reshape(-1, 3)
def setv(v): me.vertices.foreach_set('co', v.ravel()); me.update()
v = arr('co'); n = arr('normal'); E = np.array(me.edge_keys); ec = {}
for p in me.polygons:
    for k in p.edge_keys: ec[k] = ec.get(k, 0) + 1
be = np.array([k for k, c in ec.items() if c == 1]); bnd = np.zeros(len(v), bool); bnd[be.ravel()] = True; deg = np.maximum(np.bincount(E.ravel(), minlength=len(v)), 1)[:, None]
def lap(v): m = np.zeros_like(v); [np.add.at(m[:, c], E[:, i], v[E[:, 1 - i], c]) for i in (0, 1) for c in range(3)]; return m / deg - v
print('tunic base', len(v), 'normals out', bool((n * (v - v.mean(0))).sum() > 0))
# ---- ease: snug on the shoulders and under the belt, full over chest and back
z = v[:, 2]; ease = .012 + .016 * ss(1.50, 1.36, z) * ss(BELT, BELT + .05, z) + .006 * (np.abs(v[:, 0]) > .24); v = v + n * ease[:, None]; pin = ss(BELT + .03, BELT - .01, z)
def relax(v, k, hold=None):                                # the arm rings move too, but stay in their plane
    d = lap(v) * np.reshape(k, (-1, 1)); d[bnd & (AR < 0)] = 0
    for i, s in enumerate('LR'): q = AR == i; d[q] -= np.outer(d[q] @ ARM[s][4], ARM[s][4])
    if hold is not None: d[hold] = 0
    return v + d
AR = np.full(len(v), -1)
for i, s in enumerate('LR'): AR[bnd & (np.linalg.norm(v - ARM[s][3], axis=1) < .16) & (np.abs(v[:, 0]) > .22) & (np.abs((v - ARM[s][3]) @ ARM[s][4]) < .02)] = i
for it in range(120): v = relax(v, .5 * (1 - pin))
setv(v); n = arr('normal'); base = v.copy(); BB = BVHTree.FromPolygons(v.tolist(), [p.vertices[:] for p in me.polygons])
# ---- collar on the smooth cloth: round, small, a little raised; walked outwards from the throat
N = 30; A = N * 14; M = 56; az = np.linspace(0, 2 * math.pi, A, endpoint=False); D = np.c_[np.sin(az), -np.cos(az), 0 * az]; c0 = np.array([0, -.028, 0]); fr = (1 + np.cos(az)) / 2; zr = 1.622 - .054 * fr; r = np.array([.25 - (BV.ray_cast(Vector(c0 + d * .25 + [0, 0, q]), Vector(-d))[3] or .19) for d, q in zip(D, zr)]); F = np.fft.rfft(r); F[5:] = 0; r = np.fft.irfft(F, A) + .0045
ring = c0 + D * r[:, None] + np.c_[0 * az, 0 * az, zr]; am = np.minimum(az, 2 * math.pi - az); wd = np.interp(am, [0, .5, 1.1, 1.6, 2.3, math.pi], [.170, .164, .150, .138, .112, .098]); F = np.fft.rfft(wd); F[6:] = 0; wd = np.fft.irfft(F, A); rows = np.zeros((M, A, 3)); rows[0] = ring
for i in range(A):
    g = D[i] * .80 + [0, 0, -.45]; p = ring[i].copy(); ds = wd[i] / (M - 1)
    for m in range(1, M):
        h = BB.find_nearest(Vector(p)); q, nn = np.array(h[0]), np.array(h[1]); k = min(1, m / 12); t = g - nn * (g @ nn) * k; t /= np.linalg.norm(t); p = p + t * ds; h = BB.find_nearest(Vector(p)); q, nn = np.array(h[0]), np.array(h[1]); hh = (p - q) @ nn; want = .010 + .010 * (1 - m / M); p = p + nn * ((want - hh) * min(1, m / 10) * .6 if hh > want else max(0, want - hh)); rows[m, i] = p
mir = lambda a: a[:, (-np.arange(A)) % A] * [-1, 1, 1]; rows = (rows + mir(rows)) / 2
def lowpass(x, k): F = np.fft.rfft(x, axis=1); F[:, k:] = 0; return np.fft.irfft(F, A, axis=1)
rows = lowpass(rows, 8)
def cnormal(rows): du = np.roll(rows, -1, 1) - np.roll(rows, 1, 1); n_ = np.cross(np.gradient(rows, axis=0), du); n_ /= np.linalg.norm(n_, axis=2)[..., None]; return n_ * np.sign((n_[M // 2] * (D + [0, 0, .6])).sum())
for it in range(16):
    rows[1:-1] = (rows[:-2] + 2 * rows[1:-1] + rows[2:]) / 4; nr = cnormal(rows); need = np.zeros((M, A))
    for m in range(6, M):
        for i in range(0, A, 3): h = BB.find_nearest(Vector(rows[m, i])); d = (rows[m, i] - np.array(h[0])) @ np.array(h[1]); need[m, i:i + 3] = (.010 - d) * (1 if d < .010 else float(ss(.25, .6, m / M)))
    rows = lowpass(rows + nr * need[..., None] * 1.0, 8)
nr = cnormal(rows); np.savez(P / 'work/collar.npz', rows=rows, n=nr, ring=ring, az=az); print('collar edge: front', rows[-1, 0].round(3), 'side', rows[-1, A // 4].round(3), 'back', rows[-1, A // 2].round(3))
# ---- folds of the body part
x, y, z = v.T; ax = np.abs(x); ns = noise(x * 9, z * 9, 4); n2 = noise(x * 5 + 2, z * 4, 9); h = np.zeros(len(v)); dz = np.zeros(len(v)); front = ss(.30, -.30, n[:, 1]); back = ss(-.25, .35, n[:, 1])
def lip(t, top=.68): t = np.clip(t, 0, 1); return ss(0, top, t) * (1 - ss(top, 1, t))           # swells slowly, tucks in quickly below
XS, ZS = .238, 1.560; a = np.clip(1 - (ax / XS) ** 1.55, 1e-3, 1); Dp = (ZS - z) / a + .035 * x + .010 * ns + .012 * np.sin(x * 11 + 1) * (z < 1.40)      # depth of the swag through this point, measured at the breastbone
# (start, width, height, slant, from x, to x, lip): no two alike
SW = [(.112, .066, .021, .10, -9, 9, .62), (.176, .046, .015, -.34, -.150, .035, .70), (.214, .112, .034, .16, -.200, .085, .60), (.318, .052, .013, .55, -.030, .190, .72), (.352, .088, .022, -.18, -.120, .150, .66)]
for i, (b0, wd_, am, sl, x0, x1, tp) in enumerate(SW):
    t = (Dp + sl * x - b0) / (wd_ * (1 + .22 * np.sin(6 * x + 1.7 * i))); q = lip(t, tp) * ((t > 0) & (t < 1)); w = am * ss(.02, .40, a) * front * ss(x0 - .045, x0 + .045, x) * ss(x1 + .045, x1 - .045, x); h += w * q; dz -= .45 * w * q
t = (1.50 - z + 1.0 * x * x + .05 * x + .006 * ns) / .092; h += .012 * lip(t % 1, .6) * back * ss(1.17, 1.22, z) * ss(1.50, 1.42, z) * ss(.24, .16, ax)
for s, k in (('L', 1), ('R', -1)):                         # pulled folds out of the armpits, down the sides
    c = np.array([k * .205, 1.375]); u = np.arctan2((x - c[0]) * -k, -(z - c[1])); rr = np.hypot(x - c[0], z - c[1]); h += .013 * np.abs(np.cos((u + .25 * n2) * 3.4 + .5 * k)) ** 3 * ss(.02, .06, rr) * ss(.24, .10, rr) * (u > -.2) * (u < 1.5) * (.35 + .65 * ss(.02, .12, ax))
th = np.arctan2(y + .01, x); gath = .5 + .5 * np.cos(8 * th + 1.9 * np.sin(2 * th + .7) + 1.2 * n2); fine = .5 + .5 * np.cos(23 * th + 2.2 * np.sin(3 * th) + 2 * ns); body_ = ss(1.36, 1.30, z)
zo = z + DB; B0 = 1.095; puff = ss(B0 + .000, B0 + .066, zo) ** .8 * ss(1.36, 1.165, zo); h += body_ * puff * (.030 + .016 * gath); dz -= body_ * ss(B0 + .010, B0 + .055, zo) * ss(1.32, 1.15, zo) * (.016 + .014 * gath)
h += body_ * (.0085 * (fine - .5) * ss(1.19, 1.12, zo) * ss(B0 - .02, B0 + .012, zo) + .016 * (gath - .5) * ss(1.34, 1.20, zo) * ss(B0, 1.13, zo)); h += .0016 * noise(x * 40, z * 26 + 8 * y, 21, 6) * ss(1.09, 1.12, z)
edge_ = ss(0, .05, np.minimum(np.linalg.norm(v - ARM['L'][3], axis=1), np.linalg.norm(v - ARM['R'][3], axis=1)) - .07); v = v + n * (h * edge_)[:, None] + np.outer(dz * edge_, (0, 0, 1))
for it in range(4): v = relax(v, .35)
CB = BVHTree.FromPolygons(rows.reshape(-1, 3).tolist(), [(m * A + i, m * A + (i + 1) % A, (m + 1) * A + (i + 1) % A, (m + 1) * A + i) for m in range(M - 1) for i in range(A)]); E_ = rows[-1]; press = np.zeros(len(v)); PN = np.zeros_like(v); Rf = nr.reshape(-1, 3)
from mathutils.kdtree import KDTree
kd = KDTree(A * M); [kd.insert(q, i) for i, q in enumerate(rows.reshape(-1, 3).tolist())]; kd.balance()
for i in np.nonzero((v[:, 2] > 1.33) & (np.abs(v[:, 0]) < .30))[0]:
    h_ = CB.find_nearest(Vector(v[i]), .08)
    if h_[0] is None: continue
    q = np.array(h_[0]); m, j = divmod(kd.find(q)[1], A); nn = nr[m, j]; d = (v[i] - q) @ nn; side = np.linalg.norm((v[i] - q) - nn * d); k = ss(.016, .001, side); press[i] = max(0, d + .0065) * k; PN[i] = nn
v = v - PN * press[:, None]; print('pressed under the collar', int((press > 0).sum()), 'most mm', round(press.max() * 1000, 1))
for _ in range(2): v = relax(v, .3, press > 0)
def clear(P_, gap):
    for i, p in enumerate(P_):
        q = BV.find_nearest(Vector(p)); dd = (p - np.array(q[0])) @ np.array(q[1])
        if dd < gap and np.linalg.norm(p - np.array(q[0])) < .05: P_[i] = p + np.array(q[1]) * (gap - dd)
    return P_
v = clear(v, .008); setv(v); o.name = 'Tunic'; o.data.materials.clear(); o.data.materials.append(mat('robe')); o.vertex_groups.clear()
for p in me.polygons: p.use_smooth = True
# ---- sleeves
nb = {}
for a_, b_ in be: nb.setdefault(a_, []).append(b_); nb.setdefault(b_, []).append(a_)
S, RW = 112, 100
for s, k in (('L', 1), ('R', -1)):
    a, e, w, p0, d0 = ARM[s]; near = [i for i in nb if np.linalg.norm(v[i] - p0) < .16 and v[i, 0] * k > .2]; loop = [near[0]]; pv = -1
    while True:
        c = next((q for q in nb[loop[-1]] if q != pv), None); pv = loop[-1]
        if c is None or c == loop[0]: break
        loop.append(c)
    L = v[loop]; print('arm ring', s, len(loop), 'radius', np.linalg.norm(L - p0, axis=1).min().round(3), np.linalg.norm(L - p0, axis=1).max().round(3))
    Lf = np.linalg.norm(w - e); full = [p0 + (e - p0) * q for q in np.linspace(0, 1, 40)[:-1]] + [e + (w - e) * q for q in np.linspace(0, 1.1, 70)]; c = np.array(full); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; g = np.linspace(0, arc[-1], 260); c = np.array([np.interp(g, arc, c[:, i]) for i in range(3)]).T
    for _ in range(1100): c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    t, u_, b_ = frames(c, (0, -1, 0)); se = np.linalg.norm(e - p0); sg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; ce = c[0]
    phi = np.linspace(0, 2 * math.pi, S, endpoint=False); lp = np.arctan2((L - c[0]) @ b_[0], (L - c[0]) @ u_[0]) % (2 * math.pi); od = np.argsort(lp); R0 = np.array([np.interp(phi, lp[od], L[od][:, i], period=2 * math.pi) for i in range(3)]).T      # first ring lies on the arm ring of the tunic
    q0 = R0 - c[0]; r0 = np.stack([(q0 @ u_[0]) * np.cos(phi) + (q0 @ b_[0]) * np.sin(phi), q0 @ t[0]], 1); r0r = np.linalg.norm(q0 - np.outer(q0 @ t[0], t[0]), axis=1)
    down = np.array([0, .18, -1.]); pd = lambda i: np.arctan2(b_[i] @ down, u_[i] @ down); pD = np.unwrap([pd(i) for i in range(len(c))]); crook = (a - e) / np.linalg.norm(a - e) + (w - e) / np.linalg.norm(w - e); crook /= np.linalg.norm(crook); ie = int(np.argmin(abs(sg - se))); pc = math.atan2(b_[ie] @ crook, u_[ie] @ crook)
    U = np.linspace(0, 1, RW)[:, None]; hemd = pD[int(np.argmin(abs(sg - (se + .6 * Lf))))]; under = (1 + np.cos(phi - hemd)) / 2; sh = se + Lf * .60 + .036 * under ** 1.2 + .006 * np.sin(3 * phi + k); s_ = U * sh[None]; q = s_ - se; f = lambda A_: np.stack([np.interp(s_, sg, A_[:, i]) for i in range(3)], -1); hang = np.interp(s_, sg, pD); und = (1 + np.cos(phi[None] - hang)) / 2; cr = (1 + np.cos(phi[None] - pc)) / 2
    grow = ss(-.03, .16, q); rad = .074 + .014 * ss(-.09, .0, q) + (.016 * ss(-.08, .02, q) * cr + grow * (.068 * und ** 1.05 - .012)) ; ns_ = noise(phi[None] * 1.0 + 3 * k, s_ * 16, 31 + k)
    lam = .074 - .026 * cr; tt = (q + .050 * (1 - cr) * 0 + .020 * np.sin(phi[None] - pc + .6) + .020 * ns_ + .5 * lam) / lam; env = ss(-.120, -.045, q) * ss(.150, .075, q); am_ = (.010 + .010 * cr ** 1.2 + .008 * und * ss(0, .08, q)); rad = rad + am_ * env * (lip(tt % 1, .58) - .25)
    rad += .008 * ss(.0, .10, s_) * ss(.03, -.08, q) * np.abs(np.cos(1.5 * phi[None] - 9 * s_ + k)) ** 2.5; fl = np.cos(4 * (phi[None] - hemd) + 5 * q + .8 * k + 1.1 * ns_); rad += ss(.05, .19, q) * (.0105 * fl * (.35 + .65 * und)) + .0022 * noise(phi[None] * 3, s_ * 60, 77 + k, 6) * ss(0, .05, s_)
    rim = (sh[None] - s_); rad += .0030 * np.exp(-((rim - .009) / .006) ** 2) - .002 * np.exp(-((rim - .020) / .006) ** 2)
    X = f(c) + rad[..., None] * (np.cos(phi)[None, :, None] * f(u_) + np.sin(phi)[None, :, None] * f(b_)); k0 = ss(.0, .11, s_)[..., None]; tan0 = f(c) + q0[None] + 0; X = tan0 * (1 - k0) + X * k0; X[0] = R0
    X = clear(X.reshape(-1, 3), .007).reshape(RW, S, 3); X[0] = R0; vv, ff = grid(X); so = obj('Sleeve.' + s, vv, ff, 'robe'); so['hem'] = 1; at = so.data.attributes.new('trim', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.zeros(len(vv), 'f4'))
    q = np.array([p.normal[:] for p in so.data.polygons]); c_ = np.array([p.center[:] for p in so.data.polygons]).reshape(RW - 1, S, 3)
    if (q.reshape(RW - 1, S, 3) * (c_ - c_.mean(1, keepdims=True))).sum() < 0: so.data.flip_normals()
    print('sleeve', s, 'hem box', X[-1].min(0).round(3), X[-1].max(0).round(3))
at = me.attributes.get('trim') or me.attributes.new('trim', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.zeros(len(v), 'f4')); print('TUNIC', len(me.polygons), v.min(0).round(3), v.max(0).round(3)); bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/drape_tunic.blend'))
