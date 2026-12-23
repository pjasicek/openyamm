"""Step 1f: the whole detailed figure in one file: work/high.blend."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
def take(f):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if n not in ('Body', 'Suit')]
    for o in b.objects: sc.collection.objects.link(o)
    return b.objects
for o in take('drape_tunic'):
    o.vertex_groups.clear(); o.data.materials.clear(); o.data.materials.append(mat('robe'))
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
for f, m in (('drape_skirt', 'robe'), ('cloth_bannerL', 'banner'), ('cloth_bannerR', 'banner')):
    o = take(f)[0]; o.vertex_groups.clear(); o.data.materials.clear(); o.data.materials.append(mat(m)); o.data.materials.append(mat('gold')); a = o.data.attributes['trim'].data
    for p in o.data.polygons: p.use_smooth = True; p.material_index = int(np.mean([a[i].value for i in p.vertices]) > .5)
take('parts'); take('head'); take('dress'); c = bpy.data.objects['Collar']; c.data.materials.append(mat('gold')); a = c.data.attributes['trim'].data
for p in c.data.polygons: p.material_index = int(np.mean([a[i].value for i in p.vertices]) > .5)
for s, k in (('.L', 1), ('.R', -1)):                      # hands with the forearm that shows in the sleeve
    me = body.data.copy(); o = bpy.data.objects.new('Hand' + s, me); sc.collection.objects.link(o); w, e = J['wrist' + s][0], J['lowerarm01' + s][0]; d = Vector((w - e) / np.linalg.norm(w - e)); wv = Vector(w); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (f.calc_center_median().x * k > .3 and f.calc_center_median().z < 1.35 and (f.calc_center_median() - wv).dot(d) > -.165)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = 2; bpy.ops.object.modifier_apply(modifier='s'); o.data.materials.clear(); o.data.materials.append(mat('skin'))
    # bony hands: tendons fan out over the back, knuckles stand out
    me = o.data; v = np.array([p.co[:] for p in me.vertices]); n = np.array([p.normal[:] for p in me.vertices]); h = np.zeros(len(v))
    for f in range(2, 6):
        a, b = J[f'finger{f}-1' + s][0], J[f'finger{f}-2' + s][0]; c3 = J[f'finger{f}-3' + s][0]; tw = w + (a - w) * .12; ab = a - tw; t = ((v - tw) @ ab) / (ab @ ab); r = np.linalg.norm(v - tw - np.outer(np.clip(t, 0, 1), ab), axis=1); dors = np.cross(ab, J['finger2-1' + s][0] - J['finger5-1' + s][0]); dors /= np.linalg.norm(dors); dors *= -np.sign(dors @ (J['finger1-3' + s][1] - w)); up = np.clip(n @ dors, 0, 1); lat = v - tw - np.outer(t, ab); lat -= np.outer(lat @ dors, dors); r2 = np.linalg.norm(lat, axis=1); h += .0016 * up * np.exp(-(r2 / .0034) ** 2) * ss(.05, .3, t) * ss(1.02, .8, t)
        for q, amp in ((a, .0022), (b, .0016), (c3, .0010)): h += amp * up * np.exp(-(np.linalg.norm(v - q - dors * .008, axis=1) / .0075) ** 2)
        h -= .0008 * up * np.exp(-((r2 - .0075) / .003) ** 2) * ss(.1, .4, t) * ss(1, .8, t)
    me.vertices.foreach_set('co', (v + n * h[:, None]).ravel()); me.update()
    for p in me.polygons: p.use_smooth = True; p.material_index = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        for i, m in enumerate(o.data.materials):
            if m and m.name.split('.')[0] in COL: o.data.materials[i] = mat(m.name.split('.')[0])
def open_folds(a, least):
    """Positions along a row (R,S) made to run one way only with at least `least` between columns, moved as little as possible."""
    k = np.arange(a.shape[1])[None] * least; b = a - k; up = np.maximum.accumulate(b, 1); dn = np.minimum.accumulate(b[:, ::-1], 1)[:, ::-1]; return (up + dn) / 2 + k
for n_ in ('Skirt', 'Banner.L', 'Banner.R'):              # a fold that turns over itself would show its inside (single-sided cloth)
    q_ = bpy.data.objects[n_]; R_, S_ = list(q_['grid'])[:2]; X = np.array([p.co[:] for p in q_.data.vertices]).reshape(R_, S_, 3)
    if n_ == 'Skirt':
        c_ = X[..., :2].mean(1, keepdims=True); d_ = X[..., :2] - c_; r_ = np.hypot(d_[..., 0], d_[..., 1]); a_ = np.unwrap(np.arctan2(d_[..., 1], d_[..., 0]), axis=1); g_ = 1 if a_[:, -1].mean() > a_[:, 0].mean() else -1; a3 = np.concatenate([g_ * a_ - 2 * math.pi, g_ * a_, g_ * a_ + 2 * math.pi], 1); n3 = open_folds(a3, .66 * 2 * math.pi / S_)[:, S_:2 * S_] * g_
        for _ in range(2): n3 = n3 + .25 * (np.concatenate([n3[:, -1:] - g_ * 2 * math.pi, n3[:, :-1]], 1) + np.concatenate([n3[:, 1:], n3[:, :1] + g_ * 2 * math.pi], 1) - 2 * n3)
        print('folds opened', n_, 'most mm', round(float((np.abs(n3 - a_) * r_).max() * 1000), 1)); X[..., 0] = c_[..., 0] + np.cos(n3) * r_; X[..., 1] = c_[..., 1] + np.sin(n3) * r_
    else:
        g_ = 1 if X[:, -1, 0].mean() > X[:, 0, 0].mean() else -1; w_ = np.ptp(X[..., 0]) / S_; n3 = open_folds(g_ * X[..., 0], .40 * w_) * g_; print('folds opened', n_, 'most mm', round(float(np.abs(n3 - X[..., 0]).max() * 1000), 1)); X[..., 0] = n3
    q_.data.vertices.foreach_set('co', X.ravel()); q_.data.update()
for n_ in ('Skirt', 'Banner.L', 'Banner.R'):              # the cloth faces outwards (banners: to the back), or the bake would come out inverted
    q_ = bpy.data.objects[n_].data; pn = np.array([p.normal[:] for p in q_.polygons]); pc_ = np.array([p.center[:] for p in q_.polygons]); pa = np.array([p.area for p in q_.polygons])[:, None]
    if ((pn * pa)[:, 1].sum() if 'Banner' in n_ else ((pn * pa)[:, :2] * (pc_ - pc_.mean(0))[:, :2]).sum()) < 0: q_.flip_normals(); print('turned', n_)
bpy.data.objects.remove(body); print('HIGH', len(bpy.data.objects), sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
