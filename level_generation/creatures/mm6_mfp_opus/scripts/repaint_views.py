"""repaint_views.py [set ...] [size=1254]: the unwrapped mesh with its baked normals, set by set (views.py), each in straight views for the picture model to paint over -> <folder of uvsets.py>/views/<set>_<view>.png and views_<set>.json.
Colours only tell the materials apart. Linings are left out."""
import bpy, json, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
S = Path(__file__).resolve().parent; sys.path.insert(0, str(S)); from uvsets import *; from views import SETS, frame
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; size_px = next((int(x[5:]) for x in a if x.startswith('size=')), 1254); a = [x for x in a if '=' not in x]; O = D / 'views'; O.mkdir(parents=True, exist_ok=True); N = [str(x) for x in np.load((D if D.name == 'frozen' else P / 'work') / 'rig.npz')['parts']]; geo = {}
COL = dict(skin=(.42, .19, .10), hair=(.02, .018, .017), blouse=(.17, .32, .20), skirt=(.50, .28, .08), waistband=(.50, .20, .10), sash=(.50, .28, .08), eye=(.8, .8, .78), gold=(.55, .38, .10), bead=(.75, .70, .60), sandal=(.02, .02, .02))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = size_px; sc.render.film_transparent = False; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .75
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.4; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
def get(which): return geo.setdefault(which, dict(np.load(D / f'geo_{which}.npz')))
def make(keep, which, d):                                    # faces turned away are left out: the game draws front faces only
    q = get(which); fp = np.array([N[i] for i in q['part']]); k = np.array([n in keep or fam(n) in keep for n in fp]) & ~q['lin']; t = q['v'][q['f']]; k &= np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ d > 0; me = bpy.data.meshes.new('m'); me.from_pydata(t[k].reshape(-1, 3).tolist(), [], np.arange(3 * k.sum()).reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * int(k.sum())); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); o = bpy.data.objects.new('m', me); sc.collection.objects.link(o); im = bpy.data.images.load(str(D / f'{which}_normal.png'), check_existing=True); im.colorspace_settings.name = 'Non-Color'; mats = sorted({material(n) for n in fp[k]})
    for m_ in mats:
        m = bpy.data.materials.new(m_); m.use_nodes = True; t_ = m.node_tree; b = next(n for n in t_.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*COL.get(m_, (.5, .5, .5)), 1); b.inputs['Roughness'].default_value = .8; x = t_.nodes.new('ShaderNodeTexImage'); x.image = im; nm = t_.nodes.new('ShaderNodeNormalMap'); t_.links.new(x.outputs[0], nm.inputs['Color']); t_.links.new(nm.outputs[0], b.inputs['Normal']); me.materials.append(m)
    me.polygons.foreach_set('material_index', [mats.index(material(n)) for n in fp[k]]); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); return o
for name in a or list(SETS):
    keep, which, ctr, size, VIEW = SETS[name]; q = get(which); v = q['v'][np.unique(q['f'][np.array([N[i] in keep or fam(N[i]) in keep for i in q['part']])])]; c = np.array(ctr) if ctr else (v.min(0) + v.max(0)) / 2; size = size or float(max(max(np.ptp((v - c) @ r), np.ptp((v - c) @ u)) for _, r, u in map(frame, VIEW.values())) * 1.10); (O / f'views_{name}.json').write_text(json.dumps(dict(centre=c.tolist(), size=size, which=which, parts=keep, views=VIEW)))
    for view, d in VIEW.items():
        d, r, u = frame(d); o = make(keep, which, d); M = Matrix([[r[i], u[i], d[i]] for i in range(3)]); cam.matrix_world = Matrix.Translation(Vector(c + d * 4)) @ M.to_4x4(); cam.data.ortho_scale = size; sun.rotation_euler = (-Vector(d + .8 * u - .6 * r)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{name}_{view}.png'); bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
    print('SET', name, c.round(3), round(size, 3))
