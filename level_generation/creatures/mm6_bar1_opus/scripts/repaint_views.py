"""repaint_views.py [set ...] [size=1254]: the unwrapped mesh with its baked normals, set by set (views.py), each in straight views for the picture model to paint over -> <folder of uvsets.py>/views/<set>_<view>.png and views_<set>.json.
Colours come from idmap.py and only tell the materials apart. Linings are left out; faces turned away are not drawn, as in the game."""
import bpy, json, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
S = Path(__file__).resolve().parent; sys.path.insert(0, str(S)); from uvsets import *; from views import SETS, frame, isin
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; size_px = next((int(x[5:]) for x in a if x.startswith('size=')), 1254); a = [x for x in a if '=' not in x]; O = D / 'views'; O.mkdir(parents=True, exist_ok=True); N = [str(x) for x in np.load((D if D.name == 'frozen' else P / 'work') / 'rig.npz')['parts']]; geo = {w: dict(np.load(D / f'geo_{w}.npz')) for w in ('Head', 'Body')}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = size_px; sc.render.film_transparent = False; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .75
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.4; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam; MT = {}
def mat(which):
    if which in MT: return MT[which]
    m = bpy.data.materials.new(which); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .8
    for f, space, inp in ((f'{which}_id.png', 'sRGB', 'Base Color'), (f'{which}_normal.png', 'Non-Color', 'Normal')):
        x = t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(str(D / f)); x.image.colorspace_settings.name = space
        if inp == 'Normal': n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs[0], n.inputs['Color']); x = n
        t.links.new(x.outputs[0], b.inputs[inp])
    MT[which] = m; return m
def make(show, d):
    out = []
    for w_, q in geo.items():
        fp = isin([N[i] for i in q['part']], show) & ~q['lin']; t = q['v'][q['f']]; k = fp & (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ d > 0)
        if not k.any(): continue
        me = bpy.data.meshes.new('m'); me.from_pydata(t[k].reshape(-1, 3).tolist(), [], np.arange(3 * k.sum()).reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * int(k.sum())); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); o = bpy.data.objects.new('m', me); sc.collection.objects.link(o); me.materials.append(mat(w_)); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); out.append(o)
    return out
for name in a or list(SETS):
    s = SETS[name]; q = geo[s['uv']]; v = q['v'][np.unique(q['f'][isin([N[i] for i in q['part']], s['own'])])]; ctr, VIEW = s['centre'], s['views']; c = np.array(ctr) if ctr else (v.min(0) + v.max(0)) / 2; size = s['size'] or float(max(max(np.ptp((v - c) @ r), np.ptp((v - c) @ u)) for _, r, u in map(frame, VIEW.values())) * 1.10); (O / f'views_{name}.json').write_text(json.dumps(dict(centre=c.tolist(), size=size, which=s['uv'], show=s['show'], own=s['own'], views=VIEW)))
    for view, d in VIEW.items():
        d, r, u = frame(d); o = make(s['show'], d); Mx = Matrix([[r[i], u[i], d[i]] for i in range(3)]); cam.matrix_world = Matrix.Translation(Vector(c + d * 4)) @ Mx.to_4x4(); cam.data.ortho_scale = size; sun.rotation_euler = (-Vector(d + .8 * u - .6 * r)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{name}_{view}.png'); bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(x) for x in o]
    print('SET', name, c.round(3), round(size, 3))
