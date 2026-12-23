"""Step 1b: the mail shirt (what shows at the sides, on the shoulders and as short sleeves) and the skin that shows: arms, hands, legs. work/mail.blend"""
exec(open(__file__.replace('mail.py', 'helpers.py')).read())
def act(o):
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
def app(o, kind, **k):
    m = o.modifiers.new('m', kind)
    for a, b in k.items(): setattr(m, a, b)
    act(o); bpy.ops.object.modifier_apply(modifier='m')
def copy(name, m, sub=2):
    o = body.copy(); o.data = body.data.copy(); o.name = name; sc.collection.objects.link(o); o.modifiers.clear(); o.vertex_groups.clear(); o.data.materials.clear(); o.data.materials.append(mat(m))
    if sub: app(o, 'SUBSURF', levels=sub)
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
    return o
def keep(o, f):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[x for x in bm.faces if not f(x.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    isl, seen = [], set()                                  # one piece only
    for x in bm.faces:
        if x in seen: continue
        st, c = [x], []; seen.add(x)
        while st:
            y = st.pop(); c.append(y)
            for e in y.edges:
                for z in e.link_faces:
                    if z not in seen: seen.add(z); st.append(z)
        isl.append(c)
    for c in sorted(isl, key=len)[:-1]: bmesh.ops.delete(bm, geom=c, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def bis(o, co, no):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=Vector(co), plane_no=Vector(no)); bm.to_mesh(o.data); bm.free()
def limb(p, a, b): d = b - a; return (np.asarray(p) - a) @ d / (d @ d)
# ---- skin
for s, k in (('.L', 1), ('.R', -1)):
    sh, e, w = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]
    o = copy('Arm' + s, 'skin'); c0, c1 = sh + (e - sh) * .46, e + (w - e) * .26; bis(o, c0, e - sh); bis(o, c1, w - e); keep(o, lambda c: c.x * k > .17 and (np.array(c) - c0) @ (e - sh) > 0 and (np.array(c) - c1) @ (w - e) < 0 and c.z > .6)
    v = np.array([x.co[:] for x in o.data.vertices]); t = limb(v, sh, e); q = sh + np.outer(t, e - sh); o.data.vertices.foreach_set('co', (q + (v - q) * (1 - .21 * ss(.71, .60, t))[:, None]).ravel())      # thinner where the sleeve covers it
    o = copy('Hand' + s, 'skin'); c2 = e + (w - e) * .86; bis(o, c2, w - e); keep(o, lambda c: c.x * k > .25 and (np.array(c) - c2) @ (w - e) > 0)
o = copy('Legs', 'skin'); bis(o, (0, 0, .300), (0, 0, 1)); bis(o, (0, 0, .690), (0, 0, 1)); keep(o, lambda c: .300 < c.z < .690 and abs(c.x) < .28 and not (abs(c.x) > .25 and c.z > .5))
v = np.array([x.co[:] for x in o.data.vertices])
for s, k in (('.L', 1), ('.R', -1)):                      # the calf inside the boot
    a_, b_ = J['lowerleg01' + s][0], J['foot' + s][0]; t = limb(v, a_, b_); c = a_ + np.outer(t, b_ - a_); c[:, 1] += .010; m_ = v[:, 0] * k > 0; r = np.linalg.norm((v - c)[:, :2], axis=1); f = 1 - (1 - np.minimum(1, .070 / r)) * ss(.385, .355, v[:, 2]); v[m_] = (c + (v - c) * f[:, None])[m_]
o.data.vertices.foreach_set('co', v.ravel())
o = copy('Breeches', 'cloth', 1); bis(o, (0, 0, .485), (0, 0, 1)); bis(o, (0, 0, .70), (0, 0, 1)); keep(o, lambda c: .485 < c.z < .70 and abs(c.x) < .28 and not (abs(c.x) > .24 and c.z > .5))      # short cloth breeches under the skirt
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free()
app(o, 'REMESH', mode='VOXEL', voxel_size=.007); app(o, 'DISPLACE', strength=.020, mid_level=0); app(o, 'REMESH', mode='VOXEL', voxel_size=.007); app(o, 'SMOOTH', factor=.5, iterations=14); app(o, 'DISPLACE', strength=-.010, mid_level=0); app(o, 'SMOOTH', factor=.5, iterations=4)
v = np.array([x.co[:] for x in o.data.vertices]); a = np.arctan2(v[:, 1] - YC, v[:, 0]); r = np.hypot(v[:, 0], v[:, 1] - YC); lim = np.hypot(*(trunk(np.clip(v[:, 2], .42, 1.07), -.030, a)[:, :2] - [0, YC]).T); f = 1 - (1 - np.minimum(1, lim / r)) * ss(.545, .60, v[:, 2]); v[:, 0] *= f; v[:, 1] = YC + (v[:, 1] - YC) * f; o.data.vertices.foreach_set('co', v.ravel())      # inside the skirt
for p in o.data.polygons: p.use_smooth = True
bis(o, (0, 0, .690), (0, 0, 1)); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > .690], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
bis(bpy.data.objects['Legs'], (0, 0, .515), (0, 0, 1)); keep_ = bpy.data.objects['Legs']; bm = bmesh.new(); bm.from_mesh(keep_.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > .515], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(keep_.data); bm.free()
for n_ in ('Legs', 'Breeches'):                          # under the skirt the front of the thigh is flat: lifted to the hip in a run it must stay below the belt
    o = bpy.data.objects[n_]; v = np.array([x.co[:] for x in o.data.vertices]); w_ = ss(.415, .475, v[:, 2]); f_ = np.minimum(0, v[:, 1] + .078); v[:, 1] -= f_ * .72 * w_; o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
    if n_ == 'Legs': no = np.array([x.normal[:] for x in o.data.vertices]); v -= no * (.006 * ss(.455, .490, v[:, 2]))[:, None]; o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
    if n_ == 'Breeches': no = np.array([x.normal[:] for x in o.data.vertices]); v -= no * (.009 * ss(.475, .51, v[:, 2]) * ss(.69, .66, v[:, 2]))[:, None]; o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
