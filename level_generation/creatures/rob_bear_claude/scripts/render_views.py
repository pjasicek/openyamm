"""Clay (or textured) orthographic renders of a .glb or .blend at named views.

    render_views.py <in.glb|in.blend> <out prefix> <view>... [--textured] [--bones] [--action NAME --frame F]

A view is name:dx,dy,dz:tx,ty,tz:scale (camera direction from the target, target point, ortho scale), e.g.
front:0,-1,0:0,0,0.35:0.9. Blender frame: forward -Y, up Z, character left +X.
"""
import bpy
import sys

from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
textured = '--textured' in argv
bones = '--bones' in argv
action = frame = None
if '--action' in argv:
    action = argv[argv.index('--action') + 1]
    frame = int(argv[argv.index('--frame') + 1])
args = [a for a in argv if not a.startswith('--')]
if action:
    args = [a for a in args if a not in (action, str(frame))]
src, out, views = args[0], args[1], args[2:]
if src.endswith('.blend'):
    bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
if action:
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    rig.animation_data_create()
    rig.animation_data.action = bpy.data.actions[action]
    sc.frame_set(frame)
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.show_cavity = not textured
sh.color_type = 'TEXTURE' if textured else 'SINGLE'
sh.single_color = (0.78, 0.72, 0.64)
sh.background_type = 'VIEWPORT'
sh.background_color = (0.82, 0.82, 0.8)
sh.show_xray = bones
sh.xray_alpha = 0.6
sc.render.resolution_x, sc.render.resolution_y = 800, 600
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('grid'):
        o.hide_render = True
for v in views:
    name, d, t, s = v.split(':')
    d = Vector([float(c) for c in d.split(',')]).normalized()
    t = Vector([float(c) for c in t.split(',')])
    cd = bpy.data.cameras.new(name)
    cd.type = 'ORTHO'
    cd.ortho_scale = float(s)
    cd.clip_start = 0.01
    cd.clip_end = 20
    cam = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(cam)
    loc = t + d * 4
    up = 'Y'
    cam.matrix_world = Matrix.Translation(loc) @ (t - loc).normalized().to_track_quat('-Z', up).to_matrix().to_4x4()
    sc.camera = cam
    sc.render.filepath = f'{out}_{name}.png'
    bpy.ops.render.render(write_still=True)
print('RENDERED', out, len(views))
