"""Step 3b (Blender): bake.py <Body|Head|Dagger> [i/n | ao]: tangent normals from the detailed model, part by part (parts never catch each other), material numbers, and AO with the whole figure as occluder, on the
frozen UVs. Writes work/<set>_normal[_i].png and _id[_i].png (2x size), _id.json, <set>_ao.png. bake_join.py puts the shards together."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import sets
A_ = sys.argv[sys.argv.index('--') + 1:]; which = A_[0]; SH = A_[1] if len(A_) > 1 else ''; N = sets.SIZE[which]; g = np.load(P / 'work/frozen/rig.npz'); q = dict(np.load(P / f'work/frozen/geo_{which}.npz')); parts = sets.NAMES
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/frozen/high.blend')) as (a, b): b.objects = [x for x in a.objects if not x.endswith('Plain')]
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values():
    sc.collection.objects.link(o); o.hide_render = True
MORE = {'Belt': ['bake_beltstud-1', 'bake_beltstud1'], 'Cap.L': ['bake_capseam.L0'], 'Cap.R': ['bake_capseam.R0'], 'Cuff': [f'bake_cufflace{i}' for i in range(9)], 'Pouch_flap': ['bake_pouchbutton'], 'Sack': ['bake_sackcord'], 'Vest': ['bake_seam0', 'bake_seam1'], 'Sheath': ['bake_sheathband0', 'bake_sheathband1'], **{f'Tab_{x}': [f'bake_edgeTab_{x}'] for x in ('BL', 'BR', 'FL', 'FR')}}
assert all(x in high for v in MORE.values() for x in v), [x for v in MORE.values() for x in v if x not in high]
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
nm, ao = image('n', (.5, .5, 1, 1), N * 2), image('ao', (1, 1, 1, 1), N); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []
EXT = dict(Skin=.006, Hat=.012, Mask=.007, Knot=.004, Vest=.012, Tab=.005, Trousers=.014, Boot=.009, Arm=.007, Cap=.009, Collar=.006, Sack=.010, Stud=.003, Bangle=.002, Ring=.001, Cuff=.004, Belt=.004, Pouch=.004, Sheath=.005, Frontpipe=.003)
MATS = sorted({m.name.split('.')[0] for o in high.values() for m in o.data.materials if m}); idim = image('id', (0, 0, 0, 1), N * 2); (P / f'work/{which}_id.json').write_text(json.dumps(MATS)); KEEP = {}
def emit(o):
    """the detailed part shows only the number of its material"""
    for i, m in enumerate(o.data.materials):
        k = MATS.index(m.name.split('.')[0]) if m and not m.name.endswith('_id') else 0
        if k not in KEEP: x = bpy.data.materials.new(f'{MATS[k]}_id'); x.use_nodes = True; t = x.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = ((k + 1) * 6 / 255,) * 3 + (1,); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); KEEP[k] = x
        o.data.materials[i] = KEEP[k]
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
todo = [x for x in sorted(set(q['part'])) if parts[x] in high and not parts[x].startswith('Eye')]; todo = [] if SH == 'ao' or which == 'Dagger' else [x for k, x in enumerate(sorted(todo, key=lambda x: -len(high[parts[x]].data.polygons))) if k % int(SH[2]) == int(SH[0])] if SH else todo; tag = '_' + SH[0] if SH else ''
for i in todo:
    n = parts[i]; h = high[n]; k = q['part'] == i
    if n in MORE: X = [high[x] for x in MORE[n]]; [x.hide_set(False) for x in (*X, h)]; select(*X, h); bpy.ops.object.join()      # one source object
    o = mesh('low_' + n, q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); e = EXT[sets.FAM[i]]; e = .003 if 'pipe' in n or 'button' in n else e; sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e
    h.hide_render = False; select(h, o); bpy.ops.object.bake(type='NORMAL'); emit(h); o.data.materials[0] = material(idim); sc.cycles.samples = 1; bpy.ops.object.bake(type='EMIT'); sc.cycles.samples = 4; h.hide_render = True; bpy.data.objects.remove(o); done.append(n)
if SH != 'ao': nm.filepath_raw = str(P / f'work/{which}_normal{tag}.png'); nm.file_format = 'PNG'; nm.save(); idim.filepath_raw = str(P / f'work/{which}_id{tag}.png'); idim.file_format = 'PNG'; idim.save()
if SH and SH != 'ao': print('BAKED', SH, len(done), done[:9]); sys.exit(0)
low = mesh('low', q['v'], q['f'], q['uv'], q['n']); low.data.materials.append(material(ao)); fp = g['part'][g['f'][:, 0]]
if which != 'Dagger': mesh('rest', g['v'], g['f'][~np.isin(fp, q['part']) & (np.array(sets.FAM)[fp] != 'Dagger')])
sc.world.light_settings.distance = .08; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low)
bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(q['part'])))
