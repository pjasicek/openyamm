"""Step 1c: vest and trousers as detailed sheets. Cut coarsely from the suit, simulated as cloth over the body, then cut to their ragged
outline (isocut), so every torn edge is a clean line. Writes work/cloth_<name>.blend ('Vest' or 'Trousers', one-sided).  Args: vest | trousers"""
OPEN = 'suit.blend'; exec(open(__file__.replace('cloth.py', 'helpers.py')).read()); which = sys.argv[sys.argv.index('--') + 1]
o = bpy.data.objects['Suit']; me = o.data; ST = tree(o); YC = -.005
def rad_at(th, z):                                         # outside radius of the trunk at an angle (0 = front, + = his left)
    d = Vector((math.sin(th), -math.cos(th), 0)); c = Vector((0, YC, z)); h = ST.ray_cast(c + d * .27, -d); return .27 - h[3] if h[0] else .15      # from inside the arms
def bis(bm, p, n, where=lambda c: True):
    n = Vector(n).normalized(); p = Vector(p); fs = [f for f in bm.faces if where(f.calc_center_median())]; g = set(fs)
    for f in fs: g.update(f.verts); g.update(f.edges)
    bmesh.ops.bisect_plane(bm, geom=list(g), dist=1e-5, plane_co=p, plane_no=n); bmesh.ops.delete(bm, geom=[f for f in bm.faces if where(f.calc_center_median()) and (f.calc_center_median() - p).dot(n) > 0], context='FACES')
def main_piece(bm):
    seen = set(); isl = []
    for f in bm.faces:
        if f in seen: continue
        st = [f]; seen.add(f); c = []
        while st:
            a = st.pop(); c.append(a)
            for e in a.edges:
                for b in e.link_faces:
                    if b not in seen: seen.add(b); st.append(b)
        isl.append(c)
    isl.sort(key=len)
    for c in isl[:-1]: bmesh.ops.delete(bm, geom=c, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm = bmesh.new(); bm.from_mesh(me); XL = lambda z: float(np.interp(z, [1.30, 1.345, 1.40, 1.46, 1.50], [.224, .216, .232, .262, .270]))
if which == 'vest':
    ZT = 1.04; bis(bm, (0, 0, ZT), (0, 0, -1)); bis(bm, (0, 0, 1.56), (0, 0, 1))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) > XL(f.calc_center_median().z) + .035], context='FACES'); main_piece(bm)
    for s, k in (('.L', 1), ('.R', -1)): pass
    # the skirt: rings below the waist that clear the hips
    ang = lambda v: math.atan2(v.co.x, -(v.co.y - YC)); H = {}; TH = np.radians(np.arange(-180, 181, 5)); prof = np.array([max(rad_at(t, z) for z in (.90, .93, .96, .99, 1.02)) for t in TH]); prof = np.convolve(np.r_[prof[-4:-1], prof, prof[1:4]], np.ones(7) / 7, 'valid')
    loop = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - ZT) < 1e-4 for v in e.verts)]
    for i in range(1, 27):
        r = bmesh.ops.extrude_edge_only(bm, edges=loop); vs = [q for q in r['geom'] if isinstance(q, bmesh.types.BMVert)]; loop = [q for q in r['geom'] if isinstance(q, bmesh.types.BMEdge) and all(abs(a.co.z - vs[0].co.z) < 1e-5 for a in q.verts)]; z = ZT - .010 * i
        for v in vs:
            t = ang(v); r0 = H.setdefault(round(t, 5), math.hypot(v.co.x, v.co.y - YC)); w = min(1, i / 8); w = w * w * (3 - 2 * w); q = r0 * (1 - w) + max(r0, np.interp(t, TH, prof)) * w + .0010 * i; v.co = (math.sin(t) * q, YC - math.cos(t) * q, z)
