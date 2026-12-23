"""Step 1f: the whole detailed figure in one file: work/high.blend, the sword laid into the fist for the pictures (Sword_*)."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
bpy.data.objects.remove(body)
def take(f, names=None):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if names is None or n in names]
    for o in b.objects: sc.collection.objects.link(o)
    return b.objects
for f, n in (('cloth_trousers', 'Trousers'), ('cloth_sleeve', 'Sleeve')): take(f, [n.lower()])[0].name = n
bpy.data.objects['Trousers'].vertex_groups.clear(); bpy.data.objects['Sleeve'].vertex_groups.clear(); take('vest'); take('armour'); take('headgear'); take('skin')
# the trousers end inside the belt and inside the boots
t = bpy.data.objects['Trousers']; v = arr(t); k = v[:, 2] > 1.0; c = v[k].mean(0) * [1, 1, 0]; f = 1 - .05 * ss(1.0, 1.03, v[:, 2]); v[k, :2] = (c[:2] + (v[:, :2] - c[:2]) * f[:, None])[k]
for s in '.L', '.R':
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; m = (v[:, 0] * (1 if s == '.L' else -1) > 0) & (v[:, 2] < .50); u = (kn[2] - v[:, 2]) / (kn[2] - an[2]); c = kn + np.outer(u, an - kn); d = (v - c)[:, :2]; v[m, :2] = (c[:, :2] + d * (1 - .14 * ss(.485, .455, v[:, 2]))[:, None])[m]
setv(t, v)
def drop(name, fn):
    o = bpy.data.objects[name]; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if fn(f.calc_center_median(), f.normal)], context='FACES'); bmesh.ops.delete(bm, geom=[w for w in bm.verts if not w.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
drop('Vest', lambda c, n: c.z < 1.012)
def edge(name, z0): bm = bmesh.new(); bm.from_mesh(bpy.data.objects[name].data); e = np.array([w.co[:] for w in bm.verts if w.is_boundary and w.co.z > z0]); bm.free(); return e
def under(name, cover, margin, z0, where):                 # what a garment hides, more than a margin inside its edge
    B, E = bvh_of(bpy.data.objects[cover]), edge(cover, z0); drop(name, lambda c, n: where(c) and B.ray_cast(c - n * .003, n, .035)[0] is not None and np.linalg.norm(E - np.array(c), axis=1).min() > margin)
s_ = bpy.data.objects['Sleeve']; VB, sv, sn = bvh_of(bpy.data.objects['Vest']), arr(s_), nrm(s_); tk = np.array([VB.find_nearest(Vector(a))[3] < .022 and a[0] < .235 for a in sv]); setv(s_, sv - sn * (tk * .007)[:, None])      # tucked in at the armhole
k_ = bpy.data.objects['Skin']; SB, kv, kn = bvh_of(s_), arr(k_), nrm(k_); tk = np.array([a[0] > .09 and a[2] > 1.0 and SB.find_nearest(Vector(a), .03)[0] is not None for a in kv]); setv(k_, kv - kn * (tk * .012)[:, None]); EV = edge('Vest', 1.06)
sv = arr(s_); d_ = np.array([VB.find_nearest(Vector(a))[3] for a in sv]); e_ = dist_to(sv, EV); fl = np.maximum(np.maximum(np.where(d_ < e_ * .97, .024 - e_, .02), (d_ - .024) * 2), sv[:, 0] - .24); ed_ = np.array(s_.data.edge_keys); nb = np.bincount(ed_.ravel(), minlength=len(sv))
for _ in range(6): q_ = np.zeros(len(sv)); np.add.at(q_, ed_[:, 0], fl[ed_[:, 1]]); np.add.at(q_, ed_[:, 1], fl[ed_[:, 0]]); fl = .5 * fl + .5 * q_ / np.maximum(nb, 1)
isocut(s_.data, fl)                                        # one clean edge, 24 mm inside the vest
sv, sn = arr(s_), nrm(s_); e_ = dist_to(sv, EV); d_ = np.array([VB.find_nearest(Vector(a))[3] for a in sv]); setv(s_, sv - sn * (.009 * ss(.004, .018, e_) * ((d_ < e_ * .97) & (sv[:, 0] < .24)))[:, None])
kv, kn = arr(k_), nrm(k_); tk = np.array([a[2] > 1.0 and a[2] < 1.52 and VB.ray_cast(Vector(a - n * .003), Vector(n), .03)[0] is not None for a, n in zip(kv, kn)]); setv(k_, kv - kn * (tk * .005)[:, None])      # skin just inside the vest's edge stays under it when he moves
under('Skin', 'Sleeve', .016, 1.06, lambda c: c.x > 0 and c.z < 1.52)
print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); G = json.loads((P / 'work/grip.json').read_text()); y = np.array(G['axis']); x = np.array(G['along']); x = x - y * (x @ y); x /= np.linalg.norm(x); M = Matrix(np.block([[np.c_[x, y, np.cross(x, y)], np.array(G['centre'])[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]).tolist())
for o in take('sword'):
    if o.name == 'SwordLow': bpy.data.objects.remove(o); continue
    o.data.transform(M); o.name = 'Sword_' + o.name
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
