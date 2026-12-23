"""Step 5b: bake.py <Head|Body|Sickle> [quick]: tangent normals from the detailed model, part by part (parts never catch each other), and AO with the whole figure around it, on the frozen UVs.
Writes work/<set>_normal.png (twice the size) and _ao.png. Trials: UVD=work/uv_try."""
import bpy, sys, os
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); from geo import P, G, PT, load
which = sys.argv[sys.argv.index('--') + 1]; UVD = os.environ.get('UVD', 'work'); N = dict(Body=2048, Head=1024, Sickle=512)[which]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; q = load(which, UVD); fp = PT[G['part'][q['f'][:, 0]]] if which != 'Sickle' else np.full(len(q['f']), 'Sickle')
with bpy.data.libraries.load(str(P / 'work/high.blend')) as (a, b): b.objects = list(a.objects)
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values(): sc.collection.objects.link(o); o.hide_render = True
bpy.context.view_layer.update()
def sources(n):
    s = n[-2:] if n[-2:] in ('.L', '.R') else ''; g = lambda *p: [k for k in high if k.startswith(p)]
    if n in ('Boot.L', 'Boot.R'): return [k for k in high if k == n or k.startswith((n + '_flap', n + '_lace', n + '_stud'))]
    if n == 'Trousers': return ['Trousers'] + g('Placket', 'Lace', 'Eyelet')
    if n == 'Trim': return ['Vest_trim'] + g('Tape')
    if n == 'Vest': return ['Vest'] + g('Tape')
    if n == 'Blouse': return ['Blouse', 'Button']
    if n == 'BlouseHem': return ['Blouse_hem', 'Button']
    return [n]
def make(name, k):
    f = q['f'][k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(q['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); assert len(me.polygons) == len(f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w'); nm = image('n', (.5, .5, 1, 1), N * int(os.environ.get('NX', 2))); ao = image('ao', (1, 1, 1, 1), N); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False
CAGE = {'Skin': .006, 'Hand': .004, 'Hair': .010, 'Tail': .012, 'Vest': .012, 'Trim': .008, 'Trousers': .014, 'Sash': .012, 'Sleeve': .009, 'Boot': .010, 'Blouse': .010, 'Sickle': .004}
for n in sorted(set(fp)):
    src = [high[x] for x in sources(n)]; o = make(n, fp == n); o.data.materials.append(material(nm)); bpy.ops.object.select_all(action='DESELECT')
    for x in src: x.hide_render = False; x.hide_set(False); x.select_set(True)
    o.select_set(True); bpy.context.view_layer.objects.active = o; e = CAGE.get(n.split('.')[0], .005); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.4 * e; bpy.ops.object.bake(type='NORMAL')
    for x in src: x.hide_render = True
    bpy.data.objects.remove(o); print('normal', n, int((fp == n).sum()), 'from', len(src), flush=True)
nm.filepath_raw = str(P / UVD / f'{which}_normal.png'); nm.file_format = 'PNG'; nm.save()
if which != 'Sickle':                                       # the rest of the figure as occluder
    k = np.ones(len(G['f']), bool); k[q['fid']] = False; u, i = np.unique(G['f'][k], return_inverse=True); me = bpy.data.meshes.new('oth'); me.from_pydata(G['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); sc.collection.objects.link(bpy.data.objects.new('oth', me))
low = make('low', np.ones(len(fp), bool)); low.data.materials.append(material(ao)); sc.world.light_settings.distance = .06; sc.cycles.samples = 128; sc.render.bake.use_selected_to_active = False; bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low; bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / UVD / f'{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which)
