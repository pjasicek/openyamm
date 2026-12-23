"""Step 1g: the whole detailed figure in one file: work/high.blend."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
bpy.data.objects.remove(body)
def take(f, names=None):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if (names is None and n != 'Body') or (names and n in names)]
    for o in b.objects: sc.collection.objects.link(o)
    return b.objects
for n, m in (('shirt', 'shirt'), ('vest', 'vest'), ('trousers', 'breeches')):
    o = take(f'cloth_{n}', [n])[0]; o.name = n.capitalize(); o.vertex_groups.clear(); o.data.materials.clear(); o.data.materials.append(mat(m))
for f in ('parts', 'head', 'hair', 'trim'): take(f)
for o in bpy.data.objects:                                 # one material per name after the merges
    if o.type == 'MESH':
        for s in o.material_slots:
            if s.material and s.material.name[:-4] in COL: s.material = mat(s.material.name[:-4])
def inside(name, covers, gap, where):
    """What lies under another garment stays at least gap below it."""
    o = bpy.data.objects[name]; dg = bpy.context.evaluated_depsgraph_get(); T_ = [BVHTree.FromObject(bpy.data.objects[c], dg) for c in covers]; v = np.array([x.co[:] for x in o.data.vertices]); n = 0
    for i in range(len(v)):
        if not where(v[i]): continue
        for t in T_:
            h = t.find_nearest(Vector(v[i]), .04)
            if h[0] is None: continue
            d = (Vector(v[i]) - h[0]).dot(h[1]); lat = (Vector(v[i]) - h[0] - h[1] * d).length
            if lat < .010 and d > -gap: v[i] = v[i] - np.array(h[1]) * (d + gap); n += 1
    o.data.vertices.foreach_set('co', v.ravel()); o.data.update(); print('inside', name, n)
for o in bpy.data.objects: o.select_set(False)
[inside('Shirt', ['Vest'], .0045, lambda p: abs(p[0]) < .185 and p[2] < 1.50) for _ in range(3)]
S_ = bpy.data.objects['Shirt']; v = np.array([x.co[:] for x in S_.data.vertices]); n = np.array([x.normal[:] for x in S_.data.vertices])      # sleeves: gathers above the cuff, long soft folds that sag from the shoulder
for s, k in (('.L', 1), ('.R', -1)):
    A, E_, B = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]; L1, L2 = np.linalg.norm(E_ - A), np.linalg.norm(B - E_); d1, d2 = (E_ - A) / L1, (B - E_) / L2; q = (v - E_) @ d2; l = np.where(q > 0, L1 + q, np.clip((v - A) @ d1, 0, L1)); m = v[:, 0] * k > A[0] * k + .02
    c = np.where((q > 0)[:, None], E_ + np.outer(q, d2), A + np.outer((v - A) @ d1, d1)); r = v - c; x = np.cross(d2, (0, -1, 0)); x /= np.linalg.norm(x); y = np.cross(d2, x); an = np.arctan2(r @ y, r @ x); e = L1 + L2 - l
    p_ = 7 * an + 1.1 * np.sin(2 * an + k) + .9 * np.sin(6 * l + 2 * k); lo = np.sign(np.cos(p_)) * np.abs(np.cos(p_)) ** .8; wl = ss(.06, .30, l) * ss(.022, .075, e); amp = .0045 + .0085 * ss(.30, .10, e)      # seven long folds from the shoulder, deepest where the cuff gathers them
    ga = np.sin(21 * an + 2.2 * np.sin(2 * an + k) + 4 * e) + .4 * np.sin(33 * an + 1); w = ss(.030, .050, e) * ss(.13, .06, e); sag = np.sin(4 * an - 9 * l + 1.3 * k) * ss(.05, .16, l) * ss(.05, .16, e)
    v[m] += (n * (amp * lo * wl + .0030 * ga * w + .0022 * sag)[:, None])[m]
    r = v - c; rr = np.linalg.norm(r, axis=1); lim = np.interp(e, [.030, .047, .060], [.0288, .0292, .09]); f = np.minimum(1, lim / np.maximum(rr, 1e-6)); v[m] = (c + r * f[:, None])[m]      # the gathered end stays inside the cuff
S_.data.vertices.foreach_set('co', v.ravel()); S_.data.update()
t_ = bpy.data.objects['Trousers']; bm = bmesh.new(); bm.from_mesh(t_.data); bmesh.ops.delete(bm, geom=[x for x in bm.verts if x.co.z > 1.072], context='VERTS'); bm.to_mesh(t_.data); bm.free()
# the vest's armholes get a turned-in edge
v = bpy.data.objects['Vest']; bm = bmesh.new(); bm.from_mesh(v.data); bm.normal_update(); e = [e for e in bm.edges if e.is_boundary and abs((e.verts[0].co.x + e.verts[1].co.x) / 2) > .13 and e.verts[0].co.z > 1.18]; nv = {x: x.normal.copy() for y in e for x in y.verts}
ln_ = {}
for y in e: a_, b_ = y.verts; ln_.setdefault(a_, []).append(b_); ln_.setdefault(b_, []).append(a_)
for _ in range(12): nv = {x: (nv[x] * 2 + sum((nv[y] for y in ln_[x]), Vector())).normalized() for x in nv}      # an even lip
r = bmesh.ops.extrude_edge_only(bm, edges=e); new = [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]; old = list(nv)
for x in new: o_ = min(old, key=lambda y: (y.co - x.co).length); x.co -= nv[o_] * .009
bm.to_mesh(v.data); bm.free()
# straighter legs: a little less cloth round the thigh, as in the sprite
for n_ in ('Trousers', 'Pocket', 'Pocket_flap'):
    if n_ not in bpy.data.objects: continue
    o = bpy.data.objects[n_]; v = np.array([x.co[:] for x in o.data.vertices])
    for s, k in (('.L', 1), ('.R', -1)):
        a, b = J['upperleg01' + s][0], J['lowerleg01' + s][0]; t = (v[:, 2] - a[2]) / (b[2] - a[2]); c = a + np.outer(t, b - a); m = v[:, 0] * k > 0; f = 1 - .09 * ss(.52, .86, v[:, 2]) * ss(.97, .86, v[:, 2]); keep = ss(.0, .035, v[:, 0] * k); f = 1 - (1 - f) * keep; v[m, :2] = (c[:, :2] + (v[:, :2] - c[:, :2]) * f[:, None])[m]
    o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
# the crotch: the cloth is puckered there between the legs, and a pucker tears open when he runs
o = bpy.data.objects['Trousers']; bm = bmesh.new(); bm.from_mesh(o.data); fw = [(x, float(math.exp(-(max(0, abs(x.co.x) - .015) / .018) ** 2) * ss(.70, .76, np.array(x.co.z)) * ss(.94, .88, np.array(x.co.z)))) for x in bm.verts if abs(x.co.x) < .06 and .70 < x.co.z < .94 and not x.is_boundary]; fw = [(x, w_) for x, w_ in fw if w_ > .02]
for _ in range(80):
    q_ = [x.co.lerp(sum((e.other_vert(x).co for e in x.link_edges), Vector()) / len(x.link_edges), w_ * .7) for x, w_ in fw]
    for (x, _w), c_ in zip(fw, q_): x.co = c_
bm.to_mesh(o.data); bm.free()
# the trousers' waist fits inside the belt and the skirt: a largest radius per direction and height, even across the slits
from mathutils.bvhtree import BVHTree
T_ = [BVHTree.FromPolygons([x.co[:] for x in bpy.data.objects[n].data.vertices], [p.vertices[:] for p in bpy.data.objects[n].data.polygons]) for n in ('Belt', 'Skirt_front', 'Skirt_back')]; na, zs = 120, np.arange(.93, 1.08, .008); LIM = np.full((len(zs), na), np.nan)
for i, z in enumerate(zs):
    for k in range(na):
        a = k * 2 * math.pi / na; h = [t.ray_cast(Vector((0, -.022, z)), Vector((math.cos(a), math.sin(a), 0)), .4)[3] for t in T_]; h = [x for x in h if x]; LIM[i, k] = min(h) if h else np.nan
    m = np.isnan(LIM[i]); LIM[i, m] = np.interp(np.nonzero(m)[0], np.nonzero(~m)[0], LIM[i, ~m], period=na)
for _ in range(4): LIM = np.minimum(LIM, (np.roll(LIM, 1, 1) + np.roll(LIM, -1, 1) + LIM) / 3)
t_ = bpy.data.objects['Trousers']; v = np.array([x.co[:] for x in t_.data.vertices]); a = np.arctan2(v[:, 1] + .022, v[:, 0]) % (2 * math.pi) * na / (2 * math.pi); i = np.clip(((v[:, 2] - zs[0]) / .008).round().astype(int), 0, len(zs) - 1); lim = LIM[i, a.astype(int) % na] - .011; r_ = np.hypot(v[:, 0], v[:, 1] + .022); f = np.where(v[:, 2] > .935, np.minimum(1, lim / np.maximum(r_, .02)), 1); v[:, 0] *= f; v[:, 1] = (v[:, 1] + .022) * f - .022; t_.data.vertices.foreach_set('co', v.ravel()); t_.data.update(); print('trousers under the skirt: moved', int((f < 1).sum()), 'at most mm', round(1000 * float((r_ * (1 - f)).max()), 1))
print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
