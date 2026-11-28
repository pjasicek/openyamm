"""Apply the accepted GLB's Attack to the existing Blender rig without touching its other actions.

blender -b -P scripts/apply_mm9_claw.py -- fitted.glb input.blend output.blend [verify.glb]
"""
from pathlib import Path
import sys

import bpy
from mathutils import Matrix

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / 'claude_shared/floor'))
from glb_pose import Glb, Model

args = sys.argv[sys.argv.index('--') + 1:]
source, original, output = map(Path, args[:3])
model = Model(Glb(source))
nodes = {node.get('name'): i for i, node in enumerate(model.glb.json['nodes'])}
bpy.ops.wm.open_mainfile(filepath=str(original.resolve()))
rig = bpy.data.objects['Rig']
scene = bpy.context.scene
scene.render.fps = 30
scene.render.fps_base = 1
rig.animation_data_create()
rig.animation_data.action = None
previous = bpy.data.actions.get('Attack')
if previous:
    bpy.data.actions.remove(previous)
action = bpy.data.actions.new('Attack')
action.use_fake_user = True
rig.animation_data.action = action
basis = Matrix.Rotation(1.5707963267948966, 4, 'X')
rest = model.world({})
rig_inverse = rig.matrix_world.inverted()
# Each exporter's bone basis may differ. Transfer each world-space pose as a delta from its own bind pose.
offsets = {bone.name: (basis @ Matrix(rest[nodes[bone.name]])).inverted_safe() @ rig.matrix_world @ bone.bone.matrix_local
           for bone in rig.pose.bones if bone.name in nodes}
times = model.clip_times('Attack')
for t in times:
    frame = round(30*t)
    scene.frame_set(frame)
    world = model.world(model.sample('Attack', t))
    target = {name: rig_inverse @ basis @ Matrix(world[nodes[name]]) @ offset for name, offset in offsets.items()}
    for bone in rig.pose.bones:
        name = bone.name
        if name not in target:
            continue
        kwargs = {}
        if bone.parent:
            kwargs['parent_matrix'] = target.get(bone.parent.name, bone.parent.matrix)
            kwargs['parent_matrix_local'] = bone.parent.bone.matrix_local
        local = bone.bone.convert_local_to_pose(target[name], bone.bone.matrix_local, invert=True, **kwargs)
        location, rotation, scale = local.decompose()
        rotation.make_compatible(bone.rotation_quaternion)
        bone.rotation_mode = 'QUATERNION'
        bone.location, bone.rotation_quaternion, bone.scale = location, rotation, scale
        for part in ('location', 'rotation_quaternion', 'scale'):
            bone.keyframe_insert(data_path=part, frame=frame, group=name)
action.use_frame_range = True
action.frame_start, action.frame_end = 0, round(30*times[-1])
rig.animation_data.action = None
for bone in rig.pose.bones:
    bone.matrix_basis = Matrix.Identity(4)
scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()))
if len(args) == 4:
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    bpy.data.objects['Body'].select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=str(Path(args[3]).resolve()), use_selection=True, export_format='GLB',
                               export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                               export_frame_step=1, export_def_bones=False, export_materials='NONE',
                               export_reset_pose_bones=True, export_anim_slide_to_zero=True)
