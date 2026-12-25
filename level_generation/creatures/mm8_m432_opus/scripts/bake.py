"""Step 3b (Blender): bake.py <Body|Head|Sword|Scabbard> [i/n | ao]: tangent normals from the detailed model, part by part (parts never catch each other), material numbers, and AO with the whole figure as occluder,
on the frozen UVs. Writes work/<set>_normal[_i].png and _id[_i].png (2x size), _id.json, <set>_ao.png. bake_join.py puts the shards together."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; A_ = sys.argv[sys.argv.index('--') + 1:]; which = A_[0]; SH = A_[1] if len(A_) > 1 else ''; N = dict(Body=2048, Head=1024, Sword=1024)[which]; prop = which in ('Sword',)
g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / f'work/frozen/geo_{which}.npz'); parts = [which] if prop else [str(x) for x in g['parts']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/high.blend')) as (a, b): b.objects = list(a.objects)
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values(): sc.collection.objects.link(o); o.hide_render = True
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
nm, ao = image('n', (.5, .5, 1, 1), N * 2), image('ao', (1, 1, 1, 1), N); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []
EXT = dict(Skin=.006, Hair=.010, Moustache=.005, Brows=.005, Hand=.005, Fore=.006, Arm=.010, Couter=.006, Breast=.008, Discs=.004, Collar=.006, Girdle=.008, Pauldron=.010, Legs=.012, Boot=.010, Sole=.005, LimbStuds=.004, Bosses=.004, Rings=.004, Strap=.004, Buckle=.003, Sword=.004)
MATS = sorted({m.name for o in high.values() for m in o.data.materials if m}); idim = image('id', (0, 0, 0, 1), N * 2); (P / f'work/{which}_id.json').write_text(json.dumps(MATS)); KEEP = {}
def emit(o):
    """the detailed part shows only the number of its material"""
    for i, m in enumerate(o.data.materials):
        k = MATS.index(m.name.removesuffix('_id')) if m else 0
        if k not in KEEP: x = bpy.data.materials.new(f'{MATS[k]}_id'); x.use_nodes = True; t = x.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = ((k + 1) * 6 / 255,) * 3 + (1,); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); KEEP[k] = x
        o.data.materials[i] = KEEP[k]
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
RIV = ('Girdle',)
todo = sorted(set(q['part'])); todo = [] if SH == 'ao' else [x for k, x in enumerate(sorted(todo, key=lambda x: -(q['part'] == x).sum())) if k % int(SH[2]) == int(SH[0])] if SH else todo; tag = '_' + SH[0] if SH else ''
for i in todo:
    n = parts[i]
    if n.startswith('Eye'): continue
    if n not in high: print('NO HIGH', n); continue
    h = high[n]
    if n == 'Legs': r = high['Rings'].copy(); r.data = high['Rings'].data.copy(); sc.collection.objects.link(r); r.hide_set(False); select(r, h); bpy.ops.object.join()      # most of the rings are only in the bake
    if n.split('.')[0] in RIV: r = high['Rivets'].copy(); r.data = high['Rivets'].data.copy(); sc.collection.objects.link(r); r.hide_set(False); select(r, h); bpy.ops.object.join()      # one source object
    k = (q['part'] == i) & ~q['lin']; o = mesh('low_' + n, q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); e = EXT.get(n, EXT.get(n.split('.')[0], .006)); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e
    h.hide_render = False; select(h, o); bpy.ops.object.bake(type='NORMAL'); emit(h); o.data.materials[0] = material(idim); sc.cycles.samples = 1; bpy.ops.object.bake(type='EMIT'); sc.cycles.samples = 4; h.hide_render = True; bpy.data.objects.remove(o); done.append(n); print('done', n, flush=True)
if SH != 'ao': nm.filepath_raw = str(P / f'work/{which}_normal{tag}.png'); nm.file_format = 'PNG'; nm.save(); idim.filepath_raw = str(P / f'work/{which}_id{tag}.png'); idim.file_format = 'PNG'; idim.save()
if SH and SH != 'ao': print('BAKED', SH, done); sys.exit(0)
low = mesh('low', q['v'], q['f'], q['uv'], q['n']); low.data.materials.append(material(ao)); fp = g['part'][g['f'][:, 0]]
if not prop: mesh('rest', g['v'], g['f'][~np.isin(fp, q['part'])])
sc.world.light_settings.distance = .08; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low)
bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(q['part'])))
