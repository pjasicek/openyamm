"""Render a review strip of exported GLBs: blender --background --python review.py -- out.png a.glb b.glb ..."""
import math
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
out, files = args[0], args[1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
x = 0.0
zmax = 1.0
for f in files:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f)
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    xs = [(o.matrix_world @ Vector(c)).x for o in new for c in o.bound_box]
    w = max(xs) - min(xs)
    zmax = max([zmax] + [(o.matrix_world @ Vector(c)).z for o in new for c in o.bound_box])
    for o in new:
        o.location.x += x - min(xs)
    x += w + 2.0
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
d = max(x, zmax * 3.2)
cam.location = (x / 2, -d * 0.75, zmax * 0.5)
cam.data.clip_end = d * 10
cam.data.clip_start = d * 0.001
cam.rotation_euler = (math.radians(90), 0, 0)
cam.data.lens = 35
scene.camera = cam
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), math.radians(20), math.radians(-30))
scene.collection.objects.link(sun)
world = bpy.data.worlds.new('w')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.25, 0.27, 1)
scene.world = world
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x, scene.render.resolution_y = 1600, 600
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