# ---- mail
o = copy('Mail', 'mail', 1); bm = bmesh.new(); bm.from_mesh(o.data)
for s, k in (('.L', 1), ('.R', -1)):                      # the arm ends below the sleeve, so it does not grow into the side
    sh, e = J['upperarm01' + s][0], J['lowerarm01' + s][0]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x * k > .20 and limb(f.calc_center_median(), sh, e) > .72 and f.calc_center_median().z > .40 and (f.calc_center_median().z > .68 or f.calc_center_median().x * k > .27)], context='FACES')
for f in [f for f in bm.faces if f.calc_center_median().z < .5]: bm.faces.remove(f)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free()
OUT = .012; app(o, 'DISPLACE', strength=OUT, mid_level=0); app(o, 'REMESH', mode='VOXEL', voxel_size=.006); app(o, 'SMOOTH', factor=.5, iterations=10); app(o, 'DISPLACE', strength=-OUT + .011, mid_level=0); app(o, 'SMOOTH', factor=.5, iterations=6)
CROTCH = .922                                              # the shirt has a real armpit: up to here a gap parts ribs and sleeve, so there is cloth when the arm lifts
def out_of(p, off): p = np.atleast_2d(np.asarray(p, float)); return np.hypot(p[:, 0], p[:, 1] - YC) - np.hypot(*(trunk(np.clip(p[:, 2], .42, 1.07), off, np.arctan2(p[:, 1] - YC, p[:, 0]))[:, :2] - [0, YC]).T)      # how far outside the armour's outline
def armdist(p, s): sh, e = J['upperarm01' + s][0], J['lowerarm01' + s][0]; p = np.atleast_2d(np.asarray(p, float)); q = np.clip(limb(p, sh, e), 0, 1)[:, None]; return np.linalg.norm(p - (sh + q * (e - sh)), axis=1)
def armside(p, s, off=.006): p = np.atleast_2d(np.asarray(p, float)); return (out_of(p, off) > 0) & (p[:, 0] * (1 if s == '.L' else -1) > .10) & (armdist(p, s) < .145)
for s, k in (('.L', 1), ('.R', -1)):
    zs = np.linspace(.60, CROTCH, 30); ph = np.radians(np.linspace(-32, 62, 48)); G = np.zeros((30, 48)); back = ss(18, 34, np.degrees(ph)); top = CROTCH + .030 * back; ZS = .60 + (top[None] - .60) * np.linspace(0, 1, 30)[:, None]      # behind the arm the gap is open to the back: only the tube of the sleeve stays, nothing lies over the back plate
    for i, z_ in enumerate(zs):
        p_ = np.array([trunk(ZS[i, j_], .004, ph[j_:j_ + 1])[0] for j_ in range(48)]) * [k, 1, 1]
        for j_ in range(48): d_ = np.array([p_[j_, 0], p_[j_, 1] - YC, 0]); d_ /= np.linalg.norm(d_); h_ = BV.ray_cast(Vector(p_[j_]), Vector(d_), .12); G[i, j_] = np.clip(h_[3] + .004 - .011 if h_[0] else .012, .010, .030)
    for _ in range(6): G[1:-1, 1:-1] = (G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:]) / 4
    G = np.minimum(G, np.interp(zs, [.80, CROTCH], [.030, .010])[:, None])
    for i in range(30):
        for j_ in range(48):
            if back[j_] <= 0: continue
            st = np.arange(.010, .150, .004); q_ = np.concatenate([trunk(ZS[i, j_], s_, ph[j_:j_ + 1]) for s_ in st]) * [k, 1, 1]; hit = np.nonzero(armdist(q_, s) < .092)[0]; far = min(st[hit[0]] if len(hit) else .150, np.interp(top[j_] - ZS[i, j_], [0, .07], [.012, .150])); G[i, j_] += (max(far, G[i, j_]) - G[i, j_]) * back[j_]
    inn = np.array([[trunk(ZS[i, j_], .001, ph[j_:j_ + 1])[0] for j_ in range(48)] for i in range(30)]) * [k, 1, 1]; out = np.array([[trunk(ZS[i, j_], G[i, j_], ph[j_:j_ + 1])[0] for j_ in range(48)] for i in range(30)]) * [k, 1, 1]
    vv, ff = grid(np.concatenate([inn, out[:, ::-1]], 1)); ff += [tuple(range(96))[::-1], tuple(29 * 96 + j_ for j_ in range(96))]; LAST.clear(); c = fix(obj('Slot' + s, vv, ff, 'mail')); n0 = len(o.data.polygons); app(o, 'BOOLEAN', operation='DIFFERENCE', object=c, solver='EXACT'); print('MAIL armpit', s, 'back mm', (G[20, 30:] * 1000).round(0).tolist(), n0, '->', len(o.data.polygons), 'gap mm', (G.min() * 1000).round(1), (G.max() * 1000).round(1)); bpy.data.objects.remove(c)
