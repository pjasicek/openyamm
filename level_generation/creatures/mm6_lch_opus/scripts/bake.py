"""Step 3b: bake.py <Head|Body> [part ...] (with parts: only their normals, into the present picture; then run clean_normal.py): tangent normals from the detailed model, in passes of parts that lie far apart (so parts never catch each other), and AO with the whole
figure as occluder, on the frozen UVs of work/geo_<set>.npz. Writes work/<set>_normal.png (2x size) and work/<set>_ao.png."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; A_ = sys.argv[sys.argv.index('--') + 1:]; which, ONLY = A_[0], A_[1:]; N = dict(Body=2048, Head=1024)[which]; g = np.load(P / 'work/rig.npz'); q = np.load(P / f'work/geo_{which}.npz'); parts = [str(x) for x in g['parts']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
H = np.load(P / 'work/s_high.npz'); hn = [str(x) for x in H['names']]
def high_part(n):
    """The sculpt of a part; right sides are the mirrored left ones. The right sleeves have a sculpt of their own, but it too is kept on the left side (cloth.py), so it is mirrored as well."""
    k = n[:-2] + '.L' if n not in hn and n.endswith('.R') else n; m = n.endswith('.R') and (n not in hn or H[k + '_v'][:, 0].mean() > 0)
    if k not in hn: return None
    v, f = H[k + '_v'] * ([-1, 1, 1] if m else [1, 1, 1]), H[k + '_f'][:, :3]; f = f[:, ::-1] if m else f; me = bpy.data.meshes.new('h_' + n); me.from_pydata(v.tolist(), [], f.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new('h_' + n, me); sc.collection.objects.link(o); return o
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
nm, ao = image('n', (.5, .5, 1, 1), N * 2), image('ao', (1, 1, 1, 1), N)
if ONLY: nm = bpy.data.images.load(str(P / f'work/{which}_normal.png')); nm.colorspace_settings.name = 'Non-Color'
sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []
EXT = dict(Cuirass=.014, Skull=.007, Wing=.014, Boot=.009, Sole=.006, Cuff=.008, Cloth=.013, Sleeve=.015, Belt=.012, Niche=.012, Tine=.005, Bracer=.006, Bone=.006, Hem=.005, Crown=.005, Inner=.010)
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
# parts further apart than any ray reaches are baked together: a dozen passes instead of a hundred
todo = []
for i in sorted(set(q['part'])):
    n = parts[i]
    if ONLY and n not in ONLY: continue
    if n in ('Lip', 'Rib', 'Inner') or (n not in hn and not (n.endswith('.R') and n[:-2] + '.L' in hn)): print('NO HIGH', n); continue
    v = q['v'][np.unique(q['f'][q['part'] == i])]; todo.append((EXT.get(n.split('.')[0], .004), i, v))
from mathutils.kdtree import KDTree
def apart(a, b, d):
    if (a.min(0) - d > b.max(0)).any() or (b.min(0) - d > a.max(0)).any(): return True
    return False
passes = []
for e, i, v in sorted(todo, key=lambda t: (-t[0], t[1])):
    for p in passes:
        if p[0] == e and all(apart(v, w, 3.5 * e + .004) for _, w in p[1]): p[1].append((i, v)); break
    else: passes.append((e, [(i, v)]))
print('passes', len(passes), 'for', len(todo), 'parts', flush=True)
for e, its in passes:
    k = np.isin(q['part'], [i for i, _ in its]); hs = [high_part(parts[i]) for i, _ in its]; o = mesh('low', q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e; select(*hs, o); bpy.ops.object.bake(type='NORMAL'); [bpy.data.objects.remove(h) for h in hs]; bpy.data.objects.remove(o); done += its; print('PASS', e, [parts[i] for i, _ in its][:6], flush=True)
nm.filepath_raw = str(P / f'work/{which}_normal.png'); nm.file_format = 'PNG'; nm.save()
if ONLY: print('BAKED', ONLY); sys.exit()
low = mesh('low', q['v'], q['f'], q['uv'], q['n']); low.data.materials.append(material(ao)); fp = g['part'][g['f'][:, 0]]; rest = mesh('rest', g['v'], g['f'][~np.isin(fp, q['part'])]); sc.world.light_settings.distance = .10; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low)
bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(q['part'])))
