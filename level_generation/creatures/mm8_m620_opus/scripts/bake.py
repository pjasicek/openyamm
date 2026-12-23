"""Step 3c: bake.py <Head|Body>: tangent normals from the detailed model, part by part (so parts never catch each other), AO with the whole figure as
occluder and a curvature map, on the frozen UVs. Writes work/<set>_normal.png, _ao.png."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]; N = 2048 if which == 'Body' else 1024; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
g = np.load(P / 'work/rig_split.npz'); q = np.load(P / f'work/geo_{which}.npz'); PT = np.array([str(x) for x in g['parts']]); fp = PT[g['part'][q['f'][:, 0]]]
with bpy.data.libraries.load(str(P / 'work/high.blend')) as (a, b): b.objects = list(a.objects)
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values(): sc.collection.objects.link(o); o.hide_render = True
def make(name, k, uv=True):
    f = q['f'][k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); assert len(me.polygons) == len(f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
nm = image('n', (.5, .5, 1, 1), N * 2); ao = image('ao', (1, 1, 1, 1), N); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False
CAGE = {'Skin': .009, 'Face': .006, 'Vest': .016, 'Trousers': .016, 'Hair': .014, 'Boot.L': .010, 'Boot.R': .010}
inner = g['inner'][q['f']].min(1) > 0      # lining keeps its plain surface
for n in sorted(set(fp)):
    k = (fp == n) & ~inner; src = high['Skin' if n == 'Face' else n]
    if not k.any(): continue
    o = make(n, k); o.data.materials.append(material(nm)); bpy.ops.object.select_all(action='DESELECT'); src.hide_render = False; src.hide_set(False); src.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; e = CAGE.get(n, .005); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.4 * e; bpy.ops.object.bake(type='NORMAL'); src.hide_render = True; bpy.data.objects.remove(o); print('normal', n, int(k.sum()))
nm.filepath_raw = str(P / f'work/{which}_normal.png'); nm.file_format = 'PNG'; nm.save()
allf = g['f']; ap = PT[g['part'][allf[:, 0]]]; hd = np.isin(ap, ('Face', 'Hair', 'Eye.L', 'Eye.R')); oth = allf[~hd if which == 'Head' else hd]; u, i = np.unique(oth, return_inverse=True); me = bpy.data.meshes.new('oth'); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); sc.collection.objects.link(bpy.data.objects.new('oth', me))
low = make('low', np.ones(len(fp), bool)); low.data.materials.append(material(ao)); sc.world.light_settings.distance = .07; sc.cycles.samples = 128; sc.render.bake.use_selected_to_active = False; bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low; bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which)
