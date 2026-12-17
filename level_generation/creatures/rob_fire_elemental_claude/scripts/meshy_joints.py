"""Meshy auto-rig joints mapped into the clean mesh's frame (export/clean_v1.glb, Blender Z up, facing -Y): uniform
scale from the bounding-box height, translation from the box centre and bottom. Keys are the base skeleton's
(Mixamo) names. Writes work/meshy_joints.json.
Usage: run_creature_blender.sh ... meshy_joints.py -- <rigged glb> <clean glb>"""
import bpy, sys, os, json
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rig_glb, clean = sys.argv[sys.argv.index('--') + 1:]


def verts(o):
    deps = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(deps); me = ev.to_mesh()
    c = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices]); ev.to_mesh_clear(); return c


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=clean)
oc = verts(next(o for o in bpy.data.objects if o.type == 'MESH'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=rig_glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data:
    arm.animation_data.action = None
for b in arm.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
mc = np.concatenate([verts(o) for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm])
s = (oc[:, 2].max() - oc[:, 2].min()) / (mc[:, 2].max() - mc[:, 2].min())
cen = lambda c: np.array([(c[:, 0].max() + c[:, 0].min()) / 2, (c[:, 1].max() + c[:, 1].min()) / 2, c[:, 2].min()])
t = cen(oc) - cen(mc) * s
names = [b.name for b in arm.data.bones]
print('MAP scale', round(float(s), 5), 'bones', names)
MAP = {'Hips': 'Hips', 'Spine02': 'Spine', 'Spine01': 'Spine1', 'Spine': 'Spine2', 'neck': 'Neck', 'Head': 'Head',
       'head_end': 'HeadTop_End', 'headfront': 'HeadFront'}
for side in ('Left', 'Right'):
    MAP.update({f'{side}Shoulder': f'{side}Shoulder', f'{side}Arm': f'{side}Arm', f'{side}ForeArm': f'{side}ForeArm',
                f'{side}Hand': f'{side}Hand', f'{side}UpLeg': f'{side}UpLeg', f'{side}Leg': f'{side}Leg',
                f'{side}Foot': f'{side}Foot', f'{side}ToeBase': f'{side}ToeBase', f'{side}Toe_End': f'{side}Toe_End'})
J = {}
for b in arm.data.bones:
    key = MAP.get(b.name, 'meshy:' + b.name)
    J[key] = {'head': [round(float(x), 5) for x in np.array(arm.matrix_world @ b.head_local) * s + t],
              'tail': [round(float(x), 5) for x in np.array(arm.matrix_world @ b.tail_local) * s + t]}
json.dump({'joints': J, 'meshy_bones': names, 'scale': float(s)}, open(os.path.join(HERE, 'work', 'meshy_joints.json'), 'w'),
          indent=1)
for k, v in J.items():
    print(k, v['head'])
