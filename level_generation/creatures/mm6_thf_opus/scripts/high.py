"""Step 1f: the whole detailed figure in one file, work/high.blend (the source of the bake and of the head pictures)."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
sys.path.insert(0, str(P / 'scripts')); import cloakmesh as cm
bpy.data.objects.remove(body); D = np.load(P / 'work/drape.npz'); G = cm.smooth_sheet(D['x'].astype(float), D['ix']); m_ = D['ix'].ravel() >= 0; SX = np.zeros((D['ix'].max() + 1, 3)); SX[D['ix'].ravel()[m_]] = G.reshape(-1, 3)[m_]
def soft(me, n):
    o = bpy.data.objects.new('t', me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = n; bpy.ops.object.modifier_apply(modifier='s'); return o
for name in ('Cloak', 'Hood'):
    if name == 'Cloak': UV, F, T = cm.pattern(110, np.linspace(0, 1, 110), np.linspace(0, 1, 200), 22); I, W_ = cm.weights(D['ix'], UV[:, 0], UV[:, 1]); X = (SX[I] * W_[..., None]).sum(1); c = np.array([0, 0, 1.])
    else:
        H = np.load(P / 'work/hood.npz'); p_, q_ = np.r_[np.linspace(-.14, 0, 14)[:-1], np.linspace(0, 1, 130)], np.linspace(0, 1, 241); HX = cm.hood_at(H, p_, q_); R, S = HX.shape[:2]; ix = np.arange(R * S).reshape(R, S); ix[-1, S // 2 + 1:] = ix[-1, :S // 2][::-1]; ix[:13, -1] = ix[:13, 0]; Q = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); us = np.unique(Q); re = -np.ones(R * S, int); re[us] = np.arange(len(us)); F = re[Q]; X = HX.reshape(-1, 3)[us]; c = np.array([0, -.03, 1.6])
    a = X[F]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); r = (a.mean(1) - c) * [1, 1, 0]; F = F if (n * r).sum() > 0 else F[:, ::-1]; F = [list(dict.fromkeys(f)) for f in F.tolist()]; LAST.clear(); o = obj(name, X, [f for f in F if len(f) > 2], 'cloak'); bpy.context.view_layer.objects.active = o; m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 8 if name == 'Cloak' else 5; bpy.ops.object.modifier_apply(modifier='s')
    if name == 'Cloak': co = np.array([v.co[:] for v in o.data.vertices]); no = np.array([v.normal[:] for v in o.data.vertices]); o.data.vertices.foreach_set('co', (co + no * cm.folds(UV)[:, None]).astype('f4').ravel()); o.data.update()
    o.data.materials.append(mat('lining')); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .005; m.offset = -1; m.material_offset = 1; m.material_offset_rim = 0; bpy.ops.object.modifier_apply(modifier='t')
    for p in o.data.polygons: p.use_smooth = True
for f in ('parts', 'head', 'hair'):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if not n.endswith('_low')]
    for o in b.objects: sc.collection.objects.link(o)
for o in bpy.data.objects:
    if o.type == 'MESH':
        for s in o.material_slots:
            if s.material and s.material.name[:-4] in COL: s.material = mat(s.material.name[:-4])
print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), len(bpy.data.objects)); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
