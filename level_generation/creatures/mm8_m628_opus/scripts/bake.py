"""Paint, step 3 (Blender): bake.py <Body|Head> [i/n | ao] | Bow ao: tangent normals from the detailed parts, part by part (parts never catch each other), and AO with the whole figure (without the bow) as occluder, on the frozen UVs
-> work/<set>_normal[_i].png (2x size), <set>_ao.png. The bow was built as a game mesh: its normals come from the paint alone."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; sys.path.insert(0, str(P / 'scripts')); import sets
A_ = sys.argv[sys.argv.index('--') + 1:]; which = A_[0]; SH = A_[1] if len(A_) > 1 else ''; N = sets.SIZE[which]; g = sets.rig(); q = np.load(WD / f'frozen/geo_{which}.npz'); parts = sets.names()
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; Z = [np.load(WD / f'frozen/s_{f}.npz', allow_pickle=True) for f in ('skull', 'coif', 'trunk', 'coat', 'arm', 'hand', 'glove', 'legs', 'leg', 'foot')]
def high(n):
    for z in Z:
        if n in set(map(str, z['names'])): return z[n + '|hv'], z[n + '|hf']
    raise SystemExit('no detailed part ' + n)
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float)[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 5; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
EXT = {'Coat': .014, 'Mail': .014, 'Breeches': .020, 'Boot': .010, 'Shoe': .009, 'Skull': .009, 'Jaw': .008, 'Teeth': .003, 'Glove.arm': .010, 'Glove.hand': .006, 'Glove.finger': .004, 'Bone.finger': .003, 'Bone.toe': .003, 'Bone.meta': .003, 'Belt': .004, 'Buckle': .004, 'Button': .003, 'Band': .004}; ext = lambda n: next((v for k, v in EXT.items() if n.startswith(k)), .006); done = []; tag = '_' + SH[0] if SH else ''
if SH != 'ao' and which != 'Bow':
    nm = image('n', (.5, .5, 1, 1), N * 2); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; todo = sorted(set(q['part']), key=lambda x: -(q['part'] == x).sum()); todo = [x for k, x in enumerate(todo) if k % int(SH[2]) == int(SH[0])] if SH else todo
    for i in todo:
        n = parts[i]
        if n.startswith(('Lining', 'Dark')): continue
        h = mesh('high', *high(n)); k = (q['part'] == i) & ~q['lin']; o = mesh('low', q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); e = ext(n); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e; select(h, o); bpy.ops.object.bake(type='NORMAL')
        for x in (h, o): bpy.data.objects.remove(x)
        done.append(n)
    nm.filepath_raw = str(WD / f'{which}_normal{tag}.png'); nm.file_format = 'PNG'; nm.save(); print('BAKED', which, SH, len(done))
if SH in ('', 'ao'):
    ao = image('ao', (1, 1, 1, 1), N); low = mesh('low', q['v'], q['f'], q['uv'], q['n']); low.data.materials.append(material(ao)); pn = np.array(parts)[g['part']]; rest = np.array([sets.group(x) not in (which, 'Bow') for x in pn])
    if which != 'Bow' and rest.any(): mesh('rest', g['v'], g['f'][rest])
    sc.world.light_settings.distance = .08; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low); bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(WD / f'{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, 'ao')
