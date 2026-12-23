"""Step 3c: bake.py <Head|Body>: tangent normals from the detailed model in her final proportions (high_w.blend), part by part so parts never catch each other (laces, eyelets, studs, bands go
into what carries them), and AO with the whole figure as occluder, on the frozen UVs. Writes work/<set>_normal.png, _ao.png."""
import bpy, re, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]; N = 2048 if which == 'Body' else 1024; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
q = np.load(P / f'work/geo_{which}.npz'); g = np.load(P / 'work/rig_split.npz'); PT = np.array([str(x) for x in g['parts']]); fp = PT[q['part']]; FM = q['fam'].astype(str); inn = q['inner'].astype(bool)
with bpy.data.libraries.load(str(P / 'work/high_w.blend')) as (a, b): b.objects = list(a.objects)
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values(): sc.collection.objects.link(o); o.hide_render = True
def source(n):
    rx = {'Face': r'Skin', 'Bodice': r'Bodice|Lace_.*|Eye_\d+.|Bow_.*|Bowend_.*', 'Trim.L': 'Bodice', 'Trim.R': 'Bodice', 'Cap.L': r'Cap\.L|Stud\.L.*', 'Cap.R': r'Cap\.R|Stud\.R.*', 'Buckle': 'Buckle|Buckle_pin', 'Quiver': 'Quiver|Quiver_band.*'}.get(n, re.escape(n)); return [o for k, o in high.items() if re.fullmatch(rx, k)]
def make(name, k):
    f = q['f'][k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); assert len(me.polygons) == len(f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
ONLY_AO = 'ao' in sys.argv      # after head_fix.py: the tangent normals stay
nm = image('n', (.5, .5, 1, 1), N if which == "Body" else N * 2); ao = image('ao', (1, 1, 1, 1), N); sc.cycles.samples = 9; B = sc.render.bake; B.use_selected_to_active = True; B.margin = 6; B.use_clear = False
CAGE = {'Skin': .009, 'Arm.L': .006, 'Arm.R': .006, 'Face': .006, 'Bodice': .012, 'Trousers': .014, 'Hair': .016, 'Boot.L': .012, 'Boot.R': .012, 'Sleeve.L': .012, 'Sleeve.R': .012, 'Shirt.L': .010, 'Shirt.R': .010, 'Frill.L': .010, 'Frill.R': .010, 'Quiver': .008}
for n in [] if ONLY_AO else sorted(set(fp)):
    k = (fp == n) & ~inn & ~((fp == 'Skin') & (FM == 'Sleeve')); src = source(n)
    if not k.any() or not src: print('no source or nothing open:', n, int(k.sum())); continue
    o = make(n, k); o.data.materials.append(material(nm)); bpy.ops.object.select_all(action='DESELECT')
    for x in src: x.hide_render = False; x.hide_set(False); x.select_set(True)
    o.select_set(True); bpy.context.view_layer.objects.active = o; e = CAGE.get(n, .005); B.cage_extrusion = e; B.max_ray_distance = 2.4 * e; bpy.ops.object.bake(type='NORMAL')
    for x in src: x.hide_render = True
    bpy.data.objects.remove(o); print("normal", n, int(k.sum()), "from", len(src), flush=True)
if not ONLY_AO: nm.filepath_raw = str(P / f'work/{which}_normal.png'); nm.file_format = 'PNG'; nm.save()
oth = np.setdiff1d(np.arange(len(g['f'])), q['tri']); f = g['f'][oth][g['fam'][oth].astype(str) != 'String']; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new('oth'); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); sc.collection.objects.link(bpy.data.objects.new('oth', me))
low = make('low', (FM != 'String') & (q['tri'] < len(g['f']) - int(g['wisps'] if 'wisps' in g else 0)))      # the wisps share their paint with the hair above and must not darken it
low.data.materials.append(material(ao)); sc.world.light_settings.distance = .07; sc.cycles.samples = 128; B.use_selected_to_active = False; bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low; bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which)
