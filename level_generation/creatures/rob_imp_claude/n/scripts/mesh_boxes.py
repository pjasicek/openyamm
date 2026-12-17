"""Posed mesh boxes of a skinned GLB in Blender (debug). Args: <glb> [action] [frame]"""
import bpy, sys
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
if len(a) > 1:
    arm.animation_data_create(); arm.animation_data.action = bpy.data.actions[a[1]]
    sc.frame_set(int(a[2]) if len(a) > 2 else int(bpy.data.actions[a[1]].frame_range[0]))
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
for o in sc.objects:
    if o.type != 'MESH': continue
    e = o.evaluated_get(dg); m = e.to_mesh()
    P = np.array([e.matrix_world @ v.co for v in m.vertices]); e.to_mesh_clear()
    print('BOX', o.name, len(P), P.min(0).round(3).tolist(), P.max(0).round(3).tolist(), 'parent', o.parent.name if o.parent else None)
for b in ('Bip01 Head', 'Bip01 Pelvis', 'Bip01 L Foot', 'Bip01 L Toe0'):
    print('JOINT', b, [round(x, 3) for x in (arm.matrix_world @ arm.pose.bones[b].head)])
