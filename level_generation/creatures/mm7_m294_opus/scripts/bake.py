"""Step 5d: bake.py -- <Head|Body>: tangent normals from the detailed model, part by part (so parts never catch each other), and AO with the whole figure as occluder, on the frozen UVs. Writes work/<set>_normal.png, _ao.png."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from region_names import HEADS; which = sys.argv[sys.argv.index('--') + 1]; N = 2048 if which == 'Body' else 1024; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
g = np.load(P / 'work/final.npz'); q = np.load(P / f'work/geo_{which}.npz'); PT = np.array([str(x) for x in g['parts']]); fp = PT[g['part'][q['f'][:, 0]]]; SEL = np.isin(PT[g['part'][g['f'][:, 0]]], HEADS); SEL = SEL if which == 'Head' else ~SEL
with bpy.data.libraries.load(str(P / 'work/high.blend')) as (a, b): b.objects = list(a.objects)
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values(): sc.collection.objects.link(o); o.hide_render = True
def make(name, k):
    f = q['f'][k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); assert len(me.polygons) == len(f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set(g['nrmc'][SEL][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
nm = image('n', (.5, .5, 1, 1), N * 2); ao = image('ao', (1, 1, 1, 1), N); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 8; sc.render.bake.use_clear = False
CAGE = {'Head': .005, 'Hand': .003, 'Eye': .0015, 'Hair': .012, 'Locks': .008, 'Tunic': .010, 'Leggings': .004, 'Boot': .010, 'Band': .004, 'Heel': .003, 'Capelet': .010, 'Cape': .010, 'Strap': .004, 'Jewel.gold': .003, 'Jewel.stone': .0015}; SRC = {'Tunic': ('Trunk', 'Sleeve.L', 'Sleeve.R'), 'Locks': ('Hair',)}
for n in sorted(set(fp)):
    k = fp == n
    if n.endswith('lining') or 'lining' in n or n.startswith('Nails'): print('normal', n, 'stays plain'); continue
    o = make(n, k); srcs = [high[x] for x in SRC.get(n, (n,))]; o.data.materials.append(material(nm)); bpy.ops.object.select_all(action='DESELECT'); [(setattr(s_, 'hide_render', False), s_.hide_set(False), s_.select_set(True)) for s_ in srcs]; o.select_set(True); bpy.context.view_layer.objects.active = o; e = CAGE.get(n, CAGE.get(n.split('.')[0], .004)); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.4 * e; bpy.ops.object.bake(type='NORMAL'); [setattr(s_, 'hide_render', True) for s_ in srcs]; bpy.data.objects.remove(o); print('normal', n, int(k.sum()))
nm.filepath_raw = str(P / f'work/{which}_normal.png'); nm.file_format = 'PNG'; nm.save()
af = g['f']; hd = np.isin(PT[g['part'][af[:, 0]]], HEADS); oth = af[~hd if which == 'Head' else hd]; u, i = np.unique(oth, return_inverse=True); me = bpy.data.meshes.new('oth'); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); sc.collection.objects.link(bpy.data.objects.new('oth', me))
low = make('low', np.ones(len(fp), bool)); low.data.materials.append(material(ao)); sc.world.light_settings.distance = .06; sc.cycles.samples = 128; sc.render.bake.use_selected_to_active = False; bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low; bpy.ops.object.bake(type='AO', margin=8); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which)
