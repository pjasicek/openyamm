"""Measure actual foot contact, planted gaits and attack timing on the reduced Hesper family rig."""
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix

p=Path(sys.argv[sys.argv.index("--")+1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(p/"work/body_uv.blend"))
rig=bpy.data.objects["Rig"];body=bpy.data.objects["Body"];sc=bpy.context.scene
me=body.data
groups=[g.name for g in body.vertex_groups]
dominant=[groups[max(v.groups,key=lambda g:g.weight).group] if v.groups else "" for v in me.vertices]
feet={s:np.array([("Foot" in n or "Toe" in n) and ("_"+s+"_") in n for n in dominant]) for s in ("R","L")}
edges=np.array([list(e.vertices) for e in me.edges])
wing=np.array(["Wing" in n for n in dominant])
def coords():
    obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get());m=obj.to_mesh()
    v=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get("co",v.ravel());obj.to_mesh_clear()
    return v

def bind(action):
    rig.animation_data.action=action
    if action and len(action.slots):rig.animation_data.action_slot=action.slots[0]

def percentile(values,n):
    return round(float(np.percentile(values,n)),4)

bind(None)
for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
rest=coords()
length=np.linalg.norm(rest[edges[:,0]]-rest[edges[:,1]],axis=1)
# A microscopic edge crossing a seam cannot represent meaningful surface stretch.
substantial=length>.0003
hand_edges = {}
arm_edges = {}
for side in ("R", "L"):
    prefix = f"B_{side}_"
    hand_mask = []
    arm_mask = []
    for vertex in me.vertices:
        hand_weight = 0
        arm_weight = 0
        for group in vertex.groups:
            bone = groups[group.group]
            if bone.startswith(prefix + "Hand") or bone.startswith(prefix + "Finger"):
                hand_weight += group.weight
            if bone.startswith(prefix + "UpperArm") or bone.startswith(prefix + "Forearm"):
                arm_weight += group.weight
        hand_mask.append(hand_weight > .3)
        arm_mask.append(arm_weight > .3)
    hand_edges[side] = np.asarray(hand_mask)[edges].all(axis=1) & substantial
    arm_edges[side] = np.asarray(arm_mask)[edges].all(axis=1) & substantial
rates={}
actions=["Standing","Walking","Running","Attack","Hit","Death","Dead","Fidget"]
actions+= [name for name in ("Throw","Cast") if name in bpy.data.actions]
for name in actions:
    action=bpy.data.actions[name];bind(action)
    f0,f1=map(int,action.frame_range)
    footz={s:[] for s in feet};foot_y={s:[] for s in feet}
    hands=[];body_floor=[];worst=np.ones(len(edges));head_steps=[]
    hand_gate = {side: {"hand_stretch_max": 1.0, "arm_stretch_p99": 1.0,
                      "wrist_swing_max_deg": 0.0, "forearm_twist_max_deg": 0.0}
                 for side in hand_edges}
    prev=None
    for f in range(f0,f1+1):
        sc.frame_set(f);v=coords()
        body_floor.append(float(v[:,2].min()))
        for s,ids in feet.items():
            foot=v[ids]
            if not len(foot):raise ValueError(f"{name}: empty {s} foot region")
            footz[s].append(float(foot[:,2].min()))
            foot_y[s].append(float(np.median(foot[:,1])))
        wrists=[rig.pose.bones.get(f"B_{s}_Hand") for s in ("L","R")]
        hands.append(min(float((rig.matrix_world@b.head).y) for b in wrists))
        q=rig.pose.bones["B_Head"].matrix.to_quaternion()
        if prev is not None:
            step=np.degrees(q.rotation_difference(prev).angle)
            head_steps.append(min(step,360-step))
        prev=q.copy()
        d=np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1)
        ratio=np.divide(d,length,out=np.ones_like(d),where=substantial)
        worst=np.maximum(worst,np.maximum(ratio,1/np.maximum(ratio,.00001)))
        for side, gate in hand_gate.items():
            wrist = rig.pose.bones[f"B_{side}_Hand"].matrix_basis.to_quaternion()
            forearm = rig.pose.bones[f"B_{side}_Forearm"].matrix_basis.to_quaternion()
            swing, _ = wrist.to_swing_twist("Y")
            _, twist = forearm.to_swing_twist("Y")
            angle = float(np.degrees(swing.angle))
            frame_stats = {"hand_stretch_max": float(ratio[hand_edges[side]].max()),
                           "arm_stretch_p99": percentile(ratio[arm_edges[side]], 99),
                           "wrist_swing_max_deg": min(angle, 360 - angle),
                           "forearm_twist_max_deg": abs(float(np.degrees(twist)))}
            for key, value in frame_stats.items():
                if value > gate[key]:
                    gate[key] = round(value, 4)
                    gate[key + "_frame"] = f
    floor=np.minimum(footz["L"],footz["R"])
    stats={"frames":f1-f0+1,"duration":round((f1-f0)/30,4),
           "sole_min":round(float(min(floor)),4),"sole_max":round(float(max(floor)),4),
           "body_min":round(float(min(body_floor)),4),
           "edge_stretch_p99":percentile(worst[substantial],99),
           "head_step_p95_deg":percentile(head_steps,95),"head_step_max_deg":percentile(head_steps,100)}
    stats["arms_and_hands"] = hand_gate
    if wing.any():
        ids=wing[edges].any(1)&substantial
        stats["wing_edge_p99"]=percentile(worst[ids],99)
    if name in ("Walking","Running"):
        samples=[]
        for s in feet:
            z=np.array(footz[s]);motion=np.diff(foot_y[s])*30
            contact=(z[1:]<=max(.025,np.percentile(z,30))) & (motion>0)
            samples.extend(motion[contact])
        if not samples:raise ValueError(f"no grounded stride samples for {name}")
        stats["stride"]=round(float(np.median(samples))*(f1-f0)/30,4)
        stats["stance_samples"]=len(samples)
    if name=="Attack":
        middle=range(int(.2*(f1-f0)),max(int(.91*(f1-f0)),2))
        strike=min(middle,key=lambda i:hands[i])
        stats["reach_seconds"]=round(strike/30,6)
    rates[name]=stats;print("CAPTURED MOTION",name,stats,flush=True)
(p/"work/motion_metrics.json").write_text(json.dumps(rates,indent=2)+"\n")
