# Shared by facelab.py and hair.py: masks on the MakeHuman face, finishing sculpt, eyeballs, tint for clay pictures.
FACE_MARKS = {'LIPU': 'mouth-upperlip-volume-incr', 'LIPL': 'mouth-lowerlip-volume-incr', 'NOSE': 'nose-volume-incr'}
def _target(data, n):
    f = next(data.glob(f'**/{n}.target*')); t = (gzip.open(f, 'rt') if f.suffix == '.gz' else open(f)).read(); return np.array([[float(x) for x in l.split()] for l in t.splitlines() if l.strip() and l[0] not in '#"'])
def marks(h, data):
    """Vertex groups on the base mesh from the reach of shape targets: they survive subdivision."""
    for g, n in FACE_MARKS.items():
        D = _target(data, n); m = np.linalg.norm(D[:, 1:], axis=1); vg = h.vertex_groups.new(name=g)
        for i, x in zip(D[:, 0], m / m.max()): vg.add([int(i)], float(x), 'REPLACE')
def ss_(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def skin_mesh(h, eye, lev=2):
    h.modifiers.new('s', 'SUBSURF').levels = lev; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(h.matrix_world)
    o = bpy.data.objects.new('Skin', me); bpy.context.scene.collection.objects.link(o); z0 = eye['L'][2] - .30
    for g in h.vertex_groups:
        if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < z0], context='VERTS'); bm.to_mesh(me); bm.free(); me.materials.clear()
    for p in me.polygons: p.use_smooth = True
    return o
def group(o, n):
    w = np.zeros(len(o.data.vertices)); g = o.vertex_groups.get(n)
    if g:
        for v in o.data.vertices:
            for e in v.groups:
                if e.group == g.index: w[v.index] = e.weight
    return w
def reshape(co, eye, T):
    """Face outline after the master, on any mesh of this head (base or subdivided): narrower jaw and chin, shorter lower face, slimmer neck. Units: pupil distance."""
    co = co.copy(); u = eye['L'][0] - eye['R'][0]; c = (eye['L'] + eye['R']) / 2; z = (co[:, 2] - c[2]) / u; x = np.abs(co[:, 0]) / u; y = (co[:, 1] - c[1]) / u; K = T['face']
    q = np.interp(z, *zip(*K['jaw'])); in_ = K['jaw_in']; f = ss_(1.9, .9, y)                              # share of the width kept beyond in_, less far back
    x2 = np.where(x > in_, in_ + (x - in_) * (1 - (1 - q) * f), x); co[:, 0] = np.sign(co[:, 0]) * x2 * u; k = ss_(-.55, -1.75, z) * ss_(1.3, .3, y) * ss_(-3.2, -2.1, z); co[:, 2] += k * K['short'] * u; return co
LID0 = dict(half=.215, up=.092, low=.078, tilt=.020, skew=0., pow=.75, lpow=.75)       # the eye opening of the base head, in pupil distances
LID = dict(half=.215, up=.064, low=.070, tilt=.028, skew=-.12, pow=.66, lpow=.80)       # after the master: the upper lid lies over the top of the iris, highest towards the nose; the lower lid is flat and lowest towards the temple
def rims(t, L):
    """Height of the upper and lower lid edge over the eye's centre along t."""
    a = np.maximum(1 - np.clip(t, -1, 1) ** 2, 0); b = L['tilt'] * np.clip(t, -1.3, 1.3); return b + L['up'] * a ** L['pow'] * (1 + L['skew'] * t), b - L['low'] * a ** L['lpow'] * (1 - L['skew'] * t)
def lid(eye, s, X, Z):
    """Along (-1 inner .. 1 outer) and height above the upper lid's edge, in pupil distances."""
    u = eye['L'][0] - eye['R'][0]; e = eye[s]; k = 1 if s == 'L' else -1; t = (X - e[0]) * k / u / LID['half']; return t, (Z - e[2]) / u - rims(t, LID)[0]
