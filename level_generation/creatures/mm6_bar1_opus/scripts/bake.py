"""bake.py <Head|Body> [quick]: normals from the detailed mesh, part by part, so that parts never catch each other, and occlusion with the whole figure, on the UVs of geo_<set>.npz.
Writes <set>_normal.png (twice the texture size) and <set>_ao.png into the folder of uvsets.py. After it: clean_normal.py <set>, then look at the normal map of both sides."""
import bpy, sys
from pathlib import Path
import numpy as np
S = Path(__file__).resolve().parent; sys.path.insert(0, str(S)); from uvsets import *
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; quick = 'quick' in a; N = dict(Body=2048, Head=1024)[which] // (2 if quick else 1); g = np.load((D if D.name == 'frozen' else P / 'work') / 'rig.npz'); q = np.load(D / f'geo_{which}.npz'); parts = [str(x) for x in g['parts']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; H = {}
for fn in ('suit', 'hair'):
    d = np.load((D if D.name == 'frozen' else P / 'work') / f'{fn}.npz'); H |= {str(n): (d[f'{n}|v'], d[f'{n}|f']) for n in d['names']}
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f[f >= 0], return_inverse=True); ln = (f >= 0).sum(1); me = bpy.data.meshes.new(name); me.vertices.add(len(u)); me.vertices.foreach_set('co', v[u].astype('f4').ravel()); me.loops.add(len(i)); me.loops.foreach_set('vertex_index', i.astype('i4').ravel()); me.polygons.add(len(ln)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(ln)[:-1]].astype('i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True] * len(ln)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def paint(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, c, s): im = bpy.data.images.new(n, s, s, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = c; return im
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
nm, ao = image('n', (.5, .5, 1, 1), N * 2), image('ao', (1, 1, 1, 1), N); mn, ma = paint(nm), paint(ao); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []
EXT = dict(Head=.006, Eye=.003, Hair=.012, Locks=.010, Body=.006, Glove=.006, Cuirass=.006, Pad=.007, Belt=.005, FlapF=.008, FlapB=.008, Boot=.008, Fur=.022, Scabbard=.004)      # how far the game mesh may lie from the detailed one
for i in sorted(set(q['part'])):
    n = parts[i]; k = q['part'] == i; h = high(n, H)
    if not h: print('no bake for', n); continue
    o = mesh('low', q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(mn); e = EXT.get(fam(n), .003); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e; hi = [mesh('h_' + x, *H[x]) for x in h]; select(*hi, o); bpy.ops.object.bake(type='NORMAL'); [bpy.data.objects.remove(x) for x in (*hi, o)]; done.append(n); print('done', n, h, flush=True)
nm.filepath_raw = str(D / f'{which}_normal.png'); nm.file_format = 'PNG'; nm.save()
# occlusion: cloth and lining share their place, so each is lifted 1 mm to its own side
v = q['v'][q['f']] + .001 * q['n']; f = np.arange(len(v) * 3).reshape(-1, 3); low = mesh('low', v.reshape(-1, 3), f, q['uv'], q['n']); low.data.materials.append(ma); fp = g['part'][g['f'][:, 0]]; mesh('rest', g['v'], g['f'][~np.isin(fp, q['part'])]); sc.world.light_settings.distance = .08; sc.cycles.samples = 16 if quick else 96; sc.render.bake.use_selected_to_active = False; select(low); bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(D / f'{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(q['part'])))
