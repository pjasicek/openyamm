"""Step 3c: bake.py <Head|Body>: tangent normals from the detailed model, part by part (so parts never catch each other), and AO with the whole figure as occluder, on the frozen UVs of
work/geo_<set>.npz. Writes work/<set>_normal.png (2x size) and work/<set>_ao.png. Shards: bake.py Body 0/2, bake.py Body ao; bake_join.py puts them together."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; A_ = sys.argv[sys.argv.index('--') + 1:]; which = A_[0]; SH = A_[1] if len(A_) > 1 else ''
N = dict(Body=2048, Head=1024)[which]; g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / f'work/geo_{which}.npz'); parts = [str(x) for x in g['parts']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/frozen/high.blend')) as (a, b): b.objects = list(a.objects)
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values():
    sc.collection.objects.link(o); o.hide_render = True
    if o.name in ('Skirt', 'Sleeve.L', 'Sleeve.R'): o.modifiers.new('fine', 'SUBSURF').render_levels = 1
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
nm, ao = image('n', (.5, .5, 1, 1), N * 2), image('ao', (1, 1, 1, 1), N); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []
EXT = dict(Skin=.007, Hair=.012, Hand=.005, Brow=.003, Cuirass=.006, Skirt=.010, Sleeve=.008, Shoe=.012, RimArm=.004, RimNeck=.004, SkullL=.004, SkullR=.004)
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
ON = lambda n: [o for k, o in high.items() if k == n or (n.startswith('RimArm.') and k == n.replace('RimArm.', 'RimArm2.'))]
todo = sorted(set(q['part'])); todo = [] if SH == 'ao' else [x for k, x in enumerate(sorted(todo, key=lambda x: -(q['part'] == x).sum())) if k % int(SH[2]) == int(SH[0])] if SH else todo; tag = '_' + SH[0] if SH else ''
for i in todo:
    n = parts[i]; h = ON(n); k = (q['part'] == i) & ~q['lin']
    if not h or not k.any(): print('no bake for', n); continue
    o = mesh('low_' + n, q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); e = EXT.get(n, EXT.get(n.split('.')[0], .006)); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e
    if len(h) > 1: select(*h[1:], h[0]); bpy.ops.object.join(); h = [h[0]]
    h[0].hide_render = False; select(h[0], o); bpy.ops.object.bake(type='NORMAL'); h[0].hide_render = True; bpy.data.objects.remove(o); done.append(n); print('done', n, flush=True)
if SH != 'ao': nm.filepath_raw = str(P / f'work/{which}_normal{tag}.png'); nm.file_format = 'PNG'; nm.save()
if SH and SH != 'ao': print('BAKED', SH, done); sys.exit(0)
# cloth and lining share their places: 1 mm apart, or the one takes the other's light
vn = np.zeros_like(q['v']); np.add.at(vn, q['f'].ravel(), q['n'].reshape(-1, 3)); vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]; low = mesh('low', q['v'] + .0010 * vn, q['f'], q['uv'], q['n']); low.data.materials.append(material(ao)); fp = g['part'][g['f'][:, 0]]; rest = mesh('rest', g['v'], g['f'][~np.isin(fp, q['part'])]); sc.world.light_settings.distance = .08; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low)
bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(q['part'])))
