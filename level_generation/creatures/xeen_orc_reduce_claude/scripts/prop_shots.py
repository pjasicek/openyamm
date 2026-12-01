"""Textured renders of a rigid attachment GLB (LOD0, or LOD1 with LEVEL=1) from six directions, orthographic, for the
before/after prop sheets. Usage: blender -b -P prop_shots.py -- <glb> <out dir> <label> [res]"""
import bpy, math, os, sys
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
glb, out, label = a[:3]; res = int(a[3]) if len(a) > 3 else 480
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb)
lvl = int(os.environ.get('LEVEL', '0'))
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
main = meshes[0]
if lvl:
    import json, struct
    raw = open(glb, 'rb').read(); n = struct.unpack_from('<I', raw, 12)[0]; doc = json.loads(raw[20:20 + n])
    want = doc['meshes'][doc['meshes'][0]['extras']['openyamm_lods'][lvl - 1]]['name']
    main = next((o for o in meshes if o.data.name == want), None) or next(o for o in meshes if want in o.name)
for o in meshes:
    o.hide_render = o is not main
sc = bpy.context.scene
P = [main.matrix_world @ Vector(c) for c in main.bound_box]
lo = Vector([min(p[k] for p in P) for k in range(3)]); hi = Vector([max(p[k] for p in P) for k in range(3)])
ctr = (lo + hi) / 2; size = (hi - lo).length
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * 1.05; cam.data.clip_end = 50
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.2
sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (.30, .31, .34, 1)
sc.view_settings.view_transform = 'Standard'; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = sc.render.resolution_y = res
os.makedirs(out, exist_ok=True)
for name, d in {'front': (0, -1, .1), 'q34': (.7, -.7, .25), 'side': (1, 0, .1), 'back': (0, 1, .15), 'top': (.1, -.2, 1), 'low': (.5, -.6, -.6)}.items():
    dv = Vector(d).normalized(); cam.location = ctr + dv * size * 3
    cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(out, f'{label}__{name}.png'); bpy.ops.render.render(write_still=True)
print('PROP SHOTS', label)
