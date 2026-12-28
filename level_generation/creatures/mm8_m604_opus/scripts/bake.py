"""Step 3b (Blender): bake.py <Body|Head> [i/n | ao]: tangent normals from the detailed parts (work/frozen/high.npz), part by part, where a ray met the detailed part (_id), and AO with the whole figure as occluder, on the frozen UVs.
Writes work/<set>_normal[_i].png and _id[_i].png (2x size), <set>_id.json, <set>_ao.png; bake_join.py joins the shards."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; A_ = sys.argv[sys.argv.index('--') + 1:]; which = A_[0]; SH = A_[1] if len(A_) > 1 else ''; N = dict(Body=2048, Head=1024, Sword=1024)[which]
g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / f'work/frozen/geo_{which}.npz'); lab = np.array([str(x) for x in q['lab']]); Z = np.load(P / 'work/frozen/high.npz'); BOTH = dict(Belt=('Belt', 'Stone'), Stone=('Stone', 'Belt'))
def high(x):
    s = BOTH.get(x) or (('Skin',) if x.split('.')[0] in ('Torso', 'Arm', 'Hand', 'Leg', 'Foot') else (x[:-2],) if x.endswith('In') else (x if x + '|v' in Z.files else x.split('.')[0],)); V, F, o = [], [], 0
    for n in s: V.append(Z[n + '|v'].astype(float)); F.append(Z[n + '|f'] + o); o += len(V[-1])
    return np.vstack(V), np.vstack(F)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
def number(k): x = bpy.data.materials.new(f'id{k}'); x.use_nodes = True; t = x.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = ((k + 1) * 6 / 255,) * 3 + (1,); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return x
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
def save(im, n): im.filepath_raw = str(P / f'work/{which}_{n}.png'); im.file_format = 'PNG'; im.save()
nm, idim, ao = image('n', (.5, .5, 1, 1), N * 2), image('id', (0, 0, 0, 1), N * 2), image('ao', (1, 1, 1, 1), N); sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []; tag = '_' + SH[0] if SH else ''; IDM = number(20)
EXT = dict(Head=.010, Torso=.016, Arm=.011, Hand=.0045, Leg=.013, Foot=.007, Mantle=.024, MantleIn=.012, LoinF=.009, LoinFIn=.009, LoinB=.009, LoinBIn=.009, Belt=.008, Stone=.006, Chain=.008, Armlet=.008, AnkleRing=.008, Knee=.010, Ends=.006, Teeth=.003, Hair=.006, Blade=.004, Hilt=.006)
todo = [] if SH == 'ao' else [x for k, x in enumerate(sorted(set(lab), key=lambda x: (-(lab == x).sum(), x))) if not SH or k % int(SH[2]) == int(SH[0])]
for i in todo:
    n = i; k = lab == i; e = EXT.get(n.split('.')[0], .006)
    if n.startswith('Eye') or not k.any(): continue
    v, f = high(n); h = mesh('high_' + n, v, f); o = mesh('low_' + n, q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e
    select(h, o); sc.cycles.samples = 4; bpy.ops.object.bake(type='NORMAL'); o.data.materials[0] = material(idim); sc.cycles.samples = 1; h.data.materials.clear(); h.data.materials.append(IDM); bpy.ops.object.bake(type='EMIT'); bpy.data.objects.remove(o); bpy.data.objects.remove(h); done.append(n)
if SH != 'ao': save(nm, 'normal' + tag); save(idim, 'id' + tag)
if SH and SH != 'ao': print('BAKED', SH, done); sys.exit(0)
low = mesh('low', q['v'], q['f'], q['uv'], q['n']); low.data.materials.append(material(ao)); None if which == 'Sword' else mesh('rest', g['v'], np.delete(g['f'], np.unique(q['fid']), 0))
sc.world.light_settings.distance = .08; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low); bpy.ops.object.bake(type='AO', margin=6); save(ao, 'ao'); print('BAKED', which, len(done), 'parts')