v = np.array([x.co[:] for x in o.data.vertices]); a = np.arctan2(v[:, 1] - YC, v[:, 0]); r = np.hypot(v[:, 0], v[:, 1] - YC); lim = np.hypot(*(trunk(np.clip(v[:, 2], .42, 1.07), -.006, a)[:, :2] - [0, YC]).T); ar = np.zeros(len(v))
for s, k in (('.L', 1), ('.R', -1)):
    sh, e = J['upperarm01' + s][0], J['lowerarm01' + s][0]; t = limb(v, sh, e); q = np.clip(t, 0, 1)[:, None]; dist = np.linalg.norm(v - (sh + q * (e - sh)), axis=1); up_ = ss(CROTCH - .002, CROTCH + .022, v[:, 2]); ar = np.maximum(ar, ss(.193, .228, v[:, 0] * k) * (dist < .14) * up_ + armside(v, s) * (1 - up_))      # the arm keeps its own form
f = np.minimum(1, lim / r); tgt = lim / r                   # the trunk part lies just inside the plates
f = np.where(v[:, 2] < 1.0, tgt * ss(1.03, .99, v[:, 2]) + f * (1 - ss(1.03, .99, v[:, 2])), f); f = f * (1 - ar) + ar; v2 = v.copy(); v2[:, 0] *= f; v2[:, 1] = YC + (v[:, 1] - YC) * f; 
for k in (1, -1):                                          # under the shoulder plate
    c, ax = PC * [k, 1, 1], PAX * [k, 1, 1]; q = (v2 - c) / (PR - .009); l = np.linalg.norm(q, axis=1); on = ss(.05, .35, (q @ ax) / l) * ss(.10, .15, v2[:, 0] * k); f = np.where(l > 1, 1 / l, 1); v2 = c + (v2 - c) * (1 - on + on * f)[:, None]
o.data.vertices.foreach_set('co', v2.ravel()); app(o, 'SMOOTH', factor=.5, iterations=10)
for s, k in (('.L', 1), ('.R', -1)): sh, e = J['upperarm01' + s][0], J['lowerarm01' + s][0]; bis(o, sh + (e - sh) * .60, e - sh)
bis(o, (0, 0, .700), (0, 0, 1)); bis(o, (0, 0, 1.055), (0, 0, 1))
def kp(c):
    for s, k in (('.L', 1), ('.R', -1)):
        sh, e = J['upperarm01' + s][0], J['lowerarm01' + s][0]
        if c.x * k > .10 and limb(c, sh, e) > .60 and armside(c, s, .001)[0]: return False
    return .700 < c.z < 1.055 and abs(c.x) < .33
keep(o, kp)
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); roll = bm.verts.layers.int.new('roll')      # low.py builds its own rolled edge from the plain cut
for s, k in (('.L', 1), ('.R', -1)):                      # the sleeve ends in a rolled edge and closes on the arm
    sh, e = J['upperarm01' + s][0], J['lowerarm01' + s][0]; d = (e - sh) / np.linalg.norm(e - sh); es = [x for x in bm.edges if x.is_boundary and all(limb(q.co, sh, e) > .55 and q.co.z > .745 and armside(q.co, s, .001)[0] for q in x.verts)]; print('MAIL hem', s, len(es), 'edges')
    for q in {q for x in es for q in x.verts}: r_ = np.array(q.co) - sh; ax_ = sh + d * (r_ @ d); an = math.atan2((q.co.y - ax_[1]), (q.co.x - ax_[0]) * k); q.co = Vector(np.array(q.co) + d * .0016 * math.sin(12 * an) + (np.array(q.co) - ax_) * .04)
    for dr, da in ((-.007, .001), (-.020, -.012), (-.030, -.030)):
        r = bmesh.ops.extrude_edge_only(bm, edges=es); nv = [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]
        for x in nv: x[roll] = 1
        es = [x for x in r['geom'] if isinstance(x, bmesh.types.BMEdge) and x.is_boundary]
        for q in nv: p = np.array(q.co); ax_ = sh + d * ((p - sh) @ d); u = p - ax_; q.co = Vector(p + u / np.linalg.norm(u) * (dr if dr == -.007 else dr + .007 if dr == -.020 else -.012) + d * (da if da > 0 else -.012))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
for p in o.data.polygons: p.use_smooth = True
bpy.data.objects.remove(body)
print('MAIL', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/mail.blend'))