def close_lids(co, eye):
    """The lids turn about the eye's own axis until their edges lie on the wanted curves: they stay on the ball and keep their thickness."""
    u = eye['L'][0] - eye['R'][0]; co = co.copy()
    for s, k in (('L', 1), ('R', -1)):
        e = eye[s]; t = (co[:, 0] - e[0]) * k / u / LID0['half']; h = (co[:, 2] - e[2]) / u; a0, b0 = rims(t, LID0); a1, b1 = rims(t, LID); m = np.clip((h - b0) / np.maximum(a0 - b0, 1e-3), 0, 1)
        d = (a1 - a0) * m + (b1 - b0) * (1 - m); d *= np.exp(-(np.maximum(h - a0, 0) / .115) ** 2) * np.exp(-(np.maximum(b0 - h, 0) / .10) ** 2) * ss_(1.75, 1.0, np.abs(t)) * (co[:, 1] < e[1] + .004)
        q = co - e; rr = np.hypot(q[:, 1], q[:, 2]); g = d * u / np.maximum(rr, .010); c, n = np.cos(g), np.sin(g); co[:, 1] = e[1] + q[:, 1] * c + q[:, 2] * n; co[:, 2] = e[2] - q[:, 1] * n + q[:, 2] * c
    return co
def sculpt(o, eye, T):
    """Fine forms only the detailed mesh can hold: a lid crease over a full upper lid, a soft rim of the lips."""
    u = eye['L'][0] - eye['R'][0]; me = o.data; co = close_lids(np.array([v.co[:] for v in me.vertices]), eye); me.vertices.foreach_set('co', co.ravel()); me.update(); no = np.array([v.normal[:] for v in me.vertices]); d = np.zeros(len(co)); fr = (co[:, 1] < eye['L'][1] + .012)
    for s in 'LR':
        t, h = lid(eye, s, co[:, 0], co[:, 2]); w = ss_(-1.12, -.75, t) * ss_(1.35, .85, t) * fr; c = .060 - .012 * np.abs(t); K = T['face']; d += w * (-K['crease'] * np.exp(-((h - c) / .013) ** 2) + K['lid'] * np.exp(-((h - c * .45) / .020) ** 2) + K['lid'] * .8 * np.exp(-((h - c - .035) / .028) ** 2))
    co += no * d[:, None]; ed = np.array(me.edge_keys); n_ = np.bincount(ed.ravel(), minlength=len(co))[:, None]; q = (co - (eye['L'] + eye['R']) / 2) / u; x = np.abs(q[:, 0])       # cheeks: one soft plane from the lower lid to the jaw
    w = ss_(.24, .42, x) * ss_(1.15, .85, x) * ss_(-.19, -.36, q[:, 2]) * ss_(-1.25, -.9, q[:, 2]) * fr_(q); w = (w * T['face']['cheek'])[:, None]
    for _ in range(T['face']['cheek_it']): a = np.zeros_like(co); np.add.at(a, ed[:, 0], co[ed[:, 1]]); np.add.at(a, ed[:, 1], co[ed[:, 0]]); co += w * .5 * (a / n_ - co)
    k = np.exp(-((x - .55) / .22) ** 2 - ((q[:, 2] + .55) / .26) ** 2) * fr_(q); co += no * (k * T['face']['full'])[:, None]; me.vertices.foreach_set('co', co.ravel()); me.update(); return {}
def fr_(q): return ss_(1.2, .8, q[:, 1])
def eye_radius(bv, eye, s):
    """The skin closes the socket behind the ball: the ball is just larger than that, about the eye's own centre."""
    u = eye['L'][0] - eye['R'][0]; d = []
    for a in np.linspace(-.5, .5, 9):
        for b in np.linspace(-.045, .045, 7):
            x, z = eye[s][0] + a * LID['half'] * u, eye[s][2] + b * u; h = bv.ray_cast(Vector((x, eye[s][1] - .06, z)), Vector((0, 1, 0)), .08)
            if h[0]: d.append((h[0] - Vector(eye[s])).length)
    d = np.sort(d); print('socket', s, d.min().round(4), np.median(d).round(4), d.max().round(4)); return float(np.percentile(d, 95)) + .0004
