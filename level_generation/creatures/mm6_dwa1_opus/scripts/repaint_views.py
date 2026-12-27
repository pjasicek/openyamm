"""Paint, step 1 (Blender): the frozen mesh in the sets of sets.py, straight views, for the picture model to paint over. repaint_views.py -- [set ...] -> work/repaint/<set>_<view>.png (1254 square).
Colours only tell the materials apart (work/uv/<set>_flat.png of matcol.py), folds and strands are the baked normals and hollows. Faces turned away are left out (the game draws front faces only)."""
import bpy, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import geo, sets
O = P / 'work/repaint'; O.mkdir(exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; G = {w: geo.load(w) for w in ('Body', 'Head')}; U = P / 'work/uv'
def load(f, data=True): i = bpy.data.images.load(str(f), check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i
def make(name, keep, which, d, off):
    q = G[which]; k = np.isin(q['part'], keep); t = q['v'][q['f']]; k &= np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ d > 0; u, inv = np.unique(q['f'][k], return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata((q['v'][u] + off).tolist(), [], inv.reshape(-1, 3).tolist()); me.shade_smooth(); me.uv_layers.new(name='UVMap').data.foreach_set('uv', (q['uv'][k] * [1, -1] + [0, 1]).ravel()); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); tx = lambda i: (lambda n: (setattr(n, 'image', i), n)[1])(t.nodes.new('ShaderNodeTexImage')); fl, nm, cv = tx(load(U / f'{which}_flat.png', False)), tx(load(U / f'{which}_normal.png')), tx(load(U / f'{which}_cav.png')); mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; c_ = [s for s in mx.inputs if s.type == 'RGBA']; mx.inputs[0].default_value = .8
    t.links.new(fl.outputs[0], c_[0]); t.links.new(cv.outputs[0], c_[1]); t.links.new(next(s for s in mx.outputs if s.type == 'RGBA'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .45 if name in ('beard', 'hair') else .8; q_ = t.nodes.new('ShaderNodeNormalMap'); t.links.new(nm.outputs[0], q_.inputs['Color']); t.links.new(q_.outputs[0], b.inputs['Normal']); me.materials.append(m); return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = 1254; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; wt = w.node_tree; bg = next(n for n in wt.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .95; b2 = wt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (.16, .10, .20, 1); lp_ = wt.nodes.new('ShaderNodeLightPath'); mx_ = wt.nodes.new('ShaderNodeMixShader'); wo = next(n for n in wt.nodes if n.type == 'OUTPUT_WORLD')      # a plain violet-grey ground: no colour of the dwarf
wt.links.new(lp_.outputs['Is Camera Ray'], mx_.inputs[0]); wt.links.new(bg.outputs[0], mx_.inputs[1]); wt.links.new(b2.outputs[0], mx_.inputs[2]); wt.links.new(mx_.outputs[0], wo.inputs[0])
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.9; sun.data.angle = .6; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
for name in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) or list(sets.SETS):
    S = sets.SETS[name]; L, size = sets.layout(name, G[S['which']]); cam.data.ortho_scale = size
    for view, A in L.items():
        d, r, u = A['d'], A['r'], A['u']; os_ = [make(name, it, S['which'], d, -A['c'][i] + r * A['o'][i][0] + u * A['o'][i][1]) for i, it in enumerate(S['items'])]
        cam.matrix_world = Matrix(((r[0], u[0], d[0], d[0] * 6), (r[1], u[1], d[1], d[1] * 6), (r[2], u[2], d[2], d[2] * 6), (0, 0, 0, 1))); sun.rotation_euler = (-Vector(d - r * .7 + u * 1.0)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{name}_{view}.png'); bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in os_]
    print('SET', name, 'size', round(size, 3), 'px per mm', round(1.254 / size, 2))
