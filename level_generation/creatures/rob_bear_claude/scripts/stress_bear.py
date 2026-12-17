"""Stress poses for the bear rig (clay renders, side and three-quarter): rest, stride, head turn + down, rear up,
right-paw swipe, lying on the side. Rotation signs (world, forward -Y): a leg swings forward with a negative X
rotation; +Z turns toward +X (the bear's left).

    stress_bear.py <rig.blend> <out prefix>
"""
import bpy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posing  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
src, out = argv
bpy.ops.wm.open_mainfile(filepath=src)
rig = bpy.data.objects['Bear_Rig']
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.show_cavity = True
sh.color_type = 'SINGLE'
sh.single_color = (0.78, 0.72, 0.64)
sh.background_type = 'VIEWPORT'
sh.background_color = (0.82, 0.82, 0.8)
sc.render.resolution_x, sc.render.resolution_y = 560, 420
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE')
R = posing.rotate_world


def stride():
    R(rig, 'UpperArm_L', 'X', -35)
    R(rig, 'ForeArm_L', 'X', 25)
    R(rig, 'UpperArm_R', 'X', 30)
    R(rig, 'ForeArm_R', 'X', -10)
    R(rig, 'Thigh_L', 'X', 30)
    R(rig, 'Shin_L', 'X', -15)
    R(rig, 'Thigh_R', 'X', -35)
    R(rig, 'Shin_R', 'X', 30)


def head():
    R(rig, 'Neck1', 'Z', 30)
    R(rig, 'Head', 'Z', 15)
    R(rig, 'Neck1', 'X', 20)
    R(rig, 'Head', 'X', 15)


def rear():
    R(rig, 'Spine1', 'X', -40)
    R(rig, 'Thigh_L', 'X', 40)
    R(rig, 'Thigh_R', 'X', 40)
    R(rig, 'UpperArm_L', 'X', -30)
    R(rig, 'UpperArm_R', 'X', -30)
    R(rig, 'ForeArm_L', 'X', 60)
    R(rig, 'ForeArm_R', 'X', 60)


def swipe():
    R(rig, 'Scapula_R', 'X', -15)
    R(rig, 'UpperArm_R', 'X', -85)
    R(rig, 'UpperArm_R', 'Y', 25)
    R(rig, 'ForeArm_R', 'X', 35)
    R(rig, 'FrontPaw_R', 'X', 40)
    R(rig, 'Neck1', 'Z', -15)


def side():
    R(rig, 'Spine1', 'Y', 85)
    R(rig, 'Thigh_L', 'Y', -40)
    R(rig, 'UpperArm_L', 'Y', -40)


POSES = {'rest': lambda: None, 'stride': stride, 'head': head, 'rear': rear, 'swipe': swipe, 'side': side}
cams = {'s': (Vector((-1, 0, 0)), 1.25), 'q': (Vector((-0.65, -0.65, 0.4)), 1.35)}
t = Vector((0, 0, 0.38))
for pname, fn in POSES.items():
    posing.reset(rig)
    fn()
    for cname, (d, s) in cams.items():
        cd = bpy.data.cameras.new(cname)
        cd.type = 'ORTHO'
        cd.ortho_scale = s
        cam = bpy.data.objects.new(cname, cd)
        sc.collection.objects.link(cam)
        loc = t + d.normalized() * 4
        cam.matrix_world = Matrix.Translation(loc) @ (t - loc).normalized().to_track_quat('-Z', 'Y').to_matrix(
        ).to_4x4()
        sc.camera = cam
        sc.render.filepath = f'{out}_{pname}_{cname}.png'
        bpy.ops.render.render(write_still=True)
print('STRESS', out, list(POSES))
