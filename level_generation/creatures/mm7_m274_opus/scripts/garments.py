"""Step 1b: garments with folds from gravity. garments.py top | skirt | cape. One sheet per garment, cut generously, pinned at its
seams and simulated as cloth over the body (bodice and sleeves) or drawn as uneven tube folds (skirt, cape). Skirt and cape are grids (columns run down the cloth), so the game mesh can be thinned by
rows and columns. Writes work/g_<name>.blend."""
exec(open(__file__.replace('garments.py', 'helpers.py')).read())
which = sys.argv[sys.argv.index('--') + 1]; WAIST = 1.078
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
if which == 'top':                                         # bodice and bell sleeves in one piece, cut from the suit
    with bpy.data.libraries.load(str(P / 'work/suit.blend')) as (a_, b_): b_.objects = ['Suit']
    o = b_.objects[0]; sc.collection.objects.link(o); o.name = 'Top'; me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    def cut(point, normal, where=lambda c: True):
        n = Vector(normal).normalized(); point = Vector(point); fs = [f for f in bm.faces if where(f.calc_center_median())]; g = set(fs)
        for f in fs: g.update(f.verts); g.update(f.edges)
        bmesh.ops.bisect_plane(bm, geom=list(g), dist=1e-5, plane_co=point, plane_no=n); bmesh.ops.delete(bm, geom=[f for f in bm.faces if where(f.calc_center_median()) and (f.calc_center_median() - point).dot(n) > 0], context='FACES')
    for s, k in (('.L', 1), ('.R', -1)):
        e, w = Vector(J['lowerarm01' + s][0]), Vector(J['wrist' + s][0]); cut(e.lerp(w, .93), w - e, lambda c, k=k: c.x * k > .30)
    nk = J['neck01'][0]; cut((0, 0, WAIST - .05), (0, 0, -1)); cut((0, nk[1], nk[2] - .035), (0, -.45, 1), lambda c: abs(c.x) < .17 and c.z > 1.40)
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
    el = [e for e in bm.edges if min(abs(v.co.x) for v in e.verts) > .36]; bmesh.ops.subdivide_edges(bm, edges=el, cuts=1, use_grid_fill=True); bm.normal_update(); bm.to_mesh(me); bm.free(); o.vertex_groups.clear()
    apply(o, 'SUBSURF', levels=1); co = coords(o); no = np.array([v.normal[:] for v in o.data.vertices]); out = .008 + .006 * ss(WAIST + .02, WAIST + .12, co[:, 2]); drop = np.zeros_like(co); pin = np.zeros(len(co)); grow = np.full(len(co), .35); S_ = np.zeros(len(co)); COS = np.zeros(len(co))
    out += .016 * ss(1.30, 1.15, co[:, 2]) * ss(WAIST + .01, WAIST + .07, co[:, 2]) * (np.abs(co[:, 0]) < .28)
    for s, k in (('.L', 1), ('.R', -1)):
        A, E, W_ = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]
        def seg(a, b): d = b - a; t = (co - a) @ d / (d @ d); return t, co - (a + np.outer(t, d)), d / np.linalg.norm(d)
        t1, r1, d1 = seg(A, E); t2, r2, d2 = seg(E, W_); arm = (co[:, 0] * k > .22) & ((np.linalg.norm(r1, axis=1) < .13) | (np.linalg.norm(r2, axis=1) < .14)); low = (t2 > 0) | (t1 > 1); S = np.where(low, 1 + np.clip(t2, 0, 1.1), np.clip(t1, 0, 1)); q = ss(.75, 1.25, S)[:, None]; r = r1 * (1 - q) + r2 * q; ax = d1 * (1 - q) + d2 * q; ax /= np.linalg.norm(ax, axis=1)[:, None]
        dn = np.array([0, 0, -1.]) + ax * ax[:, 2:]; dn /= np.linalg.norm(dn, axis=1)[:, None]; c = (r * dn).sum(1) / np.maximum(np.linalg.norm(r, axis=1), 1e-6)
        out[arm] = (.011 + .010 * ss(.2, .8, S) + .010 * ss(1, 1.9, S))[arm]
        S_[arm] = S[arm]; COS[arm] = c[arm]; grow[arm] = (.45 + .35 * np.exp(-((S - .95) / .3) ** 2))[arm]
        pin[arm] = ss(1.62, 1.88, S)[arm]
    at = o.data.attributes.new('arm_s', 'FLOAT', 'POINT'); at.data.foreach_set('value', S_)
    pin = np.maximum(pin, ss(WAIST + .02, WAIST - .02, co[:, 2]) * (np.abs(co[:, 0]) < .3)); b = edge_mask(o); pin[b & (co[:, 2] > 1.45)] = 1; setco(o, co + no * out[:, None] + drop)
    if 'reuse' in sys.argv: setco(o, np.load(P / 'work/top_cloth.npy'))
    else: cloth(o, pin, grow, N=45, stiff=24, bend=7, smax=-.06, coll=[body], dist=.005); np.save(P / 'work/top_cloth.npy', coords(o))
    eg = edge_mask(o); relax(o, 5, eg); co = coords(o); arm_ = np.zeros(len(co))
    far = (S_ > .62) & ~eg; relax(o, 120, ~far); co = coords(o)      # the forearm is smooth cloth: its bell is drawn below
    for s, k in (('.L', 1), ('.R', -1)):                   # bell: the under side of the sleeve falls away from the elbow to a point far below the wrist
        A, E, W_ = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]; S = S_; m = (co[:, 0] * k > .22) & (S > .3); d1 = (E - A) / np.linalg.norm(E - A); d2 = (W_ - E) / np.linalg.norm(W_ - E); t2 = (co - E) @ d2; L2 = np.linalg.norm(W_ - E); S = np.where(t2 > -.02, 1 + t2 / L2, np.minimum(S_, 1)); q = ss(.75, 1.25, S)[:, None]
        r1 = co - A - np.outer((co - A) @ d1, d1); r2 = co - E - np.outer(t2, d2); r = r1 * (1 - q) + r2 * q; ax = d1 * (1 - q) + d2 * q; ax /= np.linalg.norm(ax, axis=1)[:, None]; dn = np.array([0, 0, -1.]) + ax * ax[:, 2:]; dn /= np.linalg.norm(dn, axis=1)[:, None]; sd_ = np.cross(ax, dn); rl = np.maximum(np.linalg.norm(r, axis=1), 1e-6); c = (r * dn).sum(1) / rl; th = np.arctan2((r * sd_).sum(1), (r * dn).sum(1))
        w = ss(-.45, 1.0, c) ** 1.05; D = .012 * ss(.5, 1, S) + .300 * ss(.86, 1.98, S) ** 1.25; dr = np.array([-.13 * k, .08, -1.]); dr /= np.linalg.norm(dr); wide = ss(1.0, 1.9, S) * (.030 * np.sin(th) ** 2 + .008) + .0050 * np.cos((S - 1) * 27 + 1.6 * np.sin(th + k)) * ss(.70, .92, S) * ss(1.42, 1.12, S) * ss(-1, .4, np.sin(th - .8 * k))
        f = np.cos(5 * th + 1.3 * np.sin(2.2 * S + k) + .8 * k) * .60 + np.cos(8 * th - 2 * S + 2 * k) * .40; amp = .0085 * ss(1.0, 1.75, S) * ss(-.75, .1, c); disp = np.outer(w * D, dr) + (r / rl[:, None]) * (wide + amp * f)[:, None] + np.outer(-.035 * w * ss(1.6, 1.95, S), d2); co[m] += disp[m]
    setco(o, co); relax(o, 2, eg); keep = ['Top']
