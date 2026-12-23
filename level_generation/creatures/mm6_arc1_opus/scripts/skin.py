"""Step 1f: her skin where it shows: head, neck and chest ('Skin'), forearms with hands ('Arm.L', 'Arm.R'), and the eyes. Writes work/skin.blend."""
exec(open(__file__.replace('skin.py', 'helpers.py')).read())
eL = J['eye.L'][0]; EZ, EY = eL[2], eL[1]; v = np.array([x.co[:] for x in body.data.vertices]); cy = -.0507
ear = (np.abs(v[:, 0]) > .066) & (np.abs(v[:, 1] - (cy + .012)) < .040) & (np.abs(v[:, 2] - (EZ - .025)) < .055); ed = np.array([e.vertices[:] for e in body.data.edges]); nn = np.bincount(ed.ravel(), minlength=len(v)); w = v.copy()      # the ears lie under the hair
for _ in range(400): m = np.zeros_like(w); np.add.at(m, ed[:, 0], w[ed[:, 1]]); np.add.at(m, ed[:, 1], w[ed[:, 0]]); w[ear] = (m / np.maximum(nn, 1)[:, None])[ear]
body.data.vertices.foreach_set('co', w.astype('f4').ravel()); body.data.update()
def part(name, keep, lv=2):
    me = body.data.copy(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    if name == 'Skin': cage = [list(p.vertices) for p in me.polygons]; np.savez(P / 'work/skin_cage.npz', q=np.array([(c + c[-1:])[:4] for c in cage]), v=np.array([x.co[:] for x in me.vertices]))      # her own loops round eyes and lips: low.py thins these
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = lv; bpy.ops.object.modifier_apply(modifier='s'); o.data.materials.clear(); o.data.materials.append(mat('skin'))
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
    return o
part('Skin', lambda c: abs(c.x) < .155 and c.z > 1.235 and (c.z > 1.33 or (c.y < -.02 and abs(c.x) < .115)))
for s, k in (('L', 1), ('R', -1)):
    e, w_ = J['lowerarm01.' + s][0], J['wrist.' + s][0]; u = J['upperarm01.' + s][0]; d = Vector(e - u).normalized(); part('Arm.' + s, lambda c, k=k, d=d, e=Vector(e): c.x * k > .2 and c.z > .6 and (c - e).dot(d) > -.085)
for s in 'LR':                                             # the eyeball behind the lids of sculpt.py: a ball in height and depth, wider to the sides so that it reaches both corners, the iris round after warp.py
    e = J['eye.' + s][0]; r = .0130; k = 1 if s == 'L' else -1; ga = np.array([k * .02, -1., .0]); ga /= np.linalg.norm(ga); x_ = np.cross((0, 0, 1), ga); x_ /= np.linalg.norm(x_); z_ = np.cross(ga, x_); th = np.r_[0, np.linspace(.12, math.pi, 22)][1:-1]; a = np.linspace(0, 2 * math.pi, 32, endpoint=False); c0 = np.array(e)
    vv, f = grid(np.array([c0 + ga * math.cos(t) * r * (1 + .06 * math.exp(-(t / .42) ** 4)) + np.outer(np.cos(a) * math.sin(t) * r * (1 + .178 * ss(.55, 1.2, t)) / .905, x_) + np.outer(np.sin(a) * math.sin(t) * r, z_) for t in th]), cap0=True, cap1=True); o = fix(obj('Eye.' + s, vv, f, 'eye')); o.data.materials.append(mat('iris')); o.data.materials.append(mat('dark'))
    for p in o.data.polygons: q = np.mean([o.data.vertices[i].co[:] for i in p.vertices], axis=0) - c0; an = math.asin(min(1, math.hypot((q @ x_) * .905, q @ z_) / r)) if q @ ga > 0 else 3; p.material_index = 2 if an < .22 else 1 if an < .54 else 0
bpy.data.objects.remove(body); print('SKIN', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/skin.blend'))
