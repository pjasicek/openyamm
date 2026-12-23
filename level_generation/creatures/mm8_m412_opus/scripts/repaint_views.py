"""Second paint, step 1: the frozen body mesh split into three sets (cloth without the sash; sash and belt; sword hand), each with four straight
views for the picture model to paint over, and its own upload GLB with the frozen UVs. repaint_views.py -> work/repaint/<set>_<view>.png, <set>_upload.glb, views.json"""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; O.mkdir(exist_ok=True); g = np.load(P / 'work/geo_Body.npz'); N = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]
S = dict(sash=['Sash', 'Knot', 'Tail_long', 'Tail_short', 'Belt', 'Buckle', 'Buckle_pin'], hand=['Hand']); used = {N[i] for i in np.unique(g['part'])}; S['cloth'] = sorted(used - set(S['sash']) - set(S['hand']))
COL = dict(Shirt=(.78, .77, .74), Collar=(.78, .77, .74), Cuff=(.78, .77, .74), Trousers=(.55, .53, .49), Boot=(.25, .13, .07), Hook=(.2, .2, .21), Sash=(.12, .32, .05), Knot=(.12, .32, .05), Tail=(.12, .32, .05), Belt=(.2, .06, .03), Buckle=(.7, .5, .15), Hand=(.55, .33, .23))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; info = {}
def make(name, parts):
    fp = np.array([N[i] for i in g['part'][g['f'][:, 0]]]); k = np.isin(fp, parts); f = g['f'][k]; u, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], f.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', g['uv'][k].ravel()); me.normals_split_custom_set(g['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    fam = [next(c for c in COL if n.startswith(c)) for n in fp[k]]; names = sorted(set(fam)); im = bpy.data.images.load(str(P / 'work/Body_normal.png'), check_existing=True); im.colorspace_settings.name = 'Non-Color'
    for c in names:
        m = bpy.data.materials.new(c); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*COL[c], 1); b.inputs['Roughness'].default_value = .8; x = t.nodes.new('ShaderNodeTexImage'); x.image = im; nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal']); me.materials.append(m)
    me.polygons.foreach_set('material_index', [names.index(c) for c in fam]); return o
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.render.resolution_x = sc.render.resolution_y = 1254; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .5, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.3; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
for name, parts in S.items():
    o = make(name, parts); v = np.array([x.co[:] for x in o.data.vertices]); c = (v.min(0) + v.max(0)) / 2; size = float((v.max(0) - v.min(0)).max() * 1.08); info[name] = dict(centre=c.tolist(), size=size)
    for x in list(sc.collection.objects):
        if x.type == 'MESH': x.hide_render = x is not o
    for view, az in (('front', 0), ('left', 90), ('back', 180), ('right', -90)):
        a = math.radians(az); d = Vector((math.sin(a), -math.cos(a), 0)); cam.location = Vector(c) + d * 4; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size; sun.rotation_euler = (-(d + Vector((math.sin(a - 1), -math.cos(a - 1), 1.2)))).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{name}_{view}.png'); bpy.ops.render.render(write_still=True)
    one = bpy.data.materials.new('Paint'); one.use_nodes = True; o.data.materials.clear(); o.data.materials.append(one); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=str(O / f'{name}_upload.glb'), use_selection=True, export_format='GLB', export_animations=False, export_yup=True); print('SET', name, len(o.data.polygons), info[name])
(O / 'views.json').write_text(json.dumps(info, indent=1))
