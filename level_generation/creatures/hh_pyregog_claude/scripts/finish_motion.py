"""Ground the Pyre-Gog's motion, attach his orb and crown, and time the orb release to his throwing hand."""
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix,Vector

p=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(p/"work/anim_source.blend"))
rig=bpy.data.objects["Rig"];body=bpy.data.objects["Body"];scene=bpy.context.scene
scene.render.fps=30;rig.animation_data.action=None
for pb in rig.pose.bones:pb.matrix_basis=Matrix.Identity(4)
fj=json.loads((p/"work/finger_joints.json").read_text())["R"]
right=np.array(rig.data.bones["B_R_Hand"].head_local)
knuckles=np.mean([fj[f"B_R_Finger{k}"] for k in range(4)],axis=0)
orb=tuple(right+.70*(knuckles-right)+np.array([.055,-.042,-.075]))
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode="EDIT")
for name,parent,pos in [("Socket_Orb","B_R_Hand",orb),("Socket_Crown","B_Head",(-.023,-.397,1.357))]:
    bone=rig.data.edit_bones.new(name);bone.head=Vector(pos);bone.tail=bone.head+Vector((0,0,.055))
    bone.parent=rig.data.edit_bones[parent];bone.use_deform=False;bone.roll=0
bpy.ops.object.mode_set(mode="OBJECT")
bones=[b.name for b in rig.pose.bones if not b.name.startswith("Socket_")]

def bind(action):
    rig.animation_data.action=action
    if action and len(action.slots):
        rig.animation_data.action_slot=action.slots[0]

def meshcoords():
    dg=bpy.context.evaluated_depsgraph_get()
    obj=body.evaluated_get(dg);me=obj.to_mesh();n=len(me.vertices)
    v=np.empty((n,3),np.float32);me.vertices.foreach_get("co",v.ravel());obj.to_mesh_clear()
    return v

def snapshot():
    return {n:(rig.pose.bones[n].rotation_quaternion.copy(),rig.pose.bones[n].location.copy()) for n in bones}

def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

def posekey(n,q,t,f):
    pb=rig.pose.bones[n];pb.rotation_mode="QUATERNION";pb.rotation_quaternion=q
    pb.keyframe_insert("rotation_quaternion",frame=f)
    if n=="B_Pelvis":
        pb.location=t;pb.keyframe_insert("location",frame=f)

feet=np.array([any(("Foot" in body.vertex_groups[g.group].name or "Toe" in body.vertex_groups[g.group].name)
                  and g.weight>.5 for g in v.groups) for v in body.data.vertices])
assert feet.any()
src={name:bpy.data.actions[name] for name in ["Standing","Walking","Running","Attack","Throw","Cast","Hit","Death","Fidget"]}
bind(src["Standing"]);scene.frame_set(0);neutral=snapshot()
report={}
for name,original in src.items():
    bind(original)
    frames=list(range(int(original.frame_range[0]),int(original.frame_range[1])+1))
    samples=[]
    for f in frames:
        scene.frame_set(f);samples.append(snapshot())
    # The game supplies horizontal locomotion. Retain each side-to-side weight shift within its cycle.
    root=rig.data.bones["B_Pelvis"].matrix_local.to_3x3()
    start=root@samples[0]["B_Pelvis"][1];end=root@samples[-1]["B_Pelvis"][1]
    drift=Vector((end.x-start.x,end.y-start.y,0))
    first=samples[0]
    original.name=name+"_Source"
    a=bpy.data.actions.new(name);a.use_fake_user=True;bind(a)
    for i,(f,pose) in enumerate(zip(frames,samples)):
        frac=i/max(len(frames)-1,1)
        for n,(q,t) in pose.items():
            t=t.copy()
            if n=="B_Pelvis" and name in ("Walking","Running","Death"):
                t-=root.inverted()@drift * (frac if name!="Death" else .5*frac)
            if name in ("Standing","Walking","Running"):
                weight=ease((i-(len(frames)-4))/3)
                q=q.slerp(first[n][0],weight)
                if n=="B_Pelvis":t=t.lerp(first[n][1],weight)
            else:
                blend=1-ease(i/4)
                if name!="Death":blend=max(blend,ease((i-(len(frames)-5))/4))
                q=q.slerp(neutral[n][0],blend)
                if n=="B_Pelvis":t=t.lerp(neutral[n][1],blend)
            posekey(n,q,t,f)
    a.use_frame_range=True;a.frame_start,a.frame_end=frames[0],frames[-1]
    bind(a)
    low=[];hand=[]
    for f in frames:
        scene.frame_set(f);v=meshcoords();low.append(float(v[:,2].min() if name=="Death" else v[feet,2].min()))
        hand.append(np.array(rig.matrix_world@rig.pose.bones["Socket_Orb"].head))
    release=None
    if name in ("Throw","Cast"):
        hand=np.asarray(hand);speed=np.linalg.norm(np.diff(hand,axis=0),axis=1)
        # The fireball's final forward stroke is at 0.8 s; the two-handed cast releases at 1.87 s.
        expected=.8 if name=="Throw" else 1.87
        choices=[i for i in range(1,len(speed)) if abs(i/30-expected)<.26]
        release=max(choices,key=lambda i:speed[i])+1
    for i,f in enumerate(frames):
        scene.frame_set(f)
        pel=rig.pose.bones["B_Pelvis"];m=pel.matrix.copy()
        correction=min(low) if name=="Running" else low[i]
        m.translation-=Vector((0,0,correction))
        pel.matrix=m;pel.keyframe_insert("location",frame=f)
        socket=rig.pose.bones["Socket_Orb"]
        scale=1.
        if release is not None:
            if release<=i<release+4:
                scale=0.
            elif release+4<=i<release+15:
                scale=ease((i-release-4)/11)
        if name=="Death":scale=1-ease((i-7)/13)
        socket.scale=(scale,)*3;socket.keyframe_insert("scale",frame=f)
    if release is not None:
        report[name]={"frame":release,"fraction":release/(len(frames)-1),"seconds":release/30}
    bind(None);bpy.data.actions.remove(original)
    print("MOTION",name,len(frames),"drift",np.round(drift,3),"floor",np.round([min(low),max(low)],3),
          report.get(name),flush=True)
# Keep the exact final fallen pose, including the vanished orb.
bind(bpy.data.actions["Death"]);scene.frame_set(int(bpy.data.actions["Death"].frame_end));deadpose=snapshot()
a=bpy.data.actions.new("Dead");a.use_fake_user=True;bind(a)
for f in (0,1):
    for n,(q,t) in deadpose.items():posekey(n,q,t,f)
    s=rig.pose.bones["Socket_Orb"];s.scale=(0,0,0);s.keyframe_insert("scale",frame=f)
bind(None)
for pb in rig.pose.bones:pb.matrix_basis=Matrix.Identity(4)
scene.frame_set(0)
(p/"work/release.json").write_text(json.dumps(report,indent=2)+"\n")
bpy.ops.wm.save_as_mainfile(filepath=str(p/"work/anim_final.blend"))