else:                                                      # skirt and cape: drawn, not simulated: an open sheet swings apart in the solver
    def folds(u, v, NP, seed, wander=.010):
        """Tube folds of uneven width and depth that wander a little on their way down; -1 valley .. 1 crest."""
        rng = np.random.default_rng(seed); w = np.cumsum(rng.uniform(.70, 1.35, NP + 1)); w = (w - w[0]) / (w[-1] - w[0]); dp = rng.uniform(.60, 1.25, NP + 1); ph = rng.uniform(0, 6.28, 3)
        q = np.interp(u + wander * np.sin(3.2 * v + 7 * u + ph[0]) + .5 * wander * np.sin(6 * v - 11 * u + ph[1]), w, np.arange(NP + 1)); i = np.clip(np.floor(q + .5).astype(int), 0, NP); p = np.cos(2 * math.pi * q); d_ = np.interp(q, np.arange(NP + 1), dp); birth = np.interp(q, np.arange(NP + 1), rng.uniform(0, .30, NP + 1)); return np.where(p > 0, p ** .85, -np.abs(p) ** .65 * .9) * d_ * ss(birth - .05, birth + .30, v)
    def sheet(name, m, base, C, R, NP, seed, amp, gather, hemz):
        u = np.linspace(0, 1, C); rows = []
        for v in np.linspace(0, 1, R):
            b = base(u, v); n = np.gradient(b, axis=0); n = np.c_[n[:, 1], -n[:, 0], 0 * n[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; f1 = folds(u, v, NP, seed); f2 = folds(u, v, int(NP * 2.4), seed + 1, .004); e = ss(0, .02, u) * ss(1, .98, u)
            dsp = amp(v) * f1 + gather * f2 * ss(0, .03, v) * ss(.55, .10, v) + .0016 * noise(u * 30, np.full(C, v * 9), seed + 2, 7, .6, 2.2) * ss(.02, .2, v); dsp = dsp * (.35 + .65 * e); rows.append(b + n * dsp[:, None] + np.outer(-hemz * f1 * v ** 4, (0, 0, 1)))
        vv, f = grid(np.array(rows), close_u=False); return obj(name, vv, f, m)
    if which == 'skirt':
        a0, r0 = outline(WAIST - .005, 360, .010); wr = lambda t: np.interp(t % (2 * math.pi), np.r_[a0, 2 * math.pi], np.r_[r0, r0[0]])
        def base(u, v):
            x0 = .008 + .110 * v ** 1.15; hw, hf, hb = .345, .250, .238; g = .24 * ss(0, .34, v) + .76 * v ** .92; ell = lambda t: 1 / np.sqrt((np.sin(t) / hw) ** 2 + (np.cos(t) / np.where(np.cos(t) > 0, hf, hb)) ** 2); Rf = lambda t: wr(t) * (1 - g) + g * ell(t); t0 = math.asin(min(.9, x0 / Rf(np.array([.05]))[0])); t = t0 + (2 * math.pi - 2 * t0) * u; r = Rf(t); z = (WAIST - .005) * (1 - v) + .088 * v; return np.c_[np.sin(t) * r, -np.cos(t) * r, np.full(len(u), z)]
        o = sheet('Skirt', 'robe', base, 340, 110, 10, 5, lambda v: .024 * v ** .75, .0030, .005); keep = ['Skirt']
    else:                                                  # hangs from under the mantle over the back, edges just in front of the hips at the hem
        T_, S_ = take('g_top', ['Top'])['Top'], take('g_skirt', ['Skirt'])['Skirt']; BT, BS = (BVHTree.FromPolygons(coords(q).tolist(), [p.vertices[:] for p in q.data.polygons]) for q in (T_, S_)); top = []; C = 300; U = np.linspace(0, 1, C)
        for x in 2 * U - 1: px = .190 * x; h = BT.ray_cast(Vector((px, .6, 1.475 + .010 * abs(x))), Vector((0, -1, 0))); top.append((px, h[0][1] + .020, 1.475 + .010 * abs(x)))
        top = np.array(top); top[:, 1] = np.convolve(np.pad(top[:, 1], 12, mode='edge'), np.ones(25) / 25, 'valid')
        def base(u, v):
            ha = math.radians(96) * (2 * u - 1); hem = np.c_[.445 * np.sin(ha) / math.sin(math.radians(90)), .060 + .305 * np.cos(ha), 0 * ha]; g = .15 * ss(0, .3, v) + .85 * v ** .95; q = top * (1 - g) + hem * g; q[:, 2] = top[:, 2] * (1 - v) + .118 * v; return q
        o = sheet('Cape', 'cape', base, C, 130, 7, 9, lambda v: .004 + .031 * v ** .8, .003, .007); R = 130; G = coords(o).reshape(R, C, 3); push = np.zeros((R, C))
        for i in range(R):
            for j in range(0, C, 3):
                p = G[i, j]; c0 = np.array([0, .02, p[2]]); d_ = p - c0; L = np.linalg.norm(d_); d_ /= L
                if abs(d_[1]) < .15 and d_[1] < 0: continue
                for B in (BT, BS):
                    h = B.ray_cast(Vector(c0 + d_ * .7), Vector(-d_), .7)
                    if h[0] is not None and (B is BS or abs(h[0].x) < .24): push[i, j] = max(push[i, j], (h[0] - Vector(c0)).length + .016 - L)
            push[i] = np.interp(np.arange(C), np.arange(0, C, 3), push[i, ::3])
        push = np.maximum(push, 0); print('cape pushed out mm max', (push.max() * 1000).round(1))
        for _ in range(12): q = np.pad(push, 2, mode='edge'); push = np.maximum(push, (q[1:-3, 2:-2] + q[3:-1, 2:-2] + q[2:-2, 1:-3] + q[2:-2, 3:-1]) / 4)
        d_ = G - np.array([0, .02, 0]); d_[..., 2] = 0; d_ /= np.linalg.norm(d_, axis=2)[..., None]; setco(o, (G + d_ * push[..., None]).reshape(-1, 3)); keep = ['Cape']
for p in bpy.data.objects[keep[0]].data.polygons: p.use_smooth = True
bpy.data.objects[keep[0]].data.materials.clear(); bpy.data.objects[keep[0]].data.materials.append(mat('cape' if which == 'cape' else 'robe')); save('g_' + which, keep)
