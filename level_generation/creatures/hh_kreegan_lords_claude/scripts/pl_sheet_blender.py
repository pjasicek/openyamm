"""Blender: render work/body/hh_pitlord_body.glb at the poses of sheet_poses.json (front three-quarter, party eye
height ~0.55 of the body), a bone-coloured cylinder as the scythe haft; frames to work/body/sheet/."""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

work = sys.argv[sys.argv.index('--') + 1]
poses = json.load(open(os.path.join(work, 'sheet_poses.json')))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30
bpy.ops.import_scene.gltf(filepath=os.path.join(work, 'hh_pitlord_body.glb'))
arm = [o for o in scene.objects if o.type == 'ARMATURE'][0]
for o in scene.objects:
    if o.type == 'MESH' and any(k in o.name for k in ('LOD1', 'LOD2', 'LOD3', 'Shadow')):
        o.hide_render = True
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'OBJECT'
for o in scene.objects:
    o.color = (0.62, 0.42, 0.40, 1)
scene.display.shading.show_cavity = True
scene.render.resolution_x, scene.render.resolution_y = 360, 480
scene.render.film_transparent = False
scene.world = bpy.data.worlds.new('w')
scene.display.shading.background_type = 'VIEWPORT'
cam = bpy.data.cameras.new('cam')
cam.lens = 50
co = bpy.data.objects.new('cam', cam)
scene.collection.objects.link(co)
scene.camera = co
yaw = math.radians(35)
dist = 5.6
target = Vector((0, -0.4, 1.1))
co.location = Vector((math.sin(yaw) * dist, -math.cos(yaw) * dist, 1.0))
co.rotation_euler = (target - co.location).to_track_quat('-Z', 'Y').to_euler()
# floor line
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
floor = bpy.context.object
fm = bpy.data.materials.new('floor')
fm.diffuse_color = (0.35, 0.35, 0.38, 1)
floor.data.materials.append(fm)
floor.color = (0.3, 0.3, 0.33, 1)
bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=1.0)
haft = bpy.context.object
hm = bpy.data.materials.new('haft')
hm.diffuse_color = (0.9, 0.85, 0.6, 1)
haft.data.materials.append(hm)
haft.color = (0.95, 0.85, 0.3, 1)
bpy.ops.mesh.primitive_cone_add(radius1=0.07, depth=0.2)
tip = bpy.context.object
tip.data.materials.append(hm)
tip.color = (1.0, 0.3, 0.1, 1)
out = os.path.join(work, 'sheet')
os.makedirs(out, exist_ok=True)


def conv(p):
    return Vector((p[0], -p[2], p[1]))


for i, p in enumerate(poses):
    act = bpy.data.actions.get(p['clip'])
    arm.animation_data.action = act
    f = p['t'] * 30 + act.frame_range[0] * 0
    scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    a, b = conv(p['a']), conv(p['b'])
    d = b - a
    haft.location = (a + b) / 2
    haft.scale = (1, 1, d.length)
    haft.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    tip.location = b
    tip.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(out, f'{i:03d}_{p["clip"]}_{p["t"]:.3f}.png')
    bpy.ops.render.render(write_still=True)
print('SHEET_FRAMES', len(poses))
