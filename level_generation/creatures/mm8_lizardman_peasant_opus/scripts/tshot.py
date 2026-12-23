"""tshot.py <out.png> <size m> <pixels> <tier a|b|c|all> <view:centre x,y,z> ...: the painted game mesh in the stand pose of the bind, straight from work/geo_*.npz and work/maps. Views: azimuth,elevation:x,y,z.
Rows = tiers, columns = views."""
import bpy, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; WEAK = 'weak' in sys.argv; M = P / ('work/weak' if WEAK else 'work/maps'); a = sys.argv[sys.argv.index('--') + 1:]; out, size, px, tiers, views = a[0], float(a[1]), int(a[2]), a[3], a[4:]; tiers = list('abc') if tiers == 'all' else tiers.split(',')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = px; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.42, .44, .48, 1); bg.inputs[1].default_value = .7
for e, d in ((2.6, (-.5, .8, -.9)), (.8, (.9, .3, -.3))): s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = e; s.data.angle = .3; s.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(s)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = size; sc.collection.objects.link(cam); sc.camera = cam; ims = []
def img(p, data=False): i = bpy.data.images.load(str(p)); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i
obj = {}
for which, stem in (('Head', 'm400_head'), ('Body', 'm400')):
    if not (M / f'{stem}_basecolor.png').exists(): continue
    q = np.load(P / (f'work/weak/pose_{which}.npz' if WEAK else f'work/geo_{which}.npz')); me = bpy.data.meshes.new(which); me.from_pydata(q['v'].tolist(), [], q['f'].tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'].ravel()); me.polygons.foreach_set('use_smooth', [True] * len(q['f'])); me.normals_split_custom_set(q['n'].reshape(-1, 3).tolist()); o = bpy.data.objects.new(which, me); sc.collection.objects.link(o); m = bpy.data.materials.new(which); m.use_nodes = True; m.use_backface_culling = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); me.materials.append(m)
    tx = lambda i: (lambda n: (setattr(n, 'image', i), n)[1])(t.nodes.new('ShaderNodeTexImage')); c = tx(img(M / f'{stem}_basecolor.png')); r = tx(img(M / f'{stem}_orm.png', True)); n = tx(img(M / f'{stem}_normal.png', True)); nm = t.nodes.new('ShaderNodeNormalMap'); sp = t.nodes.new('ShaderNodeSeparateColor'); L = t.links.new; L(c.outputs[0], b.inputs['Base Color']); L(n.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal']); L(r.outputs[0], sp.inputs[0]); L(sp.outputs[1], b.inputs['Roughness']); L(sp.outputs[0], b.inputs['Specular IOR Level']); obj[which] = (c, stem)
S = np.zeros((len(tiers) * px, len(views) * px, 4), 'f4')
for i, k in enumerate(tiers):
    for c, stem in obj.values():
        f = M / f'tier_{stem}_m400_{k}.png'
        if f.exists(): c.image = img(f)
    for j, v in enumerate(views):
        A, C = v.split(':'); az, el = (math.radians(float(x)) for x in A.split(',')); C = Vector([float(x) for x in C.split(',')]); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); cam.location = C + d * 4; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); f = P / f'work/tmp/ts_{Path(out).stem}_{i}{j}.png'; sc.render.filepath = str(f); bpy.ops.render.render(write_still=True); z = bpy.data.images.load(str(f)); z.colorspace_settings.name = 'Non-Color'; S[(len(tiers) - 1 - i) * px:(len(tiers) - i) * px, j * px:(j + 1) * px] = np.array(z.pixels[:], 'f4').reshape(px, px, 4)
z = bpy.data.images.new('s', S.shape[1], S.shape[0]); z.colorspace_settings.name = 'Non-Color'; z.pixels = S.ravel(); z.filepath_raw = str(P / 'review' / out); z.file_format = 'PNG'; z.save(); print('SHOT', out)
