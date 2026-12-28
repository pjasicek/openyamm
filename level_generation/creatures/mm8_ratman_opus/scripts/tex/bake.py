"""bake.py <Body|Head|Sword> [i/n | ao] (Blender): tangent normals from the detailed model on the frozen UVs, part by part (parts never catch each other), 2x size; ao: occlusion with the whole figure. -> work/<set>_normal[_i].png, _ao.png; join.py puts the shards together."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; WD = P / 'work'; A_ = sys.argv[sys.argv.index('--') + 1:]; which = A_[0]; SH = A_[1] if len(A_) > 1 else ''; N = dict(Body=2048, Head=1024, Sword=1024)[which]; q = np.load(WD / f'frozen/geo_{which}.npz'); g = np.load(WD / 'frozen/rig.npz')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; part = q['part'].astype(str)
with bpy.data.libraries.load(str(WD / 'high.blend')) as (a, b): b.objects = list(a.objects)
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values(): sc.collection.objects.link(o); o.hide_render = True
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 5; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, c, s): im = bpy.data.images.new(n, s, s, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = c; return im
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
EXT = dict(Head=.016, Arms=.014, Vest=.014, Trousers=.016, Boots=.008, Toes=.006, Tail=.006, Belt=.006, Pouch=.007, Sword=.004, Tongue=.004, HandClaws=.003, ToeClaws=.004)      # clumps of fur stand up to 12 mm off
if SH != 'ao':
    nm = image('n', (.5, .5, 1, 1), N * 2); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; todo = ['Sword'] if which == 'Sword' else [n for n in np.unique(part) if n not in ('Eyes', 'Whiskers', 'Laces')]; todo = sorted(todo, key=lambda x: -(part == x).sum()); todo = [x for k, x in enumerate(todo) if k % int(SH[2]) == int(SH[0])] if SH else todo
    for n in todo:
        h = high[dict(Head='Skin', Arms='Skin').get(n, n)]; k = np.ones(len(part), bool) if n == 'Sword' else (part == n) & ~q['lin']; o = mesh('low_' + n, q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); e = EXT.get(n, .005); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.3 * e; h.hide_render = False; select(h, o); bpy.ops.object.bake(type='NORMAL'); h.hide_render = True; bpy.data.objects.remove(o); print('done', n, flush=True)
    nm.filepath_raw = str(WD / f'{which}_normal{"_" + SH[0] if SH else ""}.png'); nm.file_format = 'PNG'; nm.save(); print("BAKED", which, SH, *todo)
else:
    ao = image('ao', (1, 1, 1, 1), N); low = mesh('low', q['v'], q['f'], q['uv']); low.data.materials.append(material(ao)); fp = g['fpart'].astype(str)
    if which != 'Sword': mesh('rest', g['v'], g['f'][~np.isin(fp, np.unique(part))])
    sc.world.light_settings.distance = .08; sc.cycles.samples = 96; select(low); bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(WD / f'{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, 'ao')
