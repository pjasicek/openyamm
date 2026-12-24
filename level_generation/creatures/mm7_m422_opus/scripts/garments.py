"""Step 1d: garments. garments.py top | skirt | cape. Bodice and sleeves are cut from the suit and simulated as cloth over the body; coat skirt and cape are
drawn as uneven tube folds on a grid (columns run down the cloth), so the game mesh is thinned by rows and columns. Writes work/g_<name>.blend/.npz."""
exec(open(__file__.replace('garments.py', 'helpers.py')).read())
which = sys.argv[sys.argv.index('--') + 1]; WAIST = .930
def cloth(o, pin, grow=None, N=70, stiff=20, bend=2.0, mass=.25, smax=0.0, coll=(), dist=.004, selfc=True, damp=1.0):
    g = o.vertex_groups.new(name='pin')
    for v, x in enumerate(pin):
        if x > 0: g.add([v], float(x), 'REPLACE')
    for c in coll: c.modifiers.new('col', 'COLLISION'); c.collision.thickness_outer = .004; c.collision.cloth_friction = 12
    cl = o.modifiers.new('cloth', 'CLOTH'); st = cl.settings; st.quality = 5; st.mass = mass; st.tension_stiffness = st.compression_stiffness = stiff; st.shear_stiffness = stiff * .6; st.bending_stiffness = bend
    st.tension_damping = st.compression_damping = 12; st.shear_damping = 9; st.bending_damping = damp; st.air_damping = 3; st.vertex_group_mass = 'pin'; st.pin_stiffness = 1; st.shrink_min = 0; st.shrink_max = smax
    if grow is not None:
        gs = o.vertex_groups.new(name='grow'); [gs.add([v], float(x), 'REPLACE') for v, x in enumerate(grow)]; st.vertex_group_shrink = 'grow'
    cs = cl.collision_settings; cs.use_collision = True; cs.distance_min = dist; cs.collision_quality = 3; cs.use_self_collision = selfc; cs.self_distance_min = .004; cs.self_friction = 5
    sc.frame_start = 1; sc.frame_end = N; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = N; v0 = coords(o)
    for f in range(1, N + 1): sc.frame_set(f); bpy.context.view_layer.update()
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); new = bpy.data.meshes.new_from_object(ev); o.modifiers.clear(); o.data = new; o.vertex_groups.clear()
    v1 = coords(o); d = np.linalg.norm(v1 - v0, axis=1); print(o.name, len(v1), 'moved mean/max mm', (d.mean() * 1000).round(1), (d.max() * 1000).round(1), 'lowest z', v1[:, 2].min().round(3)); return v1
def relax(o, its, hold=None):
    me = o.data; e = np.array(me.edge_keys); v = coords(o); n = np.bincount(e.ravel(), minlength=len(v))[:, None]; c = np.bincount([i for p in me.polygons for i in p.vertices], minlength=len(v)); go = np.ones(len(v), bool) if hold is None else ~hold
    for _ in range(its):
        for lam in (.5, -.52): a = np.zeros_like(v); np.add.at(a, e[:, 0], v[e[:, 1]]); np.add.at(a, e[:, 1], v[e[:, 0]]); v[go] += lam * (a / n - v)[go]
    setco(o, v)
def edge_mask(o):
    ec = {}
    for p in o.data.polygons:
        for e in p.edge_keys: ec[e] = ec.get(e, 0) + 1
    m = np.zeros(len(o.data.vertices), bool)
    for e, c in ec.items():
        if c == 1: m[list(e)] = True
    return m
def outline(z, S, off=0.0, k=7):
    """Trunk outline at height z, angle 0 = front, growing to his left."""
    a = np.linspace(0, 2 * math.pi, S, endpoint=False); r = np.empty(S); c = Vector((0, .0, z))
    for i, t in enumerate(a):
        d = Vector((math.sin(t), -math.cos(t), 0)); h = BV.ray_cast(c + d * .28, -d); r[i] = .28 - h[3]
    F = np.fft.rfft(r); F[k:] = 0; return a, np.fft.irfft(F, S) + off
