"""Paint, step 3 (Blender): bake.py <Body|Head|Sword> [test | normal | ao]: tangent normals from the detailed parts, part by part (parts never catch each other), and AO with the whole figure as occluder, on the frozen UVs
-> work/<set>_normal[_i].png (2x size), <set>_ao.png. The cutlass has no detailed mesh: its normals stay flat, its relief comes from the paint."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; sys.path.insert(0, str(P / 'scripts')); import sets
A_ = sys.argv[sys.argv.index('--') + 1:]; which = A_[0]; SH = A_[1] if len(A_) > 1 else ''; N = sets.SIZE[which]; fig = which != 'Sword'; g = sets.source(which); q = np.load(WD / f'frozen/geo_{which}.npz'); parts = [str(x) for x in g['parts']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; Z = [np.load(WD / f'frozen/s_{f}.npz', allow_pickle=True) for f in (['skull', 'spine', 'ribs', 'shoulder', 'pelvis', 'arm', 'leg', 'hand', 'foot'] if fig else [])]
def high(n):
    """the detailed part; the right side is the left one mirrored"""
    for z in Z:
        s = set(map(str, z['names']))
        if n in s: return z[n + '|hv'], z[n + '|hf']
        if n.endswith('.R') and n[:-2] + '.L' in s: return z[n[:-2] + '.L|hv'] * [-1, 1, 1], z[n[:-2] + '.L|hf'][:, ::-1]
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
EXT = dict(Skull=.006, Jaw=.005, Teeth=.0018, Cheek=.002, Eye=.001, Rib=.0022, Arch=.002, Sternum=.003, Neck=.0035, Chestbone=.003, Lumbar=.0035, Collar=.003, Scapula=.0032, Wing=.0040, Sacrum=.0045, Humerus=.0045, Ulna=.0035, Radius=.003, Femur=.006, Tibia=.005, Fibula=.0025, Kneecap=.003, Carpus=.0025, Meta=.0020, Finger=.0016, Toe=.0016, Foot=.004); 
if SH not in ('ao', 'alone'):
    # One bake for all parts: every part and its detailed form stand 3 m apart from the others in a grid, scaled so that its own ray length becomes 3 mm (moving and even scaling do not change tangent normals).
    # Part by part at 4096 px took over 15 minutes for 149 parts: each bake reads and writes the whole picture. bake.py Body test: the leg bones only, to time it.
    import time; t0 = time.time(); say = lambda *x: print(f'STEP {time.time() - t0:.0f} s', *x, flush=True); nm = image('n', (.5, .5, 1, 1), N * 2); sc.cycles.samples = 4; todo = [i for i in sorted(set(q['part'])) if not parts[i].startswith(('Dark', 'Pad'))] if fig else []; todo = [i for i in todo if parts[i].startswith(('Femur', 'Kneecap'))] if SH == 'test' else todo
    HV, HF, LV, LF, LU, LN, n0, n1 = [], [], [], [], [], [], 0, 0
    for c, i in enumerate(todo):
        n = parts[i]; v, f = high(n); k = (q['part'] == i) & ~q['lin']; u, inv = np.unique(q['f'][k], return_inverse=True); s = .003 / EXT[n.split('.')[0]]; m = q['v'][u].mean(0); at = np.array([c % 13, c // 13, 0]) * 3.
        HV.append((v - m) * s + at); HF.append(np.asarray(f) + n0); n0 += len(v); LV.append((q['v'][u] - m) * s + at); LF.append(inv.reshape(-1, 3) + n1); n1 += len(u); LU.append(q['uv'][k]); LN.append(q['n'][k])
    if todo:
        say(len(todo), 'parts,', sum(map(len, HF)), 'detailed triangles'); h = mesh('high', np.concatenate(HV), np.concatenate(HF)); o = mesh('low', np.concatenate(LV), np.concatenate(LF), np.concatenate(LU), np.concatenate(LN)); o.data.materials.append(material(nm)); say('meshes built, bake starts')
        sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; sc.render.bake.cage_extrusion = .003; sc.render.bake.max_ray_distance = .0075; select(h, o); bpy.ops.object.bake(type='NORMAL'); say('baked'); [bpy.data.objects.remove(x) for x in (h, o)]
    nm.filepath_raw = str(WD / (f'tmp/{which}_normal_test.png' if SH == 'test' else f'{which}_normal.png')); nm.file_format = 'PNG'; nm.save(); say('saved'); print('BAKED', which, SH, len(todo), flush=True)
if SH in ('', 'ao'):
    ao = image('ao', (1, 1, 1, 1), N); low = mesh('low', q['v'], q['f'], q['uv'], q['n']); low.data.materials.append(material(ao))
    if fig: mesh('rest', g['v'], g['f'][~np.isin(g['part'][g['f'][:, 0]], q['part'])])
    sc.world.light_settings.distance = .06; sc.cycles.samples = 128; sc.render.bake.use_selected_to_active = False; select(low); bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(WD / f'{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, 'ao')

if SH == 'alone':      # every bone for itself, 3 m apart: for the ends that are hidden in the rest pose and come into sight when a joint turns
    ao = image('ao', (1, 1, 1, 1), N); v = np.concatenate([q['v'][q['f'][q['part'] == i]].reshape(-1, 3) + np.array([c % 13, c // 13, 0]) * 3. for c, i in enumerate(sorted(set(q['part'])))]); k = np.concatenate([np.flatnonzero(q['part'] == i) for i in sorted(set(q['part']))])
    low = mesh('low', v, np.arange(len(v)).reshape(-1, 3), q['uv'][k], q['n'][k]); low.data.materials.append(material(ao)); sc.world.light_settings.distance = .06; sc.cycles.samples = 128; sc.render.bake.use_selected_to_active = False; select(low); bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(WD / f'{which}_ao_alone.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, 'alone')
