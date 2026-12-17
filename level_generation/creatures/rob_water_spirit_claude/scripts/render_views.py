"""Review renders of a GLB (rest pose, LOD0 only; wide frame for the water spirit's tail): Maestro's five views (front, 3/4 right, right side, 3/4 back,
back) full figure, plus head front / 3/4 / side / back close-ups. Eevee, grey sky, one sun.
Usage: run_creature_blender.sh ... render_views.py -- <glb> <out_prefix> [extra glb placed as is ...]"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
glb, out = args[0], args[1]
os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
for path in [glb] + args[2:]:
    bpy.ops.import_scene.gltf(filepath=path)
for arm in (o for o in bpy.data.objects if o.type == 'ARMATURE'):
    if arm.animation_data:
        arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis.identity()
for o in bpy.data.objects:
    if o.type == 'MESH' and ('LOD' in o.name or 'Shadow' in o.name or 'LOD' in o.data.name or 'Shadow' in o.data.name
                             or o.name.startswith('Icosphere')):
        o.hide_render = True
bpy.context.view_layer.update()
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.45, 0.47, 0.52, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 2.5; sun.rotation_euler = (math.radians(45), 0, math.radians(200))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
dg = bpy.context.evaluated_depsgraph_get()
mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
co = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in o.evaluated_get(dg).data.vertices])
                     for o in mesh_objs])
top = float(np.percentile(co[:, 2], 99.9)); bot = float(co[:, 2].min())
# glTF import: +Y up in file -> Blender Z up; the creature faces -Y
views = (('v0', 0), ('v1', 45), ('v2', 90), ('v3', 135), ('v4', 180))
sc.render.resolution_x = 1000; sc.render.resolution_y = 700   # the tail spreads wide
span = float(max(np.ptp(co[:, 0]), np.ptp(co[:, 1]))); cam.data.ortho_scale = max((top - bot) * 1.43, span) * 1.08
ctr = Vector((float(co[:, 0].min() + co[:, 0].max()) / 2, float(co[:, 1].min() + co[:, 1].max()) / 2, (top + bot) / 2))
for name, az in views:
    a = math.radians(az)
    d = Vector((math.sin(a), math.cos(a), -0.03)); d.normalize()
    cam.location = ctr - d * 6; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{name}.png'; bpy.ops.render.render(write_still=True)
# head close-ups (body head: highest skinned-mesh vertices of the first glb's meshes)
body = [o for o in mesh_objs if o.parent and o.parent.type == 'ARMATURE'] or mesh_objs
bco = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in o.evaluated_get(dg).data.vertices]) for o in body])
htop = float(np.percentile(bco[:, 2], 99.95))
hc = Vector((float(np.median(bco[bco[:, 2] > htop - 0.2][:, 0])), float(np.median(bco[bco[:, 2] > htop - 0.2][:, 1])),
             htop - 0.11))
sc.render.resolution_x = sc.render.resolution_y = 600
cam.data.ortho_scale = 0.36
for name, az in (('head_front', 0), ('head_q', 40), ('head_side', 90), ('head_back', 180)):
    a = math.radians(az)
    d = Vector((math.sin(a), math.cos(a), -0.05)); d.normalize()
    cam.location = hc - d * 4; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{name}.png'; bpy.ops.render.render(write_still=True)
print('RENDERED', out)
