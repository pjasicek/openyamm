"""Clay close-ups of a GLB (rest pose, armature cleared, LOD0 only): orthographic, one sun, grey sky.
Usage: run_creature_blender.sh ... render_close.py -- <glb> <out_prefix> <cx,cy,cz> <ortho size> <az:el>[,<az:el>...]
Azimuth 0 looks from the front (-Y) toward +Y, 90 from +X. Writes <out_prefix>_<az>_<el>.png (600 px)."""
import bpy, sys, os, math
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
glb, out = args[0], args[1]
ctr = Vector(tuple(float(x) for x in args[2].split(',')))
size = float(args[3])
views = [tuple(float(x) for x in v.split(':')) for v in args[4].split(',')]
os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        if o.animation_data:
            o.animation_data.action = None
        for b in o.pose.bones:
            b.matrix_basis.identity()
    if o.type == 'MESH' and ('LOD' in o.name or 'Shadow' in o.name or o.name.startswith('Icosphere')):
        o.hide_render = True
mat = bpy.data.materials.new('clay')
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bsdf.inputs['Base Color'].default_value = (0.6, 0.55, 0.5, 1)
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.data.materials.clear(); o.data.materials.append(mat)
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.52, 0.56, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.0; sun.rotation_euler = (math.radians(40), 0, math.radians(-20))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = size
sc.render.resolution_x = sc.render.resolution_y = 600
for az, el in views:
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)))
    cam.location = ctr - d * 5; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.clip_end = 20
    sc.render.filepath = f'{out}_{int(az)}_{int(el)}.png'; bpy.ops.render.render(write_still=True)
