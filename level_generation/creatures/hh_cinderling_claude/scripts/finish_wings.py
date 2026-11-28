"""Rebind the wing joins on the frozen terrain-ready mesh, and reach forward with both claws in the leap."""
from pathlib import Path
import runpy
import sys

import bpy
import numpy as np
from mathutils import Matrix,Vector
from mathutils.kdtree import KDTree

p=Path(__file__).resolve().parents[1]
runpy.run_path(str(p/"scripts/build_rig.py"),run_name="__main__")
source=bpy.data.objects["Body"]
vertices=list(source.data.vertices)
pieces=[v.value for v in source.data.attributes["part"].data]
skin=[[(source.vertex_groups[g.group].name,g.weight) for g in v.groups] for v in vertices]
trees={}
for part in set(pieces):
    ids=[i for i,v in enumerate(pieces) if v==part]
    tree=KDTree(len(ids))
    for i in ids:tree.insert(vertices[i].co,i)
    tree.balance()
    trees[part]=tree
bpy.ops.wm.open_mainfile(filepath=str(p/"work/body_uv.blend"))
rig=bpy.data.objects["Rig"]
body=bpy.data.objects["Body"]
scene=bpy.context.scene
me=body.data
parts=[v.value for v in me.attributes["part"].data]
for v in me.vertices:
    neighbours=trees[parts[v.index]].find_n(v.co,4)
    if neighbours[0][2]<.00003:
        weights=dict(skin[neighbours[0][1]])
    else:
        weights={}
        for _,index,dist in neighbours:
            for bone,w in skin[index]:
                weights[bone]=weights.get(bone,0)+w/max(.00001,dist)**3
        weights=dict(sorted(weights.items(),key=lambda e:-e[1])[:4])
    total=sum(weights.values())
    for g in list(v.groups):body.vertex_groups[g.group].remove([v.index])
    for bone,w in weights.items():
        if w/total>.00001:body.vertex_groups[bone].add([v.index],w/total,"REPLACE")

def bind(action):
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]

def world_aim(bone,here,wanted):
    # World-space swing preserves the current twist about the limb.
    turn=here.rotation_difference(wanted).to_matrix().to_4x4()
    m=turn@bone.matrix
    m.translation=bone.matrix.translation.copy()
    bone.matrix=m
    bpy.context.view_layer.update()

def extend(side,strength):
    upper=rig.pose.bones[f"B_{side}_UpperArm"]
    lower=rig.pose.bones[f"B_{side}_Forearm"]
    hand=rig.pose.bones[f"B_{side}_Hand"]
    a=upper.head.copy();b=lower.head.copy();c=hand.head.copy()
    l1,l2=(b-a).length,(c-b).length
    sign=1 if side=="L" else -1
    target=a+Vector((sign*.10,-.38,-.025)).normalized()*(l1+l2)*.965
    target=c.lerp(target,strength);direction=(target-a).normalized()
    distance=max(abs(l1-l2)+.001,min((target-a).length,l1+l2-.001))
    length=(l1*l1-l2*l2+distance*distance)/(2*distance)
    perp=(b-a)-direction*(b-a).dot(direction)
    if perp.length<.0001:perp=Vector((sign,0,0))
    midpoint=a+direction*length+perp.normalized()*max(0,l1*l1-length*length)**.5
    world_aim(upper,b-a,midpoint-a)
    world_aim(lower,hand.head-lower.head,target-lower.head)
    for bone in (upper,lower):bone.keyframe_insert("rotation_quaternion",frame=scene.frame_current)

act=bpy.data.actions["Attack"];bind(act)
for frame in range(10,33):
    scene.frame_set(frame)
    if frame<=22:t=(frame-10)/12
    else:t=max(0,(33-frame)/11)
    strength=t*t*(3-2*t)
    for side in ("L","R"):extend(side,strength)
for act in bpy.data.actions:
    bind(act)
    for frame in range(int(act.frame_range[0]),int(act.frame_range[1])+1):
        scene.frame_set(frame)
        model=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=model.to_mesh();co=np.empty((len(mesh.vertices),3),np.float32)
        mesh.vertices.foreach_get("co",co.ravel());model.to_mesh_clear()
        floor=float(co[:,2].min())
        correction=floor if act.name in ("Death","Dead") else min(floor,0)
        if abs(correction)>.00001:
            pelvis=rig.pose.bones["B_Pelvis"];m=pelvis.matrix.copy()
            m.translation-=Vector((0,0,correction));pelvis.matrix=m
            pelvis.keyframe_insert("location",frame=frame)
rig.animation_data.action=None
for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=str(p/"work/body_uv.blend"))
runpy.run_path(str(p/"scripts/review_body.py"),run_name="__main__")
