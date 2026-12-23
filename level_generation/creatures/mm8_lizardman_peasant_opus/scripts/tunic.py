"""Step 1d: the sleeveless tunic. Cut from the suit (deep V, wide armholes as in the sprite), given some length and simulated as cloth, so it hangs from the
shoulders and blouses over the belt. Writes work/tunic.blend ('Tunic')."""
exec(open(__file__.replace('tunic.py', 'helpers.py')).read()); bpy.ops.wm.open_mainfile(filepath=str(P / 'work/suit.blend')); body = bpy.data.objects['Body']; o = bpy.data.objects['Suit']; o.name = 'Tunic'; me = o.data; sc = bpy.context.scene; BELT = 1.028
bm = bmesh.new(); bm.from_mesh(me)
for _ in range(1): bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True, smooth=.6)
def keep(p):
    """Signed and continuous: > 0 inside the garment (metres, roughly)."""
    x, y, z = abs(p[0]), p[1], p[2]; el = (math.hypot(math.atan2(abs(y - .082), max(x, .01)) / .98, (z - 1.268) / .128) - 1) * .11; lim = float(np.interp(z, [1.12, 1.20, 1.29, 1.36, 1.42], [.095, .112, .142, .152, .154]))
    vee = (x * .25 - (z - 1.150) * .088) / .265 + .35 * float(ss(.02, .08, y)) + max(0, 1.10 - z)
    return min(z - (BELT - .055), max(el, lim - x), .170 - x, vee, 1.416 - z)
val = {v: keep(v.co) for v in bm.verts}
for v in bm.verts:                                         # no slivers: a vertex next to the line moves onto it
    s = val[v]
    if abs(s) < .0016:
        g = Vector([(keep(v.co + Vector(d) * .001) - keep(v.co - Vector(d) * .001)) / .002 for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]); g -= v.normal * g.dot(v.normal)
        if g.length > .2: v.co -= g * (s / g.length_squared); val[v] = 0.
for e in list(bm.edges):                                   # split the edges exactly at the outline, then the faces between the new points
    a, b = e.verts; sa, sb = val[a], val[b]
    if sa * sb < 0:
        pa, pb = a.co.copy(), b.co.copy(); lo, hi = (0., 1.)
        for _ in range(14):
            m = (lo + hi) / 2
            if keep(pa.lerp(pb, m)) * sa > 0: lo = m
            else: hi = m
        ne, nv = bmesh.utils.edge_split(e, a, lo); nv.co = pa.lerp(pb, lo); val[nv] = 0.
for f in list(bm.faces):
    z0 = [v for v in f.verts if val[v] == 0.]
    if len(z0) == 2 and any(val[v] > 0 for v in f.verts) and any(val[v] < 0 for v in f.verts):
        try: bmesh.utils.face_split(f, z0[0], z0[1])
        except ValueError: pass
bmesh.ops.delete(bm, geom=[f for f in bm.faces if sum(val[v] for v in f.verts) < 0], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
seen = set(); isl = []
for f in bm.faces:
    if f in seen: continue
    st = [f]; seen.add(f); c = []
    while st:
        x = st.pop(); c.append(x)
        for e in x.edges:
            for y in e.link_faces:
                if y not in seen: seen.add(y); st.append(y)
    isl.append(c)
isl.sort(key=len); print('pieces', [len(c) for c in isl][-4:]); [bmesh.ops.delete(bm, geom=c, context='FACES') for c in isl[:-1]]; bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
for _ in range(4):                                         # even out the cut line
    b = [v for v in bm.verts if v.is_boundary]; n = {v: sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) / 2 for v in b}
    for v in b: v.co = v.co.lerp(n[v], .5)
bm.normal_update(); bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
co, no = verts(o), norms(o); e = neigh(o); ec = np.zeros(len(e), int); ek = {tuple(sorted(x)): i for i, x in enumerate(e.tolist())}
for p in me.polygons:
    for k in p.edge_keys: ec[ek[tuple(sorted(k))]] += 1
bnd = np.zeros(len(co), bool); bnd[e[ec == 1].ravel()] = True
out = .010 + .020 * ss(1.30, 1.10, co[:, 2]) * ss(BELT + .005, BELT + .07, co[:, 2]); co2 = co + no * out[:, None]; co2[:, 0] *= 1 + .02 * ss(1.25, 1.05, co[:, 2]); setv(o, co2 + no * np.random.default_rng(3).normal(0, .0005, len(co))[:, None])
pin = np.maximum(ss(BELT + .006, BELT - .02, co[:, 2]), ss(1.375, 1.395, co[:, 2])); pin = np.maximum(pin, .35 * bnd); g = o.vertex_groups.new(name='pin'); gs = o.vertex_groups.new(name='grow'); gr = .10 + .90 * ss(1.33, 1.14, co[:, 2]) * np.where(np.abs(co[:, 0]) < .05, .8, 1); gr = np.where(bnd, .1, gr)
for i in range(len(co)): g.add([i], float(pin[i]), 'REPLACE'); gs.add([i], float(gr[i]), 'REPLACE')
body.modifiers.new('col', 'COLLISION'); body.collision.thickness_outer = .005; body.collision.cloth_friction = 15; cl = o.modifiers.new('cloth', 'CLOTH'); st = cl.settings
st.quality = 7; st.mass = .25; st.tension_stiffness = st.compression_stiffness = 25; st.shear_stiffness = 14; st.bending_stiffness = 2.2; st.tension_damping = st.compression_damping = 12; st.shear_damping = 9; st.bending_damping = 1; st.air_damping = 2; st.vertex_group_mass = 'pin'; st.pin_stiffness = 1; st.shrink_max = -.065; st.vertex_group_shrink = 'grow'
cs = cl.collision_settings; cs.distance_min = .004; cs.collision_quality = 3; cs.use_self_collision = True; cs.self_distance_min = .003; cs.self_friction = 5; N = 80; sc.frame_end = N; cl.point_cache.frame_end = N
for f in range(1, N + 1): sc.frame_set(f); bpy.context.view_layer.update()
new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = new; body.modifiers.clear(); v = verts(o); e = neigh(o); w = np.ones(len(v)); w[bnd] = 0; v = lap(v, e, 4, .5, w, taubin=True); setv(o, v)
print('TUNIC', len(v), 'moved mm', (np.linalg.norm(v - co2, axis=1).mean() * 1000).round(1), v.min(0).round(3), v.max(0).round(3), 'boundary', bnd.sum()); o.vertex_groups.clear(); o.data.materials.clear(); o.data.materials.append(mat('cloth'))
for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
save('tunic')
