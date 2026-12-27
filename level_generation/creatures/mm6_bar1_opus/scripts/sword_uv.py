"""The sword's own UVs and relief (Blender): work/sword.npz, sword_fine.npz -> work/frozen/geo_Sword.npz, Sword_normal.png, Sword_ao.png. Run once; the packing differs from run to run."""
import bpy, sys, json
from pathlib import Path
import numpy as np
S = Path(__file__).resolve().parent; sys.path[:0] = [str(S), str(S.parents[1] / 'claude_shared')]; import uv_atlas; P = S.parent; D = P / 'work/frozen'; D.mkdir(exist_ok=True); assert not (D / 'geo_Sword.npz').exists(), 'frozen'
def load(f): d = np.load(P / f'work/{f}.npz'); return [(str(n), d[f'{n}|v'], np.array([(q[0], q[i], q[i + 1]) for q in ([x for x in q if x >= 0] for q in d[f'{n}|f'].tolist()) for i in range(1, len(q) - 1)])) for n in d['names']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; low, fine = load('sword'), load('sword_fine')
V = np.vstack([v for _, v, _ in low]); o_ = np.cumsum([0] + [len(v) for _, v, _ in low]); F = np.vstack([f + o for (_, _, f), o in zip(low, o_)]); part = np.concatenate([np.full(len(f), i) for i, (_, _, f) in enumerate(low)]); t = V[F]; keep = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9; F, part = F[keep], part[keep]
me = bpy.data.meshes.new('Sword'); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('Sword', me); sc.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.arange(len(F)).astype('i4')); bpy.context.view_layer.objects.active = o; o.select_set(True)
rep = uv_atlas.unwrap(o, size=1024, margin_px=3, cut_closed=True, sparrow_runs=3, sparrow_seconds=20); print('UV', json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'use', 'charts')}, default=str))
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); part = part[fid]
fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fu = fn / np.maximum(np.linalg.norm(fn, axis=1), 1e-14)[:, None]; w = np.unique(np.c_[(v * 2e4).round()], axis=0, return_inverse=True)[1].reshape(-1); at = {}; [at.setdefault(w[x], []).append(i) for i in range(len(f)) for x in f[i]]; n = np.empty((len(f), 3, 3)); LIM = np.array([.86, .5, .3, .3])      # blade crisp at ridge and edges, leaves at 60 degrees
for i in range(len(f)):
    for c in range(3): q = np.array(at[w[f[i, c]]]); q = q[(part[q] == part[i]) & (fu[q] @ fu[i] > LIM[part[i]])]; s = fn[q].sum(0) if len(q) else fn[i]; n[i, c] = s / np.linalg.norm(s) if np.linalg.norm(s) > 1e-14 else fu[i]
np.savez(D / 'geo_Sword.npz', v=v, f=f, uv=uv[lp], n=n, part=part, names=np.array([x[0] for x in low]))
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4; sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = .05
def mesh(name, v, f, uv=None, n=None, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata(v.tolist(), [], f.tolist()); m.polygons.foreach_set('use_smooth', [smooth] * len(f)); b = bpy.data.objects.new(name, m); sc.collection.objects.link(b)
    if uv is not None: m.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel()); m.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return b
def image(nm, c): im = bpy.data.images.new(nm, 1024, 1024, alpha=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = c; m = bpy.data.materials.new(nm); m.use_nodes = True; x = m.node_tree.nodes.new('ShaderNodeTexImage'); x.image = im; m.node_tree.nodes.active = x; return im, m
def select(*a): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in a]; bpy.context.view_layer.objects.active = a[-1]
bpy.data.objects.remove(o); (nm, mn), (ao, ma) = image('n', (.5, .5, 1, 1)), image('a', (1, 1, 1, 1)); sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; sc.cycles.samples = 4
for i, (name, hv, hf) in enumerate(fine):
    k = part == i; b = mesh('low', v, f[k], uv[lp][k], n[k]); b.data.materials.append(mn); hi = mesh('hi', hv, hf); e = .004; sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e; select(hi, b); bpy.ops.object.bake(type='NORMAL'); bpy.data.objects.remove(b); bpy.data.objects.remove(hi)
b = mesh('low', v, f, uv[lp], n); b.data.materials.append(ma); sc.cycles.samples = 64; sc.render.bake.use_selected_to_active = False; select(b); bpy.ops.object.bake(type='AO', margin=6)
for im, x in ((nm, 'normal'), (ao, 'ao')): im.filepath_raw = str(D / f'Sword_{x}.png'); im.file_format = 'PNG'; im.save()
print('SWORD', len(f), 'tris')