if which == 'top':                                         # bodice with the V neck and both sleeves in one piece, cut from the suit
    with bpy.data.libraries.load(str(P / 'work/suit.blend')) as (a_, b_): b_.objects = ['Suit']
    o = b_.objects[0]; sc.collection.objects.link(o); o.name = 'Top'; me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    def cut(point, normal, where=lambda c: True):
        n = Vector(normal).normalized(); point = Vector(point); fs = [f for f in bm.faces if where(f.calc_center_median())]; g = set(fs)
        for f in fs: g.update(f.verts); g.update(f.edges)
        bmesh.ops.bisect_plane(bm, geom=list(g), dist=1e-5, plane_co=point, plane_no=n); bmesh.ops.delete(bm, geom=[f for f in bm.faces if where(f.calc_center_median()) and (f.calc_center_median() - point).dot(n) > 0], context='FACES')
    for s, k in (('.L', 1), ('.R', -1)):
        e, w = Vector(J['lowerarm01' + s][0]), Vector(J['wrist' + s][0]); cut(e.lerp(w, .985), w - e, lambda c, k=k: c.x * k > .28)
    nk = J['neck01'][0]; cut((0, 0, WAIST - .05), (0, 0, -1)); SM = J['upperarm01.L'][0][2] + .06; cut((0, nk[1], nk[2] - .012), (0, -.30, 1), lambda c: abs(c.x) < .15 and c.z > SM)
    bm.verts.ensure_lookup_table(); VN = [(0., 1.262), (.018, 1.272), (.046, 1.312), (.068, 1.362), (.088, 1.420)]      # the V neck: straight cuts between these points, mirrored
    for (x0, z0), (x1, z1) in zip(VN[:-1], VN[1:]):
        for k in (1, -1): cut((k * x0, 0, z0), (-k * (z1 - z0), 0, (x1 - x0)), lambda c, k=k, x0=x0, x1=x1: c.y < -.035 and x0 <= c.x * k < x1 and c.z > 1.2)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.003); seen = set(); isl = []
    for f in bm.faces:
        if f in seen: continue
        st = [f]; seen.add(f); c = []
        while st:
            x = st.pop(); c.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y not in seen: seen.add(y); st.append(y)
        isl.append(c)
    isl.sort(key=len); [bmesh.ops.delete(bm, geom=c, context='FACES') for c in isl[:-1]]; bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    el = [e for e in bm.edges if min(abs(v.co.x) for v in e.verts) > .33]; bmesh.ops.subdivide_edges(bm, edges=el, cuts=1, use_grid_fill=True); bm.normal_update(); bm.to_mesh(me); bm.free(); o.vertex_groups.clear()
    apply(o, 'SUBSURF', levels=1); co = coords(o); no = np.array([v.normal[:] for v in o.data.vertices]); out = .009 + .010 * ss(WAIST + .02, WAIST + .12, co[:, 2]); drop = np.zeros_like(co); pin = np.zeros(len(co)); grow = np.full(len(co), .45); S_ = np.zeros(len(co))
    out += .018 * ss(1.18, 1.05, co[:, 2]) * ss(WAIST + .01, WAIST + .06, co[:, 2]) * (np.abs(co[:, 0]) < .28)
    for s, k in (('.L', 1), ('.R', -1)):
        A, E, W_ = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]
        def seg(a, b): d = b - a; t = (co - a) @ d / (d @ d); return t, co - (a + np.outer(t, d)), d / np.linalg.norm(d)
        t1, r1, d1 = seg(A, E); t2, r2, d2 = seg(E, W_); arm = (co[:, 0] * k > .21) & ((np.linalg.norm(r1, axis=1) < .13) | (np.linalg.norm(r2, axis=1) < .14)); low = (t2 > 0) | (t1 > 1); S = np.where(low, 1 + np.clip(t2, 0, 1.1), np.clip(t1, 0, 1))
        out[arm] = (.013 + .012 * ss(.2, .8, S) + .013 * ss(1, 1.8, S))[arm]; S_[arm] = S[arm]; grow[arm] = (.50 + .40 * np.exp(-((S - .95) / .3) ** 2))[arm]; pin[arm] = ss(1.66, 1.86, S)[arm]
    at = o.data.attributes.new('arm_s', 'FLOAT', 'POINT'); at.data.foreach_set('value', S_)
    pin = np.maximum(pin, ss(WAIST + .02, WAIST - .02, co[:, 2]) * (np.abs(co[:, 0]) < .3)); b = edge_mask(o); pin[b & (co[:, 2] > 1.20)] = 1; pin = np.maximum(pin, .6 * ss(.036, .022, np.abs(co[:, 0])) * (co[:, 1] < -.03)); setco(o, co + no * out[:, None])
    if 'reuse' in sys.argv: setco(o, np.load(P / 'work/top_cloth.npy'))
    else: cloth(o, pin, grow, N=45, stiff=22, bend=6, smax=-.07, coll=[body], dist=.005); np.save(P / 'work/top_cloth.npy', coords(o))
    eg = edge_mask(o); relax(o, 26, eg); relax(o, 110, ~((S_ > .60) & ~eg)); relax(o, 40, ~((S_ > .05) & ~eg)); co = coords(o)      # smooth cloth: the folds that matter are drawn (high.py)
    # tailored: the trunk takes one smooth outline (no breast muscles through the cloth), the sleeves are straight tubes that taper a little
    def blur(a, sg, ax, wrap):
        k = np.arange(-int(3 * sg) - 1, int(3 * sg) + 2); g = np.exp(-(k / sg) ** 2 / 2); g /= g.sum(); return sum(w_ * (np.roll(a, q_, ax) if wrap else np.take(a, np.clip(np.arange(a.shape[ax]) - q_, 0, a.shape[ax] - 1), ax)) for q_, w_ in zip(k, g))
    x, y, z = co.T; yc = .012; ga = np.arctan2(x, -(y - yc)); rr = np.hypot(x, y - yc); tr = (np.abs(x) < .215) & (S_ < .30); NA_, NZ_ = 72, 46; ia = ((ga / (2 * np.pi)) * NA_).round().astype(int) % NA_; z0, z1 = WAIST - .05, 1.42; iz = np.clip((z - z0) / (z1 - z0) * (NZ_ - 1), 0, NZ_ - 1).round().astype(int); H_, W__ = np.zeros((NZ_, NA_)), np.zeros((NZ_, NA_)); np.add.at(H_, (iz[tr], ia[tr]), rr[tr]); np.add.at(W__, (iz[tr], ia[tr]), 1.)
    for sg in ((4.0, 3.2),): N1 = blur(blur(H_, sg[0], 0, False), sg[1], 1, True); D1 = blur(blur(W__, sg[0], 0, False), sg[1], 1, True)
    RS_ = N1 / np.maximum(D1, 1e-6); fa = np.mod(ga / (2 * np.pi) * NA_, NA_); fz = np.clip((z - z0) / (z1 - z0) * (NZ_ - 1), 0, NZ_ - 1.001); a0 = fa.astype(int) % NA_; a1 = (a0 + 1) % NA_; b0 = fz.astype(int); u_, v_ = fa - np.floor(fa), fz - b0; rn = (RS_[b0, a0] * (1 - u_) + RS_[b0, a1] * u_) * (1 - v_) + (RS_[b0 + 1, a0] * (1 - u_) + RS_[b0 + 1, a1] * u_) * v_
    w = ss(.205, .150, np.abs(x)) * ss(1.375, 1.315, z) * (S_ < .30); rn = rn + .005 * ss(1.02, 1.10, z) * ss(1.30, 1.20, z) * (y < yc); f_ = 1 + w * (rn / np.maximum(rr, 1e-6) - 1); co[:, 0] *= f_; co[:, 1] = yc + (co[:, 1] - yc) * f_
    for s, k in (('.L', 1), ('.R', -1)):
        A, E, W_ = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]; m = (co[:, 0] * k > .19) & (S_ > .02); d1 = (E - A) / np.linalg.norm(E - A); d2 = (W_ - E) / np.linalg.norm(W_ - E); t2 = (co - E) @ d2; L2 = np.linalg.norm(W_ - E); t1 = (co - E) @ d1; h_ = ss(-.05, .05, (t1 + t2) / 2); SS = 1 + (t1 / np.linalg.norm(E - A)) * (1 - h_) + t2 / L2 * h_; q = ss(.75, 1.25, SS)[:, None]
        p1 = A + np.outer((co - A) @ d1, d1); p2 = E + np.outer(t2, d2); c = p1 * (1 - q) + p2 * q; r = co - c; rl = np.maximum(np.linalg.norm(r, axis=1), 1e-6); ax = d1 * (1 - q) + d2 * q; ax /= np.linalg.norm(ax, axis=1)[:, None]; dn = np.array([0, 0, -1.]) + ax * ax[:, 2:]
        R_ = np.interp(SS, [0, .25, .55, 1.0, 1.5, 2.0], [.074, .068, .0615, .0580, .0525, .0495]); b_ = ss(.10, .42, SS)[:, None]; new = c + r / rl[:, None] * R_[:, None] + dn * (.005 * ss(.3, 1, SS))[:, None]; co[m] = (co * (1 - b_) + new * b_)[m]
    ap = np.exp(-(((np.abs(co[:, 0]) - .215) / .060) ** 2 + ((co[:, 2] - 1.185) / .085) ** 2)) > .28; ap &= ~eg; ek = np.array(o.data.edge_keys); nn_ = np.bincount(ek.ravel(), minlength=len(co))[:, None]
    for _ in range(260): a_ = np.zeros_like(co); np.add.at(a_, ek[:, 0], co[ek[:, 1]]); np.add.at(a_, ek[:, 1], co[ek[:, 0]]); co[ap] += .5 * (a_ / nn_ - co)[ap]      # the pinched cloth in the armpit becomes one clean curve
    setco(o, co); relax(o, 8, eg); keep = ['Top']; bm = bmesh.new(); bm.from_mesh(o.data)      # a knot where the suit was pinched shut: cut out, closed with a fan, smoothed
    bad = {v for e in bm.edges if len(e.link_faces) > 2 for v in e.verts}; [bad.update({w for f in v.link_faces for w in f.verts}) for _ in range(2) for v in list(bad)]; c_ = [tuple(v.co) for v in bad]
    if bad:
        layer = bm.verts.layers.float.get('arm_s'); s_m = float(np.mean([v[layer] for v in bad])); bmesh.ops.delete(bm, geom=list(bad), context='VERTS'); rim = [e for e in bm.edges if e.is_boundary and min((e.verts[0].co - Vector(q)).length for q in c_) < .025]; f_ = bmesh.ops.holes_fill(bm, edges=rim, sides=0)['faces']; n_ = bmesh.ops.poke(bm, faces=f_)
        for v in n_['verts']: v[layer] = s_m
        near = [v for v in bm.verts if min((v.co - Vector(q)).length for q in c_) < .02 and not v.is_boundary]; [bmesh.ops.smooth_vert(bm, verts=near, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True) for _ in range(40)]; bmesh.ops.recalc_face_normals(bm, faces=n_['faces']); print('knot closed', len(bad), 'faces', len(f_), 'edges with more than two faces', sum(len(e.link_faces) > 2 for e in bm.edges))
    bm.to_mesh(o.data); bm.free()
