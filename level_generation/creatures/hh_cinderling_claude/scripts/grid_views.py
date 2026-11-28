"""Orthographic front (x-z) and left-side (y-z) clay renders with fixed framing for reading joint positions, plus
optional joint markers from a json ({name: [x,y,z]}). Args: -- <blend> <out prefix> [joints.json] [cx cy cz scale]"""
import bpy, sys, os, math, json
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
out = os.path.abspath(a[1]); J = json.load(open(a[2])) if len(a) > 2 and a[2] != '-' else {}
cx, cy, cz, S = (float(x) for x in a[3:7]) if len(a) > 6 else (0.0, 0.2, 0.75, 1.9)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_xray = bool(J); sh.xray_alpha = 0.35
sh.background_type = 'VIEWPORT'; sh.background_color = (0.8, 0.8, 0.78)
for o in bpy.data.objects:
    if o.type == 'ARMATURE': o.hide_render = True
mat = bpy.data.materials.new('m'); mat.diffuse_color = (0.85, 0.82, 0.8, 1)
for n, p in J.items():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, location=p)
    o = bpy.context.object; o.name = 'J_' + n
    m = bpy.data.materials.new(n); m.diffuse_color = (1, 0.1, 0.1, 1) if p[0] < -1e-3 else (0.1, 0.3, 1, 1) if p[0] > 1e-3 else (0.1, 0.8, 0.1, 1)
    o.data.materials.append(m); o.show_in_front = True
sc.render.resolution_x = sc.render.resolution_y = 950
for v, loc, rot in (('front', (cx, cy - 5, cz), (math.pi / 2, 0, 0)), ('side', (cx + 5, cy, cz), (math.pi / 2, 0, math.pi / 2))):
    cd = bpy.data.cameras.new(v); cd.type = 'ORTHO'; cd.ortho_scale = S
    cam = bpy.data.objects.new(v, cd); sc.collection.objects.link(cam); cam.location = loc; cam.rotation_euler = rot
    sc.camera = cam; sc.render.filepath = f'{out}_{v}.png'; bpy.ops.render.render(write_still=True)
json.dump({'c': [cx, cy, cz], 'S': S, 'px': 950}, open(out + '_frame.json', 'w'))
