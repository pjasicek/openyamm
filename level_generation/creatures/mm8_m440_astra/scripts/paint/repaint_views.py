"""Paint, step 6 (Blender): repaint_views.py <set ...>: the frozen mesh in the sets of base.py, one straight view per picture, 1254 px, for the picture model to paint over -> work/t/in/<set>_<view>.png. Flat colours only tell the materials apart."""
import bpy, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from base import *
from mathutils import Matrix, Vector
O = WD / 'in'; O.mkdir(exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; m = load(); lab = m['part'].astype(str); fc = np.cross(m['V'][m['F'][:, 1]] - m['V'][m['F'][:, 0]], m['V'][m['F'][:, 2]] - m['V'][m['F'][:, 0]]); MA = {}
def material(w):
    if w in MA: return MA[w]
    im = bpy.data.images.load(str(WD / f'{w}_nor.png')); im.colorspace_settings.name = 'Non-Color'; fl = bpy.data.images.load(str(WD / f'{w}_flat.png')); x = bpy.data.materials.new(w); x.use_nodes = True; t = x.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); y = t.nodes.new('ShaderNodeTexImage'); y.image = fl; t.links.new(y.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8; z = t.nodes.new('ShaderNodeTexImage'); z.image = im; nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(z.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal'])
    ao = bpy.data.images.load(str(WD / f'{w}_ao.png')); MA[w] = x; return x
def make(name, keep, d, off):
    k = keep & (fc @ d > 0); out = []
    for w in np.unique(m['atlas'][k]):
        q = k & (m['atlas'] == w); u, inv = np.unique(m['F'][q], return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata((m['V'][u] + off).tolist(), [], inv.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * int(q.sum())); me.uv_layers.new(name='UVMap').data.foreach_set('uv', m['UV'][q].ravel()); me.normals_split_custom_set(m['N'][q].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(material(str(w))); out.append(o)
    return out
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = 1254; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = 1.15; b2 = t.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (.045, .075, .16, 1); lp = t.nodes.new('ShaderNodeLightPath'); mx = t.nodes.new('ShaderNodeMixShader'); wo = next(n for n in t.nodes if n.type == 'OUTPUT_WORLD'); t.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); t.links.new(bg.outputs[0], mx.inputs[1]); t.links.new(b2.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], wo.inputs[0]); sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.9; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
args = sys.argv[sys.argv.index('--') + 1:]; only = next((a[5:] for a in args if a.startswith('only=')), None)      # only=<view>: that view alone
for name in [a for a in args if '=' not in a]:
    L, size = layout(name, m); cam.data.ortho_scale = size; it = items_of(name, m)[0]
    for view, A_ in L.items():
        if only and only != view: continue
        d, r, u = A_['d'], A_['r'], A_['u']; os_ = sum([make(name, it == i, d, -A_['c'][i] + r * A_['o'][i][0] + u * A_['o'][i][1]) for i in range(len(SETS[name]['items']))], []); cam.matrix_world = Matrix(((r[0], u[0], d[0], d[0] * 6), (r[1], u[1], d[1], d[1] * 6), (r[2], u[2], d[2], d[2] * 6), (0, 0, 0, 1))); sun.rotation_euler = (-Vector(d - r * .7 + u * 1.0)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{name}_{view}.png'); bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in os_]
    print('SET', name, 'size', round(size, 3), 'px per mm', round(1.254 / size, 2), flush=True)
