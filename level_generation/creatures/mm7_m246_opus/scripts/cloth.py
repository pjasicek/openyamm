"""Step 1b: tight leather trousers and the left sleeve, cut from the smooth suit and simulated as cloth with a little extra length,
so that the creases sit where the limb bends and the seams hold. cloth.py trousers|sleeve -> work/cloth_<name>.blend"""
exec(open(__file__.replace('cloth.py', 'helpers.py')).read())
which = sys.argv[sys.argv.index('--') + 1]
with bpy.data.libraries.load(str(P / 'work/suit.blend')) as (a, b): b.objects = ['Suit']
o = b.objects[0]; sc.collection.objects.link(o); o.name = which; o.data.materials.clear(); o.data.materials.append(mat('navy')); app(o, 'SUBSURF', levels=1)
v = arr(o); x, y, z = v.T; SH, EL, WR = (J[k][0] for k in ('upperarm01.L', 'lowerarm01.L', 'wrist.L')); KN = J['lowerleg01.L'][0]; AN = J['foot.L'][0]
if which == 'trousers': fld = np.minimum(1.055 - z, z - .40)
else:
    d = EL - SH; d /= np.linalg.norm(d); e = WR - EL; e /= np.linalg.norm(e); fld = np.minimum(np.minimum((v - SH) @ d + .075 + .25 * np.maximum(0, SH[2] - .06 - z), (WR - v) @ e + .004), np.minimum(x - .110, np.maximum(z - 1.190, x - .262)))
isocut(o.data, fld)
bm = bmesh.new(); bm.from_mesh(o.data); isl, seen = [], set()
for f in bm.faces:
    if f in seen: continue
    st = [f]; seen.add(f); c = []
    while st:
        q = st.pop(); c.append(q)
        for e_ in q.edges:
            for w in e_.link_faces:
                if w not in seen: seen.add(w); st.append(w)
    isl.append(c)
isl.sort(key=len); print('pieces', [len(c) for c in isl]); [bmesh.ops.delete(bm, geom=c, context='FACES') for c in isl[:-1]]; bmesh.ops.delete(bm, geom=[w for w in bm.verts if not w.link_faces], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bm.normal_update(); bm.to_mesh(o.data); bm.free()
v = arr(o); n = nrm(o); x, y, z = v.T
if which == 'trousers':
    out = .006 + .006 * ss(.62, .52, z) + .003 * ss(.95, .85, z); pin = np.maximum(ss(1.0, 1.03, z), ss(.44, .42, z)); grow = .35 + 1.0 * np.exp(-((z - KN[2]) / .10) ** 2) + .5 * np.exp(-((z - .93) / .06) ** 2)
else:
    t1, _ = axis(v, SH, EL); t2, _ = axis(v, EL, WR); out = np.full(len(v), .0055); out += .004 * np.exp(-((t1 - .75) / .25) ** 2); pin = np.maximum(ss(.10, .02, t1), ss(.80, .95, t2)); grow = .4 + .9 * np.exp(-((t1 - 1) / .22) ** 2)
co2 = v + n * out[:, None] + n * np.random.default_rng(3).normal(0, .0004, len(v))[:, None]; setv(o, co2)
g = o.vertex_groups.new(name='pin'); gs = o.vertex_groups.new(name='grow')
for i in range(len(v)):
    if pin[i] > 0: g.add([i], float(pin[i]), 'REPLACE')
    gs.add([i], float(min(1, grow[i])), 'REPLACE')
body.modifiers.new('col', 'COLLISION'); body.collision.thickness_outer = .004; body.collision.cloth_friction = 14
cl = o.modifiers.new('cloth', 'CLOTH'); st = cl.settings; st.quality = 5; st.mass = .35; st.tension_stiffness = st.compression_stiffness = 26; st.shear_stiffness = 16; st.bending_stiffness = 2.5
st.tension_damping = st.compression_damping = 12; st.shear_damping = 9; st.bending_damping = 1.5; st.air_damping = 2; st.vertex_group_mass = 'pin'; st.pin_stiffness = 1; st.shrink_min = 0; st.shrink_max = -.11 if which == 'trousers' else -.075; st.vertex_group_shrink = 'grow'
cs = cl.collision_settings; cs.use_collision = True; cs.distance_min = .003; cs.collision_quality = 3; cs.use_self_collision = True; cs.self_distance_min = .003; cs.self_friction = 5
N = 50; sc.frame_start = 1; sc.frame_end = N; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = N
for f in range(1, N + 1): sc.frame_set(f); bpy.context.view_layer.update()
new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = new; body.modifiers.clear()
v2 = arr(o); print(which, len(v2), 'moved mm mean/max', (np.linalg.norm(v2 - co2, axis=1).mean() * 1000).round(1), (np.linalg.norm(v2 - co2, axis=1).max() * 1000).round(1))
ec = {}
for p in new.polygons:
    p.use_smooth = True
    for e_ in p.edge_keys: ec[e_] = ec.get(e_, 0) + 1
free = np.ones(len(v2)); free[[i for e_, c in ec.items() if c == 1 for i in e_]] = 0
for _ in range(5): relax(o, 1, .5, free); relax(o, 1, -.12, free)
v = arr(o); n = nrm(o); x, y, z = v.T; ax = np.abs(x); f = np.zeros(len(v))      # drag lines where tight leather is pulled: from the crotch, over the knee, behind the knee
if which == 'trousers':
    r = np.hypot(ax - .015, z - .885); q = np.arctan2(z - .885, ax - .015); f += .0036 * np.sin(q * 11 + 2.2 * np.sin(r * 22)) * ss(.03, .07, r) * ss(.21, .10, r) * np.exp(-((q - .15) / .75) ** 2)
    for zc, amp, wl, side in ((KN[2] + .055, .0042, .036, -1), (KN[2] - .030, .0046, .030, 1), (KN[2] + .015, .0040, .026, 1)):
        c = np.arctan2(x - np.sign(x) * np.interp(z, [.4, .54, .98], [.205, .184, .115]), -(y - .004)); f += amp * np.sin(2 * math.pi * (z - zc) / wl + .9 * np.sin(c * 1.5 + zc * 40)) * np.exp(-((z - zc) / .038) ** 2) * (ss(-.3, .8, -np.cos(c)) if side > 0 else ss(-.2, .8, np.cos(c)))
else:
    t, _ = axis(v, SH, EL); c = np.arctan2(n[:, 1], n[:, 0]); f += .0036 * np.sin(2 * math.pi * t / .12 + 1.3 * np.sin(c * 1.5)) * np.exp(-((t - 1) / .16) ** 2)
setv(o, v + n * (f * free)[:, None]); save(f'cloth_{which}', o)
