"""Paint, step 1 (Blender): the frozen mesh with its baked relief in the sets of sets.py, each in straight views for the picture model to paint over. repaint_views.py [set ...] -> work/repaint/<set>_<view>.png, views_<set>.json.
Colours only tell the materials apart (work/<set>_flat.png)."""
import bpy, json, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from sets import S, axes
O = P / 'work/repaint'; O.mkdir(exist_ok=True); g = np.load(P / 'work/rig.npz'); N = [str(x) for x in g['parts']]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def nd(t, k): return next(n for n in t.nodes if n.type == k)
def make(which, keep, d):                                   # faces turned away are left out, as in the game
    q = np.load(P / f'work/geo_{which}.npz'); fp = np.array([N[i] for i in q['part']]); k = np.array([n in keep or n.split('.')[0] in keep for n in fp]); t = q['v'][q['f']]; k &= np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ d > 0; u, inv = np.unique(q['f'][k], return_inverse=True)
    me = bpy.data.meshes.new('m'); me.from_pydata(q['v'][u].tolist(), [], inv.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * int(k.sum())); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new('m', me); sc.collection.objects.link(o)
    m = bpy.data.materials.new('m'); m.use_nodes = True; tr = m.node_tree; b = nd(tr, 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .8
    for f, cs, to in (('flat', 'sRGB', 0), ('normal', 'Non-Color', 1)):
        x = tr.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(str(P / f'work/{which}_{f}.png'), check_existing=True); x.image.colorspace_settings.name = cs
        if to: nm = tr.nodes.new('ShaderNodeNormalMap'); tr.links.new(x.outputs[0], nm.inputs['Color']); tr.links.new(nm.outputs[0], b.inputs['Normal'])
        else: tr.links.new(x.outputs[0], b.inputs['Base Color'])
    me.materials.append(m); return o
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = 1254; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = nd(w.node_tree, 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .8; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.5; sun.data.angle = .8; sun.data.use_shadow = False; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
rot = lambda r, u, d: Matrix(np.array([r, u, d]).T.tolist()).to_4x4()
for name in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) or list(S):
    keep, which, views = S[name]; q = np.load(P / f'work/geo_{which}.npz'); k = np.array([N[i] in keep or N[i].split('.')[0] in keep for i in q['part']]); v = q['v'][np.unique(q['f'][k])]; c = (v.min(0) + v.max(0)) / 2; size = max(float(np.ptp((v - c) @ np.array([r, u]).T, axis=0).max()) for r, u in (axes(*x)[1:] for x in views.values())) * 1.10
    if name == 'face': c = np.array([0, -.045, 1.465]); size = .25
    (O / f'views_{name}.json').write_text(json.dumps(dict(centre=c.tolist(), size=size, which=which, parts=keep, views=views)))
    for view, (az, el) in views.items():
        d, r, u = axes(az, el); o = make(which, keep, d); cam.matrix_world = Matrix.Translation((c + d * 4).tolist()) @ rot(r, u, d); cam.data.ortho_scale = size; e = d + .45 * r * -1 + .55 * u; e /= np.linalg.norm(e); sun.matrix_world = rot(*(lambda z: (np.cross([0, 0, 1.], z) / np.linalg.norm(np.cross([0, 0, 1.], z)), np.cross(z, np.cross([0, 0, 1.], z) / np.linalg.norm(np.cross([0, 0, 1.], z))), z))(e)); sc.render.filepath = str(O / f'{name}_{view}.png'); bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
    print('SET', name, c.round(3), round(size, 3))
