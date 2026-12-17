"""Clip sheet frames: every action of the bear rig rendered at evenly spaced frames from one or more views, on a floor
plane (workbench clay, or the material colours with --textured). Writes <out>/<clip>_<view>_<i>.png and prints them.

    render_clips.py -- <anim.blend> <out dir> [--views side,q] [--n 8] [--clips A,B] [--textured] [--res 360]
"""
import bpy
import os
import sys

from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
src, out = argv[0], argv[1]
opt = dict(zip(argv[2::2], argv[3::2])) if '--textured' not in argv else \
    dict(zip([a for a in argv[2:] if a != '--textured'][::2], [a for a in argv[2:] if a != '--textured'][1::2]))
views = opt.get('--views', 'side,q').split(',')
n = int(opt.get('--n', 8))
res = int(opt.get('--res', 360))
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
rig = bpy.data.objects['Bear_Rig']
mesh = bpy.data.objects['Bear']
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.show_cavity = True
sh.show_shadows = True
sh.color_type = 'TEXTURE' if '--textured' in argv else 'OBJECT'
sh.background_type = 'VIEWPORT'
sh.background_color = (0.80, 0.82, 0.84)
sc.render.resolution_x, sc.render.resolution_y = res, int(res * 0.75)
for o in bpy.data.objects:
    if o not in (rig, mesh) and o.type == 'MESH':
        o.hide_render = True
mesh.color = (0.55, 0.42, 0.30, 1)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
floor = bpy.context.active_object
floor.color = (0.45, 0.47, 0.45, 1)
CAMS = {'side': (Vector((-1, 0, 0)), 1.7), 'q': (Vector((-0.6, -0.75, 0.35)), 1.8), 'front': (Vector((0, -1, 0.1)), 1.5),
        'back': (Vector((0.2, 1, 0.25)), 1.6), 'top': (Vector((0, 0.0001, 1)), 1.7)}
cams = {}
t = Vector((0, -0.05, 0.40))
for name in views:
    d, s = CAMS[name]
    cd = bpy.data.cameras.new(name)
    cd.type = 'ORTHO'
    cd.ortho_scale = s
    cam = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(cam)
    loc = t + d.normalized() * 5
    cam.matrix_world = Matrix.Translation(loc) @ (t - loc).normalized().to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    cams[name] = cam
clips = opt['--clips'].split(',') if '--clips' in opt else [a.name for a in bpy.data.actions]
for clip in clips:
    act = bpy.data.actions[clip]
    rig.animation_data.action = act
    if len(getattr(act, 'slots', [])):
        rig.animation_data.action_slot = act.slots[0]
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    loop = clip in ('Standing', 'Walking', 'Running')
    frames = [f0 + (f1 - f0) * i / (n if loop else n - 1) for i in range(n)]
    for i, f in enumerate(frames):
        sc.frame_set(int(f), subframe=f - int(f))
        for name, cam in cams.items():
            sc.camera = cam
            sc.render.filepath = os.path.join(out, f'{clip}_{name}_{i}.png')
            bpy.ops.render.render(write_still=True)
    print('RENDERED', clip, [round(f, 2) for f in frames], flush=True)