def eyeballs(o, eye, T):
    bv = BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]); E = {}
    for s in 'LR':
        r = eye_radius(bv, eye, s); bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=r, location=(0, 0, 0)); b = bpy.context.object; b.name = 'Eye.' + s; b.data.transform(__import__('mathutils').Matrix.Translation(eye[s])); E[s] = b; print('eye', s, eye[s].round(4), 'r', round(r, 4))
        for p in b.data.polygons: p.use_smooth = True
    return E
SKIN, LIP, BROW = (.78, .50, .37), (.68, .36, .30), (.22, .13, .09)
def tint(o, E, eye, png, n=768, half=.11):
    """Front-projected colours for clay pictures: skin, lips, brows, iris and pupil. Pixel size 2 * half / n about the middle between the eyes."""
    from mathutils.kdtree import KDTree
    co = np.array([v.co[:] for v in o.data.vertices]); no = np.array([v.normal[:] for v in o.data.vertices]); lip = np.maximum(group(o, 'LIPU'), group(o, 'LIPL')); c = (eye['L'] + eye['R']) / 2; ipd = eye['L'][0] - eye['R'][0]
    k = np.nonzero((no[:, 1] < -.1) & (co[:, 1] < c[1] + .02))[0]; t = KDTree(len(k))
    for i in k: t.insert((co[i, 0], 0, co[i, 2]), i)
    t.balance(); x = (np.arange(n) + .5) / n * 2 * half - half; img = np.ones((n, n, 4)); img[..., :3] = SKIN
    for r in range(n):
        z = c[2] + x[r]
        for q in range(n):
            if abs(x[q]) < .045 and -.095 < x[r] < -.04:
                m = sum(lip[i] / (d + 1e-4) for _, i, d in t.find_n((x[q], 0, z), 3)) ; w = sum(1 / (d + 1e-4) for _, i, d in t.find_n((x[q], 0, z), 3)); w_ = 0.; img[r, q, :3] = np.array(SKIN) * (1 - w_) + np.array(LIP) * w_
    X, Z = np.meshgrid(x, x); a_, b_ = group(o, 'LIPU'), group(o, 'LIPL'); mw = np.minimum(a_, b_); mz = float((co[:, 2] * mw).sum() / mw.sum()) if mw.sum() else c[2] - 1.07 * ipd; mz += .042 * ipd; s_ = np.clip(np.abs(X) / ipd / .375, 0, 1); zz = (Z + c[2] - mz) / ipd; up_ = .150 * (1 - s_ ** 2.2) ** .9 - .022 * np.exp(-(X / ipd / .045) ** 2); lo_ = -.185 * (1 - s_ ** 2.4) ** .8; w_ = ss_(.012, -.012, zz - up_) * ss_(-.012, .012, zz - lo_) * (1 - ss_(.35, .38, np.abs(X) / ipd)); img[..., :3] = img[..., :3] * (1 - w_[..., None]) + np.array(LIP) * w_[..., None]
    w_ = np.exp(-((Z + c[2] - mz) / .0016) ** 2) * (1 - ss_(.34, .385, np.abs(X) / ipd)) * .8; img[..., :3] = img[..., :3] * (1 - w_[..., None]) + np.array(LIP) * .45 * w_[..., None]; w_ = np.exp(-((Z + c[2] - mz) / (.030 * ipd)) ** 2 - ((np.abs(X) / ipd - .375) / .030) ** 2) * .8; img[..., :3] = img[..., :3] * (1 - w_[..., None]) + np.array(LIP) * .45 * w_[..., None]; print('mouth line', round((mz - c[2]) / ipd, 3), 'half width', round(float(np.abs(co[(a_ + b_) > .3][:, 0]).max() / ipd), 3))
    for s, k_ in (('L', 1), ('R', -1)):
        e = eye[s] - c; u = (X * k_ - abs(e[0])) / (ipd / 2)       # brow: -0.75 (inner) .. 1.0 (outer), arched, tapering out
        zb = ipd * (.158 + .092 * np.cos((u - .32) * 1.38)); th = ipd * .040 * np.clip(1.15 - .75 * ss_(.1, 1.0, u), .2, 1); w_ = (1 - ss_(th * .7, th * 1.15, np.abs(Z - zb))) * ss_(-.62, -.45, u) * (1 - ss_(.72, .92, u)); img[..., :3] = img[..., :3] * (1 - .8 * w_[..., None]) + np.array(BROW) * .8 * w_[..., None]
        t, hh = lid(eye, s, X + c[0], Z + c[2]); w_ = np.exp(-((hh - .006) / .013) ** 2) * ss_(-1.05, -.8, t) * ss_(1.25, 1.0, t) * .85; img[..., :3] = img[..., :3] * (1 - w_[..., None]) + np.array(BROW) * .5 * w_[..., None]
        w_ = np.exp(-((hh - .062) / .009) ** 2) * ss_(-1.0, -.6, t) * ss_(1.2, .8, t) * .35; img[..., :3] *= 1 - w_[..., None]
    I = bpy.data.images.new('tint', n, n); I.colorspace_settings.name = 'sRGB'; I.pixels.foreach_set(img.astype(np.float32).ravel()); I.filepath_raw = str(png); I.file_format = 'PNG'; I.save(); J = bpy.data.images.new('eyetint', 256, 256); y, z = np.mgrid[0:256, 0:256] / 255 * 2 - 1; r = np.hypot(y, z); e_ = np.ones((256, 256, 4)); e_[..., :3] = (.86, .84, .80)
    ir = np.stack([.36 + .25 * r / .5, .42 + .25 * r / .5, .44 + .22 * r / .5], -1); w1 = (1 - ss_(.455, .50, r))[..., None]; ring = ((ss_(.38, .46, r)) * .45)[..., None]; e_[..., :3] = e_[..., :3] * (1 - w1) + ir * (1 - ring) * w1; w2 = (1 - ss_(.17, .21, r))[..., None]; e_[..., :3] = e_[..., :3] * (1 - w2) + .02 * w2; J.pixels.foreach_set(e_.astype(np.float32).ravel()); J.filepath_raw = str(png).replace('face_tint', 'eye_tint'); J.file_format = 'PNG'; J.save()
    dress(o, E, eye, I, J, half)
