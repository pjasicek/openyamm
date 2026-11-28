"""Transfer revised animation to the frozen textured body and ground the exact reduced mesh."""
import bpy
import numpy as np
from mathutils import Matrix,Vector
from pathlib import Path

p=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(p/"work/body_uv.blend"))
body=bpy.data.objects["Body"]
rig=bpy.data.objects["Rig"]
scene=bpy.context.scene
rig.animation_data_clear()
for action in list(bpy.data.actions):
    bpy.data.actions.remove(action)
with bpy.data.libraries.load(str(p/"work/anim_final.blend"),link=False) as (source,dest):
    dest.actions=source.actions
rig.animation_data_create()
names=[a.name for a in dest.actions]
for name in names:
    act=bpy.data.actions[name]
    act.use_fake_user=True
    rig.animation_data.action=act
    rig.animation_data.action_slot=act.slots[0]
    start,end=map(int,act.frame_range)
    offsets=[]
    for frame in range(start,end+1):
        scene.frame_set(frame)
        model=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=model.to_mesh()
        co=np.empty((len(mesh.vertices),3),np.float32)
        mesh.vertices.foreach_get("co",co.ravel())
        model.to_mesh_clear()
        offsets.append(float(co[:,2].min()))
    if name=="Running":
        offsets=[min(offsets)]*len(offsets)
    for frame,floor in enumerate(offsets,start):
        scene.frame_set(frame)
        pelvis=rig.pose.bones["B_Pelvis"]
        matrix=pelvis.matrix.copy()
        matrix.translation-=Vector((0,0,floor))
        pelvis.matrix=matrix
        pelvis.keyframe_insert("location",frame=frame)
rig.animation_data.action=None
for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=str(p/"work/body_uv.blend"))