else: bis(bm, (0, 0, 1.085), (0, 0, 1)); bis(bm, (0, 0, .285), (0, 0, -1)); main_piece(bm)
if which == 'vest':                                        # hangs straight from the ribs to the hips instead of following the waist
    ZE = np.arange(.88, 1.301, .02); TE = np.radians(np.arange(-180, 181, 6)); E = np.array([[rad_at(t, z) + .016 * float(ss(1.12, 1.02, z)) for z in ZE] for t in TE])
    for i in range(len(E)):                                # upper hull over height
        q = E[i].copy()
        for a_ in range(len(ZE)):
            for b_ in range(a_ + 2, len(ZE)): l_ = np.linspace(E[i][a_], E[i][b_], b_ - a_ + 1); q[a_:b_ + 1] = np.maximum(q[a_:b_ + 1], l_)
        E[i] = q
    E[:-1] = sum(np.roll(E[:-1], k_, 0) for k_ in (-2, -1, 0, 1, 2)) / 5; E[-1] = E[0]
    for v in bm.verts:
        if v.co.z < 1.30:
            t = ang(v); i = min(int((t + math.pi) / math.radians(6)), len(TE) - 2); f_ = (t - TE[i]) / (TE[i + 1] - TE[i]); r0 = math.hypot(v.co.x, v.co.y - YC); w = .85 * float(ss(1.30, 1.18, v.co.z)); q = r0 * (1 - w) + max(r0 if v.co.z > ZT else 0, np.interp(v.co.z, ZE, E[i]) * (1 - f_) + np.interp(v.co.z, ZE, E[i + 1]) * f_ + .05 * max(0, ZT - v.co.z)) * w; v.co = (math.sin(t) * q, YC - math.cos(t) * q, v.co.z)
bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o.name = which.capitalize(); app(o, 'SUBSURF', levels=1); me = o.data; v = vco(me); n = vno(me)
if n[:, 1][v[:, 1] > .05].mean() < 0: me.flip_normals(); n = vno(me)
x, y, z = v.T; th = np.arctan2(x, -(y - YC)); rng = np.random.default_rng(5)
if which == 'vest':
    out = .010 + .004 * ss(1.40, 1.15, z); out += .006 * gau(np.abs(x) - .235, .05) * ss(1.36, 1.45, z)
    pin = ss(1.415, 1.455, z) * .98; grow = -.022
else:
    lz = J['lowerleg01.L'][0][2]; out = .010 + .020 * ss(1.03, .92, z) + .007 * ss(.80, .55, z); pin = ss(1.035, 1.062, z); grow = -.07
v0 = v + n * out[:, None] + n * rng.normal(0, .0006, len(v))[:, None]
if which == 'trousers':                                    # gathered under the cord: small pleats that open below it; the crotch hangs a little
    g = ss(.90, 1.02, z) * ss(1.09, 1.05, z); v0 += n * (.0080 * g * (np.sin(26 * th + 1.5 * np.sin(3 * th)) * .6 + np.sin(17 * th + 1) * .4))[:, None]; v0[:, 2] -= .018 * gau(x, .05) * ss(.99, .90, z) * ss(.70, .85, z)
if which == 'trousers':                                    # below the knee the legs are straight loose tubes, wider than the calf
    for k, sd_ in ((1, '.L'), (-1, '.R')):
        a, b = J['lowerleg01' + sd_][0], J['foot' + sd_][0]; m = (x * k > 0) & (z < a[2] + .10); c = a + np.outer((a[2] - v0[m, 2]) / (a[2] - b[2]), b - a); c[:, 1] -= .004; d = v0[m] - c; d[:, 2] = 0; r_ = np.linalg.norm(d, axis=1); ph = np.arctan2(d[:, 0], d[:, 1]); kn = np.abs(v0[m, 2] - a[2] - .03) < .025; T_ = np.linspace(-math.pi, math.pi, 37); Rk = np.array([r_[kn & (np.abs((ph - t + math.pi) % (2 * math.pi) - math.pi) < .3)].max() for t in T_]); w = ss(a[2] + .07, a[2] - .03, v0[m, 2]); q = np.maximum(r_, np.interp(ph, T_, Rk) * (1.0 - .17 * ss(a[2] + .02, a[2] - .14, v0[m, 2]))); q = r_ * (1 - w) + q * w; v0[m] = c + d / r_[:, None] * q[:, None] + np.c_[0 * q, 0 * q, 0 * q]
