"""Workbench renders of Body from explicit view directions around a point (ortho), optional pose.
Args: <blend> <out prefix> <cx,cy,cz,size> <dx,dy,dz;dx,dy,dz;...> [action:frame]
A view direction points from the target toward the camera. Colours by face attribute `fpart` when present."""
import bpy, sys
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[0], a[1]
cx, cy, cz, size = [float(x) for x in a[2].split(',')]
dirs = [[float(x) for x in d.split(',')] for d in a[3].split(';')]
POSE = a[4] if len(a) > 4 else None
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
body = bpy.data.objects['Body']
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not body: o.hide_render = True
rig = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
if POSE and rig:
    act, fr = POSE.split(':')
    rig.animation_data_create(); rig.animation_data.action = bpy.data.actions[act]
    sc.frame_set(int(fr))
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'SINGLE'; sc.display.shading.single_color = (.7, .7, .7)
sc.display.shading.show_cavity = True
sc.render.resolution_x = sc.render.resolution_y = 600
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = size; cam.data.clip_start = 0.01; cam.data.clip_end = 100
cen = Vector((cx, cy, cz))
for k, d in enumerate(dirs):
    d = Vector(d).normalized()
    cam.location = cen + d * 1.5
    up = 'Y' if abs(d.z) < 0.95 else 'X'
    cam.rotation_euler = (-d).to_track_quat('-Z', up).to_euler()
    sc.render.filepath = f'{OUT}.{k}.png'; bpy.ops.render.render(write_still=True)
print('LOOKDIRS', OUT, len(dirs))
