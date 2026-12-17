"""Rest joint positions (Blender world, Z up, facing -Y) of the base GLB's armature, bone heads and tails, and the
body primitive's bounds. Writes work/base/joints.json.
Usage: run_creature_blender.sh ... base_joints.py -- <base glb>"""
import bpy, sys, os, json
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args[0])
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data:
    arm.animation_data.action = None
for b in arm.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
J = {}
for b in arm.data.bones:
    J[b.name] = {'head': [round(float(x), 5) for x in arm.matrix_world @ b.head_local],
                 'tail': [round(float(x), 5) for x in arm.matrix_world @ b.tail_local],
                 'parent': b.parent.name if b.parent else None}
meshes = {o.name: [m.name for m in o.data.materials] for o in bpy.data.objects if o.type == 'MESH'}
json.dump({'joints': J, 'meshes': meshes, 'armature': arm.name}, open(os.path.join(HERE, 'work', 'base', 'joints.json'), 'w'),
          indent=1)
for n in ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand',
          'LeftHandMiddle1', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase'):
    print(n, J[n]['head'], J[n]['tail'])
print('MESHES', meshes)
