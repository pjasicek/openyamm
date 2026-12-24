"""Step 3b: bake.py <Head|Body>: tangent normals from the detailed model, part by part (so parts never catch each other), material numbers (laces, buttons) and AO with the whole
figure as occluder, on the frozen UVs of work/geo_<set>.npz. Writes work/<set>_normal.png, _id.png (2x size), _id.json and work/<set>_ao.png."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; A_ = sys.argv[sys.argv.index('--') + 1:]; which = A_[0]; SH = A_[1] if len(A_) > 1 else ''      # bake.py Body 0/3 = one third of the parts, bake.py Body ao = AO only; bake_join.py puts them together
N = dict(Body=2048, Head=1024)[which]; g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / f'work/geo_{which}.npz'); parts = [str(x) for x in g['parts']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/frozen/high.blend')) as (a, b): b.objects = [n for n in a.objects if n != 'none']
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values():
    sc.collection.objects.link(o); o.hide_render = True
    if o.name in ('Trousers', 'Tunic', 'Under', 'Skirt', 'Sleeve.L', 'Sleeve.R'): o.modifiers.new('fine', 'SUBSURF').render_levels = 1; [p.__setattr__('use_smooth', True) for p in o.data.polygons]
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
nm, ao = image('n', (.5, .5, 1, 1), N * 2), image('ao', (1, 1, 1, 1), N); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []
EXT = dict(Skin=.006, Beard=.007, Fringe=.007, Strand=.007, Cap=.010, Hand=.005, Trousers=.010, Boot=.010, Cloak=.016, Hood=.012, Vest=.010, Skirt=.010, Tunic=.010, Under=.010, Sleeve=.010)
MATS = sorted({m.name for o in high.values() for m in o.data.materials if m}); idim = image('id', (0, 0, 0, 1), N * 2); (P / f'work/{which}_id.json').write_text(json.dumps(MATS)); KEEP = {}
def emit(o):
    """the detailed part shows only the number of its material"""
    for i, m in enumerate(o.data.materials):
        k = MATS.index(m.name.removesuffix('_id')) if m else 0
        if k not in KEEP: x = bpy.data.materials.new(f'{MATS[k]}_id'); x.use_nodes = True; t = x.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = ((k + 1) * 8 / 255,) * 3 + (1,); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); KEEP[k] = x
        o.data.materials[i] = KEEP[k]
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
SIDE = lambda n: n[-1]; WITH = lambda n, k: (n in ('Vest', 'Skirt') and k.startswith(('Stud.', 'Trim_'))) or (n.startswith('BootCuff') and k.startswith('BootStud.' + n[-1] + '.')) or (n.startswith('Bracer') and k.startswith('BracerStrap') and k[-1] == n[-1]) or (n == 'Guard' and k == 'Gem')
ON = lambda n: [o for k, o in high.items() if k == n or WITH(n, k)]
todo = sorted(set(q['part'])); SKIP = A_[2].split(',') if len(A_) > 2 else []; todo = [x for x in todo if parts[x] not in SKIP]; todo = [] if SH == 'ao' else [x for k, x in enumerate(sorted(todo, key=lambda x: -(q['part'] == x).sum())) if k % int(SH[2]) == int(SH[0])] if SH else todo; tag = '_' + SH[0] if SH else ''
for i in todo:
    n = parts[i]; h = ON(n)
    if n.startswith(('Eye', 'Dagger')): continue
    if not h: print('NO HIGH', n); continue
    k = (q['part'] == i) & ~q['lin']; o = mesh('low_' + n, q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); e = EXT.get(n, EXT.get(n.split('.')[0], .006)); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e
    if len(h) > 1:                                         # one source object: the bake renders the whole picture once per source, and the jerkin has 190 with its studs; copies, vest and skirt share them
        h = sorted(h, key=lambda o: o.name != n); c_ = []
        for x in h: y = x.copy(); y.data = x.data.copy(); y.hide_render = False; sc.collection.objects.link(y); c_.append(y)
        [select(y) or [bpy.ops.object.modifier_apply(modifier=m.name) for m in list(y.modifiers)] for y in c_ if y.modifiers]; select(*c_[1:], c_[0]); bpy.ops.object.join(); h = [c_[0]]
    for x in h: x.hide_render = False
    select(*h, o); bpy.ops.object.bake(type='NORMAL'); [emit(x) for x in h]; o.data.materials[0] = material(idim); sc.cycles.samples = 1; bpy.ops.object.bake(type='EMIT'); sc.cycles.samples = 4
    for x in h: x.hide_render = True
    bpy.data.objects.remove(o); done.append(n); print('done', n, flush=True)
nm.filepath_raw = str(P / f'work/{which}_normal{tag}.png'); nm.file_format = 'PNG'; nm.save(); idim.filepath_raw = str(P / f'work/{which}_id{tag}.png'); idim.file_format = 'PNG'; idim.save()
if SH and SH != 'ao': print('BAKED', SH, done); sys.exit(0)
low = mesh('low', q['v'], q['f'], q['uv'], q['n']); low.data.materials.append(material(ao)); fp = g['part'][g['f'][:, 0]]; rest = mesh('rest', g['v'], g['f'][~np.isin(fp, q['part']) & ~np.isin(fp, [i for i, x in enumerate(parts) if x.startswith('Dagger')])]); sc.world.light_settings.distance = .08; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low)
bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(q['part'])))
