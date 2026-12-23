"""Step 1h: the whole detailed figure in one file: work/high.blend."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
for f in ('torso', 'sleeve_L', 'sleeve_R', 'trousers', 'boots', 'head', 'sickle'):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if n != 'Body']
    for o in b.objects: sc.collection.objects.link(o)
    n = {o.name.split('.0')[0] for o in b.objects}
# one material of each name
for o in bpy.data.objects:
    if o.type == 'MESH':
        for s in o.material_slots:
            if s.material and s.material.name[-4:-3] == '.' and s.material.name[:-4] in COL: s.material = bpy.data.materials.get(s.material.name[:-4]) or mat(s.material.name[:-4])
# ---- the sleeves are set into the armholes of the blouse: their first rows run from its armhole line into the tube of the arm
BL_ = BVHTree.FromObject(bpy.data.objects['Blouse'], bpy.context.evaluated_depsgraph_get()); XA = .164
for s, k in (('.L', 1), ('.R', -1)):
    o = bpy.data.objects['Sleeve' + s]; R, S_ = o['grid'][:2]; v = np.array([x.co[:] for x in o.data.vertices]); g = v[:R * S_].reshape(R, S_, 3); el = J['lowerarm01' + s][0]; e = int(np.linalg.norm(g[:int(o['outer'])].mean(1) - el, axis=1).argmin()); R0 = int(.42 * e); q = g[R0] - g[R0].mean(0); c0 = Vector((k * XA, -.016, 1.215)); T_ = np.empty((S_, 3)); D_ = np.empty((S_, 3)); d_ = np.empty(S_)
    for j in range(S_):
        D_[j] = q[j] * [0, 1, 1] / np.linalg.norm(q[j][1:]); h = BL_.ray_cast(c0, Vector(D_[j])); assert h[0] is not None; d_[j] = h[3]
    for _ in range(6): d_ = .5 * d_ + .25 * (np.roll(d_, 1) + np.roll(d_, -1))
    T_ = np.array(c0) + D_ * d_[:, None]; t = np.arange(R0 + 1) / R0; a = 1 - ss(0, 1, t); w = g[:R0 + 1] + (T_ - g[0])[None] * a[:, None, None]
    for _ in range(40): z = w.copy(); z[1:-1] = .4 * w[1:-1] + .15 * (w[:-2] + w[2:] + np.roll(w, 1, 1)[1:-1] + np.roll(w, -1, 1)[1:-1]); w = z
    w = w + D_[None] * (np.interp(t, [0, .10, .5, 1], [-.0090, .0040, .0020, 0])[:, None] - .0030 * np.interp(t, [0, .10, .5, 1], [0, 1, .5, 0])[:, None] * ss(-.6, -.95, D_[:, 2])[None])[..., None]; g[:R0 + 1] = w; v[:R * S_] = g.reshape(-1, 3); o.data.vertices.foreach_set('co', v.astype('f4').ravel()); o.data.update(); print('armhole', s, 'radius mm', (d_.min() * 1000).round(), (d_.max() * 1000).round(), 'moved', (np.linalg.norm(T_ - np.array(c0) - D_ * d_[:, None], axis=1).max()))
# ---- hands: from the forearm on, the arm itself stays inside the wide sleeve
for s, k in (('.L', 1), ('.R', -1)):
    me = body.data.copy(); o = bpy.data.objects.new('Hand' + s, me); sc.collection.objects.link(o); e, w = J['lowerarm01' + s][0], J['wrist' + s][0]; d = (w - e) / np.linalg.norm(w - e); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (f.calc_center_median().x * k > .27 and (np.array(f.calc_center_median()) - w) @ d > -.17)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = 2; bpy.ops.object.modifier_apply(modifier='s'); o.data.materials.clear(); o.data.materials.append(mat('skin'))
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
# ---- the sickle in her fist (frame: y up the handle, x to the knuckles = the edge side)
G = {k: np.array(v) for k, v in json.loads((P / 'work/grip.json').read_text()).items()}; un = lambda v: v / np.linalg.norm(v); F = un(G['along']); T = un(G['axis'] - F * (G['axis'] @ F)); N = np.cross(T, F); M = np.c_[F, T, np.cross(F, T)]; print('grip', G['centre'].round(3), 'edge side', F.round(2), 'blade', T.round(2), 'palm', G['palm'].round(2), 'N', N.round(2))
for n in ('Sickle', 'Sickle_low'):
    o = bpy.data.objects[n]; v = np.array([x.co[:] for x in o.data.vertices]) @ M.T + G['centre']; o.data.vertices.foreach_set('co', v.astype('f4').ravel()); o.data.update()
bpy.data.objects['Sickle_low'].hide_render = True; bpy.data.objects['VestPlain'].hide_render = True; bpy.data.objects.remove(body)
print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), sorted(o.name for o in bpy.data.objects if not any(x in o.name for x in ('stud', 'lace', 'Eyelet', 'Lace', 'Toggle')))); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