def paint(o, im, eye, kind, half=.11):
    """Clay pictures of any later mesh: the tint on its skin or eye material, other materials keep their colour."""
    c = (eye['L'] + eye['R']) / 2; m = bpy.data.materials.new('t'); m.use_nodes = True; nt = m.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; tx.extension = 'EXTEND'; nt.nodes.active = tx; me = o.data; me.materials[0] = m; uv = me.uv_layers.new(name='tint'); me.uv_layers.active = uv; q = np.array([v.co[:] for v in me.vertices]); g = eye['L' if q[:, 0].mean() > 0 else 'R']
    out_ = {l for p in me.polygons if max(q[i][1] for i in p.vertices) > c[1] + (.03 if abs(p.center[0]) > .032 or p.center[2] > c[2] - .05 else .06) or max(abs(q[i][0]) for i in p.vertices) > .1 or max(abs(q[i][2] - c[2]) for i in p.vertices) > .105 for l in p.loop_indices} if kind != 'eye' else set()
    for l in me.loops: v = q[l.vertex_index]; uv.data[l.index].uv = ((v[0] - g[0]) / .029 + .5, (v[2] - g[2]) / .029 + .5) if kind == 'eye' else ((v[0] - c[0]) / (2 * half) + .5, (v[2] - c[2]) / (2 * half) + .5) if l.index not in out_ else (.02, .02)
