"""Render the rest-pose model of work/base.blend (clay, Workbench studio light with cavity, transparent film) from the five
HD-master views: 00 three-quarter (front-left, slightly above), 01 front, 02 back, 03 left (creature faces image
left), 04 right. These are the shape authority for the Codex hellworld repaint: the masters must match the mesh
Meshy paints, and the old masters no longer match it (the Gloamer's arms were lengthened after Smart Topology).
Args: -- <out_dir> <width> <height> [object names...]   (the creature faces -Y in Blender)"""
import bpy, os, sys, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
out, W, H = a[0], int(a[1]), int(a[2])
names = a[3:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'base.blend'))
for rig in (o for o in bpy.data.objects if o.type == 'ARMATURE'):
    if rig.animation_data:
        rig.animation_data.action = None
    for b in rig.pose.bones:
        b.matrix_basis.identity()
bpy.context.view_layer.update()
objs = [bpy.data.objects[n] for n in names] if names else [o for o in bpy.data.objects if o.type == 'MESH']
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = o not in objs
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for o in objs:
    e = o.evaluated_get(dg)
    pts += [e.matrix_world @ v.co for v in e.data.vertices]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
c = (lo + hi) / 2; size = (hi - lo).length
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.72, 0.70, 0.68); sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_shadows = False
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam


def look(loc, target):
    fwd = (Vector(target) - Vector(loc)).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd)
    return Matrix.Translation(Vector(loc)) @ Matrix((right, up, -fwd)).transposed().to_4x4()


views = {'00_three_quarter': (-35, 12), '01_front': (0, 4), '02_back': (180, 4), '03_left': (90, 4),
         '04_right': (-90, 4)}
os.makedirs(out, exist_ok=True)
for name, (az, el) in views.items():
    # az 0 = camera in front (-Y); positive az moves the camera toward the creature's left (+X)
    t, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(t) * math.cos(e), -math.cos(t) * math.cos(e), math.sin(e)))
    cam.matrix_world = look(c + d * size * 3, c)
    # fit: project the points into the camera plane
    inv = cam.matrix_world.inverted()
    q = [inv @ p for p in pts]
    w = max(p.x for p in q) - min(p.x for p in q); h = max(p.y for p in q) - min(p.y for p in q)
    cx = (max(p.x for p in q) + min(p.x for p in q)) / 2; cy = (max(p.y for p in q) + min(p.y for p in q)) / 2
    cam.matrix_world = cam.matrix_world @ Matrix.Translation((cx, cy, 0))
    cd.ortho_scale = (max(w, h * W / H) if W >= H else max(h, w * H / W)) / 0.84
    sc.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', name, round(w, 3), round(h, 3))
