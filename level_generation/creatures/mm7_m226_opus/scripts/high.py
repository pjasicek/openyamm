"""Step 1f: the whole detailed figure in one file: work/high.blend."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
bpy.data.objects.remove(body)
def take(f, names=None):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if (names is None and n != 'Body' and not n.startswith('lo_')) or (names and n in names)]
    for o in b.objects: sc.collection.objects.link(o)
    return b.objects
for n, m in (('jerkin', 'green'), ('trousers', 'breeches')):
    o = take(f'cloth_{n}', [n])[0]; o.name = n.capitalize(); o.vertex_groups.clear(); o.data.materials.clear(); o.data.materials.append(mat(m))
for f in ('parts', 'head', 'hair'): take(f)
for o in bpy.data.objects:                                 # one material per name after the merges
    if o.type == 'MESH':
        for s in o.material_slots:
            if s.material and s.material.name[:-4] in COL: s.material = mat(s.material.name[:-4])
    o.select_set(False)
belt = np.array([v.co.z for v in bpy.data.objects['Belt'].data.vertices]); BM_ = (belt.min() + belt.max()) / 2
for n_, t in (('Jerkin', lambda z: z < BM_ - .010), ('Trousers', lambda z: z > BM_ + .012)):
    o = bpy.data.objects[n_]; bm = bmesh.new(); bm.from_mesh(o.data); print(n_, 'z', min(x.co.z for x in bm.verts), max(x.co.z for x in bm.verts), 'belt', belt.min(), belt.max()); bmesh.ops.delete(bm, geom=[x for x in bm.verts if t(x.co.z)], context='VERTS'); bm.to_mesh(o.data); bm.free()
# the crotch: the cloth is puckered there between the legs, and a pucker tears open when he runs
HZ = J['upperleg01.L'][0][2]; o = bpy.data.objects['Trousers']; bm = bmesh.new(); bm.from_mesh(o.data); fw = [(x, float(math.exp(-(max(0, abs(x.co.x) - .015) / .018) ** 2) * ss(HZ - .165, HZ - .125, np.array(x.co.z)) * ss(HZ + .02, HZ - .04, np.array(x.co.z)))) for x in bm.verts if abs(x.co.x) < .06 and HZ - .165 < x.co.z < HZ + .02 and not x.is_boundary]; fw = [(x, w_) for x, w_ in fw if w_ > .02]
for _ in range(25):
    q_ = [x.co.lerp(sum((e.other_vert(x).co for e in x.link_edges), Vector()) / len(x.link_edges), w_ * .7) for x, w_ in fw]
    for (x, _w), c_ in zip(fw, q_): x.co = c_
bm.to_mesh(o.data); bm.free()
# the trousers end inside the boots
for s_, k_ in (('L', 1), ('R', -1)):
    b_ = np.array([x.co[:] for x in bpy.data.objects[f'Boot.{s_}_cuff'].data.vertices]); top = b_[:, 2].max(); m_ = b_[:, 2] > top - .022; c_ = b_[m_].mean(0); rin = np.hypot(b_[m_, 0] - c_[0], b_[m_, 1] - c_[1]).min(); o = bpy.data.objects['Trousers']; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[x for x in bm.verts if x.co.x * k_ > 0 and x.co.z < top - .046], context='VERTS')
    for x in bm.verts:
        if x.co.x * k_ > 0 and x.co.z < top + .120:
            d = np.array([x.co.x - c_[0], x.co.y - c_[1]]); r_ = np.linalg.norm(d); lim = rin - .0030 + .050 * float(ss(top + .002, top + .120, x.co.z)) ** .8
            if r_ > lim: f_ = lim / r_; x.co.x, x.co.y = c_[0] + d[0] * f_, c_[1] + d[1] * f_
    bm.to_mesh(o.data); bm.free(); print('boot', s_, 'inner radius mm', round(1000 * rin, 1))
# nothing of jerkin and trousers comes through the belts
T_ = [BVHTree.FromObject(bpy.data.objects[n], bpy.context.evaluated_depsgraph_get()) for n in ('Belt', 'Hangbelt')]
for n_ in ('Jerkin', 'Trousers'):
    o = bpy.data.objects[n_]; v = np.array([x.co[:] for x in o.data.vertices]); k = 0; mx = 0
    for i in range(len(v)):
        if not belt.min() - .12 < v[i, 2] < belt.max() + .01 or abs(v[i, 0]) > .24: continue
        d = np.array([v[i, 0], v[i, 1] + .038, 0]); r = np.linalg.norm(d); d /= r; c = Vector((0, -.038, v[i, 2])); h = [t.ray_cast(c, Vector(d), .4)[3] for t in T_]; h = [x for x in h if x]
        if h and r > min(h) - .0010: m_ = r - min(h) + .0010; v[i, :2] -= d[:2] * m_; k += 1; mx = max(mx, m_)
    o.data.vertices.foreach_set('co', v.ravel()); o.data.update(); print(n_, 'under the belts: moved', k, 'at most mm', round(1000 * mx, 1))
exec((P / 'scripts/detail.py').read_text())
print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
