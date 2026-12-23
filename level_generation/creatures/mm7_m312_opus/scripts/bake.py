"""bake.py <Head|Body>: tangent normals from the detailed model, part by part (so parts never catch each other), a number map of the detailed parts (stripes, cords, eyelets, piping)
and AO with the whole figure as occluder, on the frozen UVs of work/geo_<set>.npz. Writes work/<set>_normal.png and _id.png (2x size), work/<set>_ao.png, work/ids.json."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]; N = dict(Body=2048, Head=1024)[which]; g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / f'work/geo_{which}.npz'); parts = [str(x) for x in g['parts']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; HI = {}
for t in ('skin2', 'hi_extra', 'hi_cloth'):
    z = np.load(P / f'work/frozen/{t}.npz')
    for k in z.files:
        if k.endswith('|v') and k != 'Torso|v' and not (t == 'skin2' and k.startswith('Eye')): HI[k[:-2]] = (z[k], z[k[:-2] + '|f'])
IDS = sorted(HI); (P / 'work/ids.json').write_text(json.dumps(IDS)); WITH = {'Bodice': ['Piping', 'Lace.B', 'Eyelets.B', 'Eyelets.F', 'Seam'], 'Sleeve.L': ['Stripes.L', 'Cords.L'], 'Sleeve.R': ['Stripes.R', 'Cords.R']}
def quads(f): return [list(dict.fromkeys(int(i) for i in x if i >= 0)) for x in f]
def mesh(name, v, f, uv=None, n=None):
    if uv is None and n is None: me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], [x for x in quads(f) if len(x) > 2])
    else: u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist())
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
def number(k): x = bpy.data.materials.new(f'id{k}'); x.use_nodes = True; t = x.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = ((k + 1) * 4 / 255,) * 3 + (1,); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return x
nm, ao, idim = image('n', (.5, .5, 1, 1), N * 2), image('ao', (1, 1, 1, 1), N), image('id', (0, 0, 0, 1), N * 2); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []
EXT = dict(Skin=.007, Mouth=.003, Hand=.005, Hair=.016, Bun=.014, Ringlets=.005, Pearls=.003, Gold=.003, Eyes=.002, Bodice=.012, Skirt=.018, Apron=.010, Band=.008, Pocket=.006, Bow=.010, Sleeve=.018, Cuff=.008, Gusset=.005, Frill=.006, Lace=.004, Scissors=.002, Shoe=.008, Leg=.006)
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
for i in sorted(set(q['part'])):
    n = parts[i]; names = [h for h in [n] + WITH.get(n, []) if h in HI]
    if not names: print('NO HIGH', n); continue
    h = [mesh('high_' + x, *HI[x]) for x in names]; [o.data.materials.append(number(IDS.index(x))) for o, x in zip(h, names)]
    k = q['part'] == i; o = mesh('low_' + n, q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); e = EXT[n.split('.')[0]]; sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.4 * e; select(*h, o); bpy.ops.object.bake(type='NORMAL')
    o.data.materials[0] = material(idim); sc.cycles.samples = 1; bpy.ops.object.bake(type='EMIT'); sc.cycles.samples = 4; [bpy.data.objects.remove(x) for x in [*h, o]]; done.append(n)
nm.filepath_raw = str(P / f'work/{which}_normal.png'); nm.file_format = 'PNG'; nm.save(); idim.filepath_raw = str(P / f'work/{which}_id.png'); idim.file_format = 'PNG'; idim.save()
low = mesh('low', q['v'], q['f'], q['uv'], q['n']); low.data.materials.append(material(ao)); fp = g['part'][g['f'][:, 0]]; rest = mesh('rest', g['v'], g['f'][~np.isin(fp, q['part'])], n=None, uv=np.zeros((int((~np.isin(fp, q['part'])).sum()), 3, 2))); sc.world.light_settings.distance = .10; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low)
bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(q['part'])))
