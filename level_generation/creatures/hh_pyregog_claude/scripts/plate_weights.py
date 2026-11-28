"""Bind separate plates and skull ornaments as rigid parts while retaining the auto-rig's limb weights."""
from pathlib import Path

import bpy
import numpy as np

project=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(project/"work/rig_fingers.blend"))
body=bpy.data.objects["Body"]
coords = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
pieces = np.zeros(len(coords),np.int32)
body.data.attributes["piece"].data.foreach_get("value",pieces)
plates = {"B_R_UpperArm":[5,12,13],"B_L_UpperArm":[6,11,14],
          "B_R_Forearm":[3,24,26,31,37],"B_L_Forearm":[4,27,32,38,47],
          "B_Pelvis":[1,2,21,22,23],
          "B_Head":[7,8,9,10,15,16,17,18,19,20,25,28,29,30,33,34,35,36,39,40,41,42,43,44,45,46,
                    48,49,50,51,52,53,54,55,56,57]}
for name,parts in plates.items():
    ids=np.flatnonzero(np.isin(pieces,parts)).tolist()
    for group in body.vertex_groups:
        group.remove(ids)
    body.vertex_groups[name].add(ids,1.0,"REPLACE")

# The head projects half a metre in front of the human auto-rig's spine. Keep jaw and horns together.
for i, (x,y,z) in enumerate(coords):
    if pieces[i] or abs(x+.02)>.31 or z<.89:
        continue
    strength = float(np.clip((-.13-y)/.16,0,1)*np.clip((z-.89)/.12,0,1))
    if strength<=0: continue
    weights=[(group.group,group.weight) for group in body.data.vertices[i].groups]
    for group, weight in weights:
        body.vertex_groups[group].add([i],weight*(1-strength),"REPLACE")
    body.vertex_groups["B_Head"].add([i],strength,"ADD")
bpy.ops.wm.save_as_mainfile(filepath=str(project/"work/rig_weighted.blend"))
