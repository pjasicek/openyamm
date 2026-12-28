"""bake.py <Body|Head|Club> [i/n | ao] (Blender): tangent normals (glTF: green = up in the picture) from the detailed model, part by part (parts never catch each other), and occlusion with the whole figure, on the frozen UVs.
Writes work/tex/<set>_normal[_i].png (2x size) and <set>_ao.png; bake_join.py puts the shards together."""
import bpy, sys, os
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[3]; WD = P / os.environ.get('WORKDIR', 'work/tex'); A_ = sys.argv[sys.argv.index('--') + 1:]; which = A_[0]; SH = A_[1] if len(A_) > 1 else ''; N = dict(Body=2048, Head=1024, Club=1024)[which]
g = np.load(WD / 'frozen/rig.npz'); q = np.load(WD / f'frozen/geo_{which}.npz'); parts = [str(x) for x in g['parts']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(str(WD / 'high.blend')) as (a, b): b.objects = list(a.objects)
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
EXT = dict(Skin=.006, Beard=.012, Locks=.006, Tache=.005, Nape=.008, Brow=.004, Cap=.010, Vest=.012, Edge=.010, Armhole=.009, Cuff=.010, Shirt=.012, Yoke=.010, Sleeve=.010, Leg=.012, Seat=.012, Laces=.003, Bracer=.007, Rivets=.003, Belt=.007, Stud=.003, Buckle=.004, Hand=.006, Boot=.011, Sole=.006, Club=.011)
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
todo = sorted(set(q['part'])); todo = [] if SH == 'ao' else [x for k, x in enumerate(sorted(todo, key=lambda x: -(q['part'] == x).sum())) if k % int(SH[2]) == int(SH[0])] if SH else todo; tag = '_' + SH[0] if SH else ''
for i in todo:
    n = parts[i]
    if n.startswith('Eye'): continue
    if n not in high: print('NO HIGH', n); continue
    h = high[n]; k = (q['part'] == i) & ~q['lin']
    if not k.any(): continue
    o = mesh('low_' + n, q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); e = EXT[n.split('.')[0]]; sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e
    h.hide_render = False; select(h, o); bpy.ops.object.bake(type='NORMAL'); h.hide_render = True; bpy.data.objects.remove(o); done.append(n); print('done', n, flush=True)
if SH != 'ao': nm.filepath_raw = str(WD / f'{which}_normal{tag}.png'); nm.file_format = 'PNG'; nm.save()
if SH and SH != 'ao': print('BAKED', SH, done); sys.exit(0)
fp = g['part'][g['f'][:, 0]]; limb = [i for i, n in enumerate(parts) if n.split('.')[0] in ('Hand', 'Bracer', 'Sleeve', 'Rivets')]; im_ = material(ao)      # arms and trunk apart: the hand that hangs beside the thigh in the bind pose left finger-shaped shadows on the trousers
sc.world.light_settings.distance = .08; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; 
for grp in ((np.isin(np.arange(len(parts)), limb), ~np.isin(np.arange(len(parts)), limb)) if which != 'Club' else (np.ones(len(parts), bool),)):
    k = grp[q['part']]
    if not k.any(): continue
    low = mesh('low', q['v'], q['f'][k], q['uv'][k], q['n'][k]); low.data.materials.append(im_); o_ = [low]; m = grp[fp] & ~np.isin(fp, q['part'])
    if which != 'Club' and m.any(): o_.append(mesh('rest', g['v'], g['f'][m]))
    select(low); bpy.ops.object.bake(type='AO', margin=6); [bpy.data.objects.remove(x) for x in o_]
ao.filepath_raw = str(WD / f'{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(q['part'])))
