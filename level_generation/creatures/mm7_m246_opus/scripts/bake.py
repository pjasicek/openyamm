"""Step 5b: bake.py <Head|Body|Sword>: tangent normals from the detailed figure, part by part (parts never catch each other), and AO with the
whole figure around, on the frozen UVs and with the game's own corner normals. Writes work/<set>_normal.png and work/<set>_ao.png."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]; N = 2048 if which == 'Body' else 1024
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; q = np.load(P / f'work/geo_{which}.npz'); g = np.load(P / 'work/rig.npz'); parts = [str(x) for x in g['parts']] if which != 'Sword' else ['Sword']
def mesh(name, v, f, n, uv=None):
    u, inv = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], inv.reshape(-1, 3).tolist())
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set(n.reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
src = 'sword' if which == 'Sword' else 'high'
with bpy.data.libraries.load(str(P / f'work/{src}.blend')) as (a, b): b.objects = [x for x in a.objects if x not in ('SwordLow',) and (which == 'Sword' or not x.startswith(('LOW_', 'Sword_')))]
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values():
    sc.collection.objects.link(o); o.hide_render = True
    for p in o.data.polygons: p.use_smooth = True
print('HIGH', sorted(high))
EXTRA = dict(Trousers=('Stripe', 'Cord'), Belt=('Belt_studs', 'Belt_rim'), Helmet=('Helmet_studs',), Scabbard=('Scabbard_ring',)); EXTRA['Bracer.R'] = ('Bracer_studs.R',)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
for m in {m for o in high.values() for m in o.data.materials if m}:
    c = m.diffuse_color[:]; m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = [x ** (1 / 2.2) for x in c[:3]] + [1]; t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
S = N * 2; idm = image('id', (0, 0, 0, 1), N); mi = material(idm); nm = image('n', (.5, .5, 1, 1), S); ao = image('ao', (1, 1, 1, 1), N); mn, ma = material(nm), material(ao); fp = q['part'][q['f'][:, 0]]
sc.cycles.samples = 4; bk = sc.render.bake; bk.use_selected_to_active = True; bk.margin = 6; bk.use_clear = False; done = []
RAY = {'Skin': .010, 'Hand.L': .006, 'Vest': .012, 'Trousers': .013, 'Sleeve': .013, 'Boot.L': .012, 'Boot.R': .012, 'Helmet': .008, 'Plume': .010, 'Hair': .010, 'Goatee': .008, 'Belt': .008}
for i in sorted(set(fp.tolist())):
    n = parts[i]; s = [o for k, o in high.items() if which == 'Sword' or k == n or k.startswith(EXTRA.get(n, ('?',)))]
    if not s: print('NO HIGH', n); continue
    k = fp == i; o = mesh('low', q['v'], q['f'][k], q['n'][k], q['uv'][k]); o.data.materials.append(mn); bpy.ops.object.select_all(action='DESELECT')
    for x in s: x.hide_render = False; x.select_set(True)
    o.select_set(True); bpy.context.view_layer.objects.active = o; e = RAY.get(n, .006); bk.cage_extrusion = e; bk.max_ray_distance = 2.6 * e; bpy.ops.object.bake(type='NORMAL')
    o.data.materials[0] = mi; bpy.ops.object.bake(type='EMIT')      # which material: colours of helpers.py COL
    for x in s: x.hide_render = True
    bpy.data.objects.remove(o); done.append(n)
idm.filepath_raw = str(P / f'work/{which}_id.png'); idm.file_format = 'PNG'; idm.save(); nm.filepath_raw = str(P / f'work/{which}_normal.png'); nm.file_format = 'PNG'; nm.save()
o = mesh('low', q['v'], q['f'], q['n'], q['uv']); o.data.materials.append(ma)
if which != 'Sword':
    rest = np.setdiff1d(np.arange(len(g['f'])), q['fid']); mesh('rest', g['v'], g['f'][rest], g['cn'][rest])
sc.world.light_settings.distance = .07; sc.cycles.samples = 128; bk.use_selected_to_active = False; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(fp.tolist())))
