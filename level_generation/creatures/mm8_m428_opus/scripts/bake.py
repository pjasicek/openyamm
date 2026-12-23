"""Step 3b: bake.py <Head|Body> [ao]: tangent normals from the detailed model, part by part (so parts never catch each other), and AO with the whole
figure as occluder, on the frozen UVs of work/geo_<set>.npz. Writes work/<set>_normal.png (2x size) and work/<set>_ao.png."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]; AO = 'ao' in sys.argv; N = dict(Body=2048, Head=1024)[which]; g = dict(np.load(P / 'work/rig.npz')); q = dict(np.load(P / f'work/geo_{which}.npz')); parts = [str(x) for x in g['parts']] + ['Scalp']
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/high.blend')) as (a, b): b.objects = list(a.objects)
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values(): sc.collection.objects.link(o); o.hide_render = True
if 'Skin' in high: high['Scalp'] = high['Skin']      # the skin under the hairline
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
nm, ao = image('n', (.5, .5, 1, 1), N * 2), image('ao', (1, 1, 1, 1), N); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []
EXT = dict(Skin=.006, Eye=.004, Hair_back=.020, Hair_fringe=.010, Hair_lock=.014, Hand=.005, Bodice=.007, Chemise=.012, Sleeve=.022, Flounce=.014, Armband=.012, Overskirt=.030, Underskirt=.030, Strap=.006, Belt=.005, Belt_end=.005, Shoe=.008, Sole=.006, Heel=.006, Scabbard=.004); WITH = {'Bodice': ('Eyelet', 'Welt')}      # flush details that exist only in the detailed mesh are baked with the cloth that carries them
MATS = sorted({m.name for o in high.values() for m in o.data.materials if m}); idim = image('id', (0, 0, 0, 1), N * 2); (P / f'work/{which}_id.json').write_text(__import__('json').dumps(MATS)); KEEP = {}
def emit(o):
    """the detailed part shows only the number of its material"""
    for i, m in enumerate(o.data.materials):
        k = MATS.index(m.name.removesuffix('_id')) if m else 0
        if k not in KEEP: x = bpy.data.materials.new(f'{MATS[k]}_id'); x.use_nodes = True; t = x.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = ((k + 1) * 8 / 255,) * 3 + (1,); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); KEEP[k] = x
        o.data.materials[i] = KEEP[k]
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
GROUPS = [('Hand.L', 'Hand.R', 'Shoe.L', 'Shoe.R', 'Buckle', 'Scabbard'), ('Sleeve.L', 'Sleeve.R'), ('Flounce.L', 'Flounce.R'), ('Armband.L', 'Armband.R'), ('Strap.L', 'Strap.R', 'Sole.L', 'Sole.R', 'Scab_tip', 'Belt'), ('Heel.L', 'Heel.R', 'Scab_mouth', 'Belt_end', 'Slide.L', 'Slide.R'), tuple(f'Lace_{k}_0' for k in range(8)), tuple(f'Lace_{k}_1' for k in range(8)), ('Hair_lock.L', 'Hair_lock.R'), ('Eye.L', 'Eye.R')]      # parts that lie well apart share one bake
todo = [] if AO else sorted(set(q['part'])); runs = []
for G in GROUPS: r_ = [i for i in todo if parts[i] in G]; runs += [r_] if r_ else []; todo = [i for i in todo if i not in r_]
for ids in runs + [[i] for i in todo]:
    hs = [high[parts[i]] for i in ids if parts[i] in high]; extra = [x for m, x in high.items() if any(m.startswith(WITH.get(parts[i], ('#',))) for i in ids)]; [print('NO HIGH', parts[i]) for i in ids if parts[i] not in high]; ids = [i for i in ids if parts[i] in high]
    if not ids: continue
    n = parts[ids[0]]; k = np.isin(q['part'], ids); o = mesh('low_' + n, q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); hh = [*hs, *extra]; [setattr(x, 'hide_render', False) for x in hh]; e = max(EXT.get(parts[i].split('.')[0], .002 if n.startswith('Lace') else .006) for i in ids); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e; select(*hh, o); bpy.ops.object.bake(type='NORMAL'); [emit(x) for x in hh]; o.data.materials[0] = material(idim); sc.cycles.samples = 1; bpy.ops.object.bake(type='EMIT'); sc.cycles.samples = 4; [setattr(x, 'hide_render', True) for x in hh]; bpy.data.objects.remove(o); done += ids; print('baked', [parts[i] for i in ids], flush=True)
for im_, n in () if AO else ((nm, 'normal'), (idim, 'id')): im_.filepath_raw = str(P / f'work/{which}_{n}.png'); im_.file_format = 'PNG'; im_.save()
low = mesh('low', q['v'], q['f'], q['uv'], q['n']); low.data.materials.append(material(ao)); fp = g['part'][g['f'][:, 0]]; rest = mesh('rest', g['v'], g['f'][np.setdiff1d(np.arange(len(g['f'])), q['fid'])]); sc.world.light_settings.distance = .10; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low)
bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(q['part'])))
