"""Step 1f: the whole detailed figure in one file: work/high.blend (skin, hand, garments, parts)."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
def take(f, names=None):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if (names is None and n != 'Body') or (names and n in names)]
    for o in b.objects: sc.collection.objects.link(o)
    return b.objects
for f, n, m in (('cloth_shirt', 'shirt', 'shirt'), ('cloth_trousers', 'trousers', 'trousers')):
    o = take(f, [n])[0]; o.name = n.capitalize(); o.vertex_groups.clear(); o.data.materials.clear(); o.data.materials.append(mat(m))
take('parts'); take('head'); take('collar')
# sleeves end inside their turned-back cuffs, the shirt dips behind the sash's upper edge
sh = bpy.data.objects['Shirt']; v = np.array([x.co[:] for x in sh.data.vertices]); dead = np.zeros(len(v), bool)
for s in ('.L', '.R'):
    e, w = J['lowerarm01' + s][0], J['wrist' + s][0]; Lf = np.linalg.norm(w - e); d = (w - e) / Lf; t = (v - e) @ d - Lf; k = (v[:, 0] * (1 if s == '.L' else -1) > .3) & (t > -.16); c = e + np.outer(t + Lf, d); r = np.linalg.norm(v - c, axis=1); f = np.minimum(1, np.interp(t, [-.15, -.115, -.095, -.07], [.12, .086, .0755, .070]) / r); v[k] = (c + (v - c) * f[:, None])[k]; dead |= k & (t > -.058)
top = max(x.co.z for x in bpy.data.objects['Sash'].data.vertices); k = (np.abs(v[:, 0]) < .27) & (v[:, 2] < top + .035); c = v[k & (v[:, 2] > top - .03)].mean(0) * [1, 1, 0]; f = 1 - .085 * ss(top + .022, top - .004, v[:, 2]); v[k] = (c * [1, 1, 0] + (v - c) * np.c_[f, f, np.ones(len(f))])[k]
sh.data.vertices.foreach_set('co', v.ravel()); sh.data.update(); bm = bmesh.new(); bm.from_mesh(sh.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(dead)[0]], context='VERTS'); bm.to_mesh(sh.data); bm.free()
me = body.data.copy(); o = bpy.data.objects.new('Hand', me); sc.collection.objects.link(o); w, e = J['wrist.R'][0], J['lowerarm01.R'][0]; d = Vector((w - e) / np.linalg.norm(w - e)); wv = Vector(w)
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (f.calc_center_median().x < -.3 and f.calc_center_median().z > .6 and (f.calc_center_median() - wv).dot(d) > -.055)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 2; bpy.ops.object.modifier_apply(modifier='s'); o.data.materials.clear(); o.data.materials.append(mat('skin'))
for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
bpy.data.objects.remove(body); print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
