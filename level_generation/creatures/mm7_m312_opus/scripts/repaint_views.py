"""Paint, step 1: the frozen mesh in sets whose parts never hide each other, each in straight views for the picture model to paint over. repaint_views.py [set ...]
-> work/repaint/<set>_<view>.png, views_<set>.json. The colours only tell the materials apart. From the pilot (../mm7_m274_opus)."""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; g = np.load(P / 'work/frozen/rig.npz'); N = [str(x) for x in g['parts']]; base = lambda n: n.split('.')[0]
VIEW = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))
S = dict(face=(['Skin', 'Eyes', 'Mouth', 'Hair'], 'Head', (0, -.055, 1.425), .54), curls=(['Bun', 'Ringlets', 'Pearls', 'Gold'], 'Head', None, None), dress=(['Bodice', 'Gusset', 'Skirt'], 'Body', None, None), apron=(['Apron', 'Band', 'Pocket', 'Bow', 'Frill'], 'Body', None, None),
    sleevel=(['Sleeve.L', 'Cuff.L'], 'Body', None, None), sleever=(['Sleeve.R', 'Cuff.R'], 'Body', None, None), handl=(['Hand.L'], 'Body', None, None), handr=(['Hand.R'], 'Body', None, None), shoes=(['Shoe'], 'Body', None, None), shears=(['Scissors'], 'Body', None, None))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; geo = {}
def image(f, data): im = bpy.data.images.load(str(P / f), check_existing=True); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return im
def make(name, keep, which, d):                               # d = view direction: faces turned away are left out, the game draws front faces only
    if which not in geo: geo[which] = np.load(P / f'work/geo_{which}.npz')
    q = geo[which]; fp = np.array([N[i] for i in q['part']]); k = np.array([n in keep or base(n) in keep for n in fp]); t = q['v'][q['f']]; k &= np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ np.array(d) > 0; u, inv = np.unique(q['f'][k], return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(q['v'][u].tolist(), [], inv.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * int(k.sum())); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    m = bpy.data.materials.new(which); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .85; x = t.nodes.new('ShaderNodeTexImage'); x.image = image(f'work/{which}_normal.png', True); nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal']); y = t.nodes.new('ShaderNodeTexImage'); y.image = image(f'work/{which}_flat.png', False); t.links.new(y.outputs[0], b.inputs['Base Color'])
    me.materials.append(m); return o
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = 1254; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .75; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.4; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
for name in (sys.argv[sys.argv.index('--') + 1:] or list(S)):
    keep, which, ctr, size = S[name]; q = np.load(P / f'work/geo_{which}.npz'); v = q['v'][np.unique(q['f'][np.array([N[i] in keep or base(N[i]) in keep for i in q['part']])])]; c = np.array(ctr) if ctr else (v.min(0) + v.max(0)) / 2; size = size or float((v.max(0) - v.min(0)).max() * 1.08); (O / f'views_{name}.json').write_text(json.dumps(dict(centre=c.tolist(), size=size, which=which, parts=keep, views=VIEW)))
    for view, (az, el) in VIEW.items():
        a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); o = make(name, keep, which, d); cam.location = Vector(c) + d * 4; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size; sun.rotation_euler = (-(d + Vector((math.sin(a - 1), -math.cos(a - 1), 1.2)))).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{name}_{view}.png'); bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
    print('SET', name, c.round(3), round(size, 3))