else:
    def folds(u, v, NP, seed, wander=.010, closed=False):
        """Tube folds of uneven width and depth that wander a little on their way down; -1 valley .. 1 crest."""
        rng = np.random.default_rng(seed); w = np.cumsum(rng.uniform(.70, 1.35, NP + 1)); w = (w - w[0]) / (w[-1] - w[0]); dp = rng.uniform(.60, 1.25, NP + 1); bi = rng.uniform(0, .30, NP + 1); ph = rng.uniform(0, 6.28, 3)
        if closed: dp[-1] = dp[0]; bi[-1] = bi[0]
        e = np.sin(np.pi * u) if closed else 1
        q = np.interp(u + e * (wander * np.sin(3.2 * v + 7 * u + ph[0]) + .5 * wander * np.sin(6 * v - 11 * u + ph[1])), w, np.arange(NP + 1)); p = np.cos(2 * math.pi * q); d_ = np.interp(q, np.arange(NP + 1), dp); birth = np.interp(q, np.arange(NP + 1), bi); return np.where(p > 0, p ** .85, -np.abs(p) ** .65 * .9) * d_ * ss(birth - .05, birth + .30, v)
    if which == 'skirt':                                   # closed ring; u = 0 behind, .5 at the front band, so the seam lies under the cape
        a0, r0 = outline(WAIST, 360, .014); wr = lambda t: np.interp(t % (2 * math.pi), np.r_[a0, 2 * math.pi], np.r_[r0, r0[0]]); C, R = 336, 110; u = np.arange(C) / C; T0 = np.pi + 2 * np.pi * u; fr = np.abs(u - .5) * 2 * np.pi; flat = ss(.10, .32, fr); rows = []; hw, hf, hb = .262, .232, .222
        for v in np.linspace(0, 1, R):
            t = T0 + 0; ph = np.mod(t + np.pi, 2 * np.pi) - np.pi; r0_ = wr(np.zeros(1))[0]; k_ = hf / (r0_ * (1 - (g0 := .20 * ss(0, .25, v) + .80 * v)) + g0 * hf); t = ph * (1 + (k_ - 1) * ss(.95, .10, np.abs(ph)))
            ell = 1 / np.sqrt((np.sin(t) / hw) ** 2 + (np.cos(t) / np.where(np.cos(t) > 0, hf, hb)) ** 2); g = .20 * ss(0, .25, v) + .80 * v; r = wr(t) * (1 - g) + g * ell; b = np.c_[np.sin(t) * r, -np.cos(t) * r]; n = np.c_[np.sin(t), -np.cos(t)]
            f1 = folds(u, v, 9, 23, closed=True); f2 = folds(u, v, 25, 24, .004, closed=True); dsp = (.027 * v ** .75 * f1 + .0032 * f2 * ss(0, .03, v) * ss(.5, .10, v)) * flat + .0012 * noise(np.sin(t) * 5, np.full(C, v * 9) + np.cos(t) * 5, 7, 7, .6, 2.2) * ss(.02, .2, v)
            z = (WAIST - .005) * (1 - v) + v * (.306 + .020 * np.cos(t) - .006 * np.cos(2 * t)) - .009 * f1 * flat * v ** 4; rows.append(np.c_[b + n * dsp[:, None], np.broadcast_to(z, C)])
        vv, f = grid(np.array(rows)); o = obj('Skirt', vv, f, 'coat'); keep = ['Skirt']
    else:                                                  # over the shoulders' back, behind the arms, to the knee; wavy hem
        T_, S_ = take('g_top', ['Top'])['Top'], take('g_skirt', ['Skirt'])['Skirt']; BT, BS = (BVHTree.FromPolygons(coords(q).tolist(), [p.vertices[:] for p in q.data.polygons]) for q in (T_, S_)); C, R = 280, 120; u = np.linspace(0, 1, C); s = 2 * u - 1; a = np.abs(s); NZ = J['neck01'][0][2]
        th = np.radians(104) * s; k0 = np.c_[.083 * np.sin(th), .008 + .080 * np.cos(th), NZ - .012 - .030 * a ** 2]; k1 = np.c_[.158 * np.sin(np.radians(92) * s), .080 + .040 * np.cos(np.radians(92) * s) - .012 * a ** 3, 1.372 - .012 * a ** 2 + .004 * (1 - a)]; k2 = np.c_[.232 * np.sin(np.radians(80) * s) / math.sin(np.radians(80)), .100 + .065 * np.cos(np.radians(80) * s), 1.300 - .035 * a ** 2 + 0 * s]; k3 = np.c_[.262 * np.sin(np.radians(76) * s) / math.sin(np.radians(76)), .115 + .085 * np.cos(np.radians(76) * s), 1.150 - .01 * a]
        k4 = np.c_[.285 * np.sin(np.radians(80) * s) / math.sin(np.radians(80)), .125 + .125 * np.cos(np.radians(80) * s), .820 + 0 * s]; k5 = np.c_[.312 * np.sin(np.radians(84) * s) / math.sin(np.radians(84)), .110 + .185 * np.cos(np.radians(84) * s), .495 + 0 * s]; K = np.stack([k0, k1, k2, k3, k4, k5]); G = np.zeros((R, C, 3))
        for j in range(C): G[:, j] = spline(K[:, j], R)
        n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9; n *= np.sign(n[60, C // 2, 1]); e = ss(0, .03, u) * ss(1, .97, u)
        for i, v in enumerate(np.linspace(0, 1, R)):
            f1 = folds(u, v * 1.15, 6, 31, .012); f2 = folds(u, v, 15, 32, .004); amp = .002 + .019 * ss(.12, 1, v) ** .8; d = amp * f1 + .0024 * f2 * ss(.02, .10, v) * ss(.6, .2, v) + .0014 * noise(u * 30, np.full(C, v * 9), 33, 7, .6, 2.2) * ss(.05, .2, v); G[i] += n[i] * (d * (.4 + .6 * e))[:, None]; G[i, :, 2] -= (.005 * f1 + .009 * np.cos(2 * np.pi * (u * 3.5 + .2))) * v ** 5      # a soft wave, not teeth
        push = np.zeros((R, C))
        for i in range(R):
            for j in range(0, C, 2):
                p = G[i, j]; best = 0
                if p[2] > 1.27:                            # over the shoulders: away from the coat along its own normal, upwards
                    h = BT.find_nearest(Vector(p), .12)
                    if h[0] is not None: q = (Vector(p) - h[0]).dot(h[1]); best = max(0, .010 - q)
                else:
                    c0 = np.array([0, .0, p[2]]); d_ = p - c0; L = np.linalg.norm(d_); d_ /= L
                    for B in (BT, BS):
                        h = B.ray_cast(Vector(c0 + d_ * .7), Vector(-d_), .7)
                        if h[0] is not None and (B is BS or abs(h[0].x) < .21): best = max(best, (h[0] - Vector(c0)).length + .014 - L)
                push[i, j] = best
            push[i] = np.interp(np.arange(C), np.arange(0, C, 2), push[i, ::2])
        print('cape pushed out mm max', (push.max() * 1000).round(1))
        for _ in range(10): q = np.pad(push, 2, mode='edge'); push = np.maximum(push, (q[1:-3, 2:-2] + q[3:-1, 2:-2] + q[2:-2, 1:-3] + q[2:-2, 3:-1]) / 4)
        dr = G - np.array([0, .0, 0]); dr[..., 2] = 0; dr /= np.linalg.norm(dr, axis=2)[..., None]; w = ss(1.24, 1.32, G[..., 2])[..., None]; dr = dr * (1 - w) + n * w; G = G + dr * push[..., None]; vv, f = grid(G, close_u=False); o = obj('Cape', vv, f, 'cape'); keep = ['Cape']
for p in bpy.data.objects[keep[0]].data.polygons: p.use_smooth = True
bpy.data.objects[keep[0]].data.materials.clear(); bpy.data.objects[keep[0]].data.materials.append(mat('cape' if which == 'cape' else 'coat')); save('g_' + which, keep)