def dress(o, E, eye, I, J, half=.11):
    """Gives skin and eyes the tint pictures by a front projection (o, E: any mesh of this head)."""
    c = (eye['L'] + eye['R']) / 2
    for x, im in [(o, I)] + [(e, J) for e in E.values()]:
        m = bpy.data.materials.new('t'); m.use_nodes = True; nt = m.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; tx.extension = 'EXTEND'; nt.nodes.active = tx; b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); nt.links.new(tx.outputs['Color'], b.inputs['Base Color']); x.data.materials.clear(); x.data.materials.append(m); me = x.data; uv = me.uv_layers.new(name='t'); me.uv_layers.active = uv
        if im is I:
            for l in me.loops: v = me.vertices[l.vertex_index].co; u = ((v.x - c[0]) / (2 * half) + .5, (v.z - c[2]) / (2 * half) + .5); uv.data[l.index].uv = u if v.y < c[1] + .03 and abs(v.x) < .1 and abs(v.z - c[2]) < .105 else (.02, .02)
        else:
            q = np.array([v.co[:] for v in me.vertices]); g = eye['L' if q[:, 0].mean() > 0 else 'R']; r = .0145
            for l in me.loops: v = me.vertices[l.vertex_index].co; uv.data[l.index].uv = ((v.x - g[0]) / (2 * r) + .5, (v.z - g[2]) / (2 * r) + .5)
VIEW = {'front': (0, 0), 'tq': (45, 0), 'left': (90, 0), 'back': (180, 0), 'tqr': (-45, 0)}
def workbench(sc, tex=True):
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE' if tex else 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_shadows = False; sh.show_object_outline = False; sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1)
def camera(sc, at, az, size, res, png):
    cam = sc.camera or bpy.data.objects.new('c', bpy.data.cameras.new('c'))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = size; r = math.radians(az); d = Vector((math.sin(r), -math.cos(r), 0)); cam.location = Vector(at) + d * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x = sc.render.resolution_y = res; sc.render.filepath = png; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(png, check_existing=False); q = np.empty(res * res * 4, np.float32); im.pixels.foreach_get(q); return q.reshape(res, res, 4)[::-1]
# the head master: file, middle x, eye line y, pixels per pupil distance
MASTER = {'front': ('00_front.png', 632, 443, 167), 'tq': ('01_three_quarter.png', 752, 430, 151), 'left': ('02_profile.png', 640, 430, 160)}
def master_tile(P, v, res, size, ipd, dz):
    n, x0, y0, k = MASTER[v]; im = bpy.data.images.load(str(P / 'references_head' / n)); w, h = im.size; q = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(h, w, 4)[::-1]; m = np.arange(res) / res * size - size / 2; X = np.clip(x0 + m / ipd * k, 0, w - 1).astype(int); Y = np.clip(y0 + (m + dz) / ipd * k, 0, h - 1).astype(int); t = q[Y][:, X].copy(); t[..., :3] = t[..., :3] * t[..., 3:] + .15 * (1 - t[..., 3:]); t[..., 3] = 1; return t
def save(big, out):
    h, w = big.shape[:2]; I = bpy.data.images.new('o', w, h); I.pixels.foreach_set(big[::-1].astype(np.float32).ravel()); I.filepath_raw = out; I.file_format = 'PNG'; I.save()
def render_views(sc, eye, views, out, P, res=700, size=.24, dz=.045):
    workbench(sc); c = (eye['L'] + eye['R']) / 2; u = eye['L'][0] - eye['R'][0]; co = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in bpy.data.objects if o.name == 'Skin'])
    f = lambda zz: (lambda q: round((q[:, 0].max() - q[:, 0].min()) / u, 2))(co[(np.abs(co[:, 2] - (c[2] - zz * u)) < .0015) & (co[:, 1] < c[1] + (.055 if zz < 1 else .03))]); print('width at 0.5 1.0 1.27 1.48 below the eyes:', [f(x) for x in (.5, 1., 1.27, 1.48)], 'master - - 1.54 1.23')
    (P / 'work/tmp').mkdir(exist_ok=True); A = [camera(sc, (0, c[1] if v != 'left' else c[1], c[2] - dz), VIEW[v][0] * (-1 if v == 'tq' else 1), size, res, str(P / f'work/tmp/fl_{v}.png')) for v in views]; B = [master_tile(P, v, res, size, u, dz) for v in views]; save(np.concatenate([np.concatenate(B, 1), np.concatenate(A, 1)], 0), out)