setco(me, v0); gp = o.vertex_groups.new(name='pin')
for i in np.nonzero(pin > 0)[0]: gp.add([int(i)], float(pin[i]), 'REPLACE')
col = body
if which == 'vest':                                        # over the trousers: a thicker hip to rest on
    c = vco(body.data); setco(body.data, c + vno(body.data) * (.018 * ss(1.14, 1.02, c[:, 2]) * (np.abs(c[:, 0]) < .26))[:, None])
col.modifiers.new('col', 'COLLISION'); col.collision.thickness_outer = .005; col.collision.cloth_friction = 4
cl = o.modifiers.new('cloth', 'CLOTH'); st = cl.settings; st.quality = 7; st.mass = .30; st.tension_stiffness = st.compression_stiffness = 24; st.shear_stiffness = 14; st.bending_stiffness = .8 if which == 'vest' else .5
st.tension_damping = st.compression_damping = 12; st.shear_damping = 9; st.bending_damping = 1.0; st.air_damping = 2; st.vertex_group_mass = 'pin'; st.pin_stiffness = 1; st.shrink_min = 0; st.shrink_max = 0
gs = o.vertex_groups.new(name='grow'); w = .5 + .5 * ss(1.30, 1.0, z) if which == 'vest' else np.clip(.4 + .9 * ss(.95, .55, z), 0, 1)
for i, q in enumerate(w): gs.add([i], float(q), 'REPLACE')
o.shape_key_add(name='Basis'); ky = o.shape_key_add(name='big'); ex = .085 * ss(1.38, 1.15, z) if which == 'vest' else .15 * ss(1.02, .80, z) * (1 - .75 * ss(.60, .42, z)); lx = .035 if which == 'vest' else .05      # the cloth is cut larger than the shape it starts in, so it falls into folds
if which == 'vest': C_ = np.c_[0 * x, 0 * x + YC, z]
else:
    C_ = np.zeros_like(v0); C_[:, 2] = z
    for k, sd_ in ((1, '.L'), (-1, '.R')): a, b = J['upperleg01' + sd_][0], J['lowerleg01' + sd_][0]; m = x * k > 0; C_[m, :2] = (a + np.outer((a[2] - z[m]) / (a[2] - b[2]), b - a))[:, :2]
big = v0 + (v0 - C_) * ex[:, None]; zt = 1.40 if which == 'vest' else .98; big[:, 2] = v0[:, 2] - lx * np.maximum(0, zt - v0[:, 2]); ky.data.foreach_set('co', big.astype('f4').ravel()); st.rest_shape_key = ky; ky.value = 0
cs = cl.collision_settings; cs.use_collision = True; cs.distance_min = .004; cs.collision_quality = 3; cs.use_self_collision = True; cs.self_distance_min = .0012      # well under the edge length: at 4 mm the self-collision pulled the cloth together (simtest.py); cs.self_friction = 5
N = 80; sc.frame_start = 1; sc.frame_end = N; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = N
for f in range(1, N + 1): sc.frame_set(f); bpy.context.view_layer.update()
ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); new = bpy.data.meshes.new_from_object(ev); o.modifiers.clear(); o.vertex_groups.clear(); o.shape_key_clear(); o.data = new; me = new; v2 = vco(me); print(which, len(v2), 'moved mm mean/max', (np.linalg.norm(v2 - v0, axis=1).mean() * 1000).round(1), (np.linalg.norm(v2 - v0, axis=1).max() * 1000).round(1), 'z', v2[:, 2].min().round(3), v2[:, 2].max().round(3))
e, cnt = nbrs(me); bd = boundary(me); v2 = relax(v2, e, cnt, 4, keep=bd)
setco(me, v2); np.savez(P / f'work/cloth_{which}_raw.npz', v=v2, v0=v0, th=th)
for a in me.attributes:
    pass
at = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', v0.astype('f4').ravel()); me.materials.clear(); me.materials.append(mat(which)); [setattr(p, 'use_smooth', True) for p in me.polygons]
bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/cloth_{which}.blend'))
