"""Step 3b: bake.py <Head|Body>: tangent normals from the detailed model, part by part (so parts never catch each other), and
AO with the whole figure as occluder, on the frozen UVs. Writes work/<set>_normal.png, work/<set>_ao.png and work/<set>_upload.glb."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]; N = 2048 if which == 'Body' else 1024
bpy.ops.wm.open_mainfile(filepath=str(P / f'work/uv_{which}.blend')); sc = bpy.context.scene; low = bpy.data.objects[which]
for x in list(bpy.data.objects):
    if x is not low: bpy.data.objects.remove(x)
g = np.load(P / 'work/rig.npz'); parts = [str(x) for x in g['parts']]
with bpy.data.libraries.load(str(P / 'work/high.blend')) as (a, b): b.objects = list(a.objects)
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
with bpy.data.libraries.load(str(P / 'work/rigged.blend')) as (a, b): b.objects = ['Pirate']
whole = b.objects[0]
for o in list(high.values()) + [whole]: sc.collection.objects.link(o); o.hide_render = True
for m in low.modifiers[:]: low.modifiers.remove(m)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 10; sc.world = sc.world or bpy.data.worlds.new('w')
def material(im):
    m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size):
    im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
S = N * 2; nm = image('n', (.5, .5, 1, 1), S); ao = image('ao', (1, 1, 1, 1), N)
pv = np.array([x.value for x in low.data.attributes['part'].data]); import bmesh
sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []
for i in sorted(set(pv)):
    n = parts[i]; src = [o for k, o in high.items() if k == n or (n == 'Skin' and k in ('Skin', 'SkinPlain') and k == ('Skin' if 'Skin' in high else 'SkinPlain'))]
    if not src: print('NO HIGH', n); continue
    o = low.copy(); o.data = low.data.copy(); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.int['part']; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[lay] != i], context='VERTS'); bm.to_mesh(o.data); bm.free()
    o.data.materials.clear(); o.data.materials.append(material(nm))
    for q in o.data.polygons: q.material_index = 0
    bpy.ops.object.select_all(action='DESELECT'); src[0].hide_render = False; src[0].select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o
    e = {'Skin': .012, 'Shirt': .014, 'Trousers': .014, 'Boot.L': .012, 'Boot.R': .012}.get(n, .005); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e
    bpy.ops.object.bake(type='NORMAL'); src[0].hide_render = True; bpy.data.objects.remove(o); done.append(n)
nm.filepath_raw = str(P / f'work/{which}_normal.png'); nm.file_format = 'PNG'; nm.save()
low.data.materials.clear(); low.data.materials.append(material(ao))
for q in low.data.polygons: q.material_index = 0
low.data.shade_smooth(); whole.hide_render = False; v = np.array([x.co[:] for x in low.data.vertices])
bm = bmesh.new(); bm.from_mesh(whole.data); lay = bm.verts.layers.int['part']; own = set(pv.tolist()); bmesh.ops.delete(bm, geom=[x for x in bm.verts if x[lay] in own], context='VERTS'); bm.to_mesh(whole.data); bm.free()
sc.world.light_settings.distance = .06; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save()
low.data.materials.clear(); m = bpy.data.materials.new(which); m.use_nodes = True; low.data.materials.append(m); bpy.ops.object.select_all(action='DESELECT'); low.select_set(True)
for vg in low.vertex_groups[:]: low.vertex_groups.remove(vg)
bpy.ops.export_scene.gltf(filepath=str(P / f'work/{which.lower()}_upload.glb'), use_selection=True, export_animations=False, export_skins=False)
print('BAKED', which, len(done), 'parts of', len(set(pv)))
