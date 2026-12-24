"""Step 3e: bake.py -- <Head|Body> on the frozen UVs, with the vertex normals of the game mesh (normals.py): tangent normals part by part from the detailed parts (work/<set>_normal.png), the hollows of the detailed surface itself (_cav.png: near AO, hair 22 mm, else 12 mm), AO of the whole figure on the game mesh (_ao.png, 60 mm)."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]; N = 2048 if which == 'Head' else 4096
bpy.ops.wm.open_mainfile(filepath=str(P / f'work/frozen/uv_{which}.blend')); sc = bpy.context.scene; low = bpy.data.objects[which]; low.hide_render = True; g = np.load(P / 'work/bake_in.npz'); PN = [str(x) for x in g['parts']]
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.cycles.samples = 4
im = bpy.data.images.new('n', N, N, alpha=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (.5, .5, 1, 1); m = bpy.data.materials.new('b'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t
cv = bpy.data.images.new('c', 2048, 2048, alpha=False); cv.colorspace_settings.name = 'Non-Color'; cv.generated_color = (1, 1, 1, 1); sc.world = bpy.data.worlds.new('w'); LS = sc.world.light_settings
b = sc.render.bake; b.use_selected_to_active = True; b.margin = 6; b.use_clear = False
me = low.data; pv = np.zeros(len(me.vertices), 'i4'); me.attributes['part'].data.foreach_get('value', pv); sv = np.zeros(len(me.vertices), 'i4'); me.attributes['src'].data.foreach_get('value', sv); co = np.zeros(3 * len(pv), 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); fv = np.zeros(3 * len(me.polygons), 'i4'); me.loops.foreach_get('vertex_index', fv); fv = fv.reshape(-1, 3); uv = np.zeros(6 * len(fv), 'f4'); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2)
E = dict(Head=.006, Trousers=.018, Vest=.010, Arm=.006, Hair=.006, Shoe=.006, Cuff=.006, Sash=.005); done = []
for i in sorted(set(pv.tolist())):
    n = PN[i]
    if f'H|{n}|v' not in g.files: print('flat', n); continue
    hm = bpy.data.meshes.new('h'); hm.from_pydata(g[f'H|{n}|v'].tolist(), [], g[f'H|{n}|f'].tolist()); hm.shade_smooth(); h = bpy.data.objects.new('h', hm); sc.collection.objects.link(h)
    k = pv[fv[:, 0]] == i; u, inv = np.unique(fv[k], return_inverse=True); lm = bpy.data.meshes.new('l'); lm.from_pydata(co[u].tolist(), [], inv.reshape(-1, 3).tolist()); lm.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[k].ravel()); lm.shade_smooth(); lm.normals_split_custom_set_from_vertices(g['n'][sv[u]].tolist()); lm.materials.append(m); l = bpy.data.objects.new('l', lm); sc.collection.objects.link(l)
    bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); l.select_set(True); bpy.context.view_layer.objects.active = l; e = E.get(n.split('.')[0], .004); b.cage_extrusion = e; b.max_ray_distance = 2.5 * e
    bpy.ops.object.bake(type='NORMAL'); LS.distance = .022 if n in ('Hair',) or n.startswith(('Strand', 'Temple')) else .012; sc.cycles.samples = 48; t.image = cv; bpy.ops.object.bake(type='AO'); t.image = im; sc.cycles.samples = 4; bpy.data.objects.remove(h); bpy.data.objects.remove(l); done.append(n)
q = np.zeros(N * N * 4, 'f4'); im.pixels.foreach_get(q); q = q.reshape(-1, 4); w = np.clip((q[:, 2] - .60) / .12, 0, 1)[:, None]; print('rays that met the back of a thin sheet, share of the texels', round(float((w < 1).mean()), 4)); q[:, :3] = q[:, :3] * w + np.array([.5, .5, 1.]) * (1 - w); im.pixels.foreach_set(q.ravel())     # flat there
im.filepath_raw = str(P / f'work/{which}_normal.png'); im.file_format = 'PNG'; im.save(); cv.filepath_raw = str(P / f'work/{which}_cav.png'); cv.file_format = 'PNG'; cv.save()
# AO of the whole figure on the game mesh
F = g['f']; own = np.isin(g['part'][F[:, 0]], pv); u, inv = np.unique(F[~own], return_inverse=True); om = bpy.data.meshes.new('oth'); om.from_pydata(g['v'][u].tolist(), [], inv.reshape(-1, 3).tolist()); sc.collection.objects.link(bpy.data.objects.new('oth', om))
ao = bpy.data.images.new('ao', 2048, 2048, alpha=False); ao.colorspace_settings.name = 'Non-Color'; ao.generated_color = (1, 1, 1, 1); t.image = ao; me.materials.clear(); me.materials.append(m); low.hide_render = False; me.shade_smooth(); me.normals_split_custom_set_from_vertices(g['n'][sv].tolist()); b.use_selected_to_active = False; b.margin = 8; sc.cycles.samples = 128; LS.distance = .06
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low; bpy.ops.object.bake(type='AO'); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'of', len(set(pv.tolist())))
