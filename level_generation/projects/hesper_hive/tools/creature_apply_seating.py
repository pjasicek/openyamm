"""Apply socket seating to the UV mesh used for both gameplay and review."""
from pathlib import Path
import json
import math
import runpy

import bpy
import numpy as np
import sys
from mathutils import Matrix, Quaternion, Vector
from mathutils.kdtree import KDTree

project=Path(sys.argv[sys.argv.index("--")+1]).resolve()
source=project/"work/body_uv_unseated.blend"
bpy.ops.wm.open_mainfile(filepath=str(source))
body=bpy.data.objects["Body"]
rows=json.loads((project/"work/detail_seating.json").read_text())
tree=KDTree(len(rows))
for i,(point,_,_) in enumerate(rows):
    tree.insert(Vector(point),i)
tree.balance()
used=set()
for vertex in body.data.vertices:
    _,idx,dist=tree.find(vertex.co)
    if dist>0.00001:
        continue
    _,point,weights=rows[idx]
    used.add(idx)
    vertex.co=Vector(point)
    for group in list(vertex.groups):
        body.vertex_groups[group.group].remove([vertex.index])
    for name,weight in weights.items():
        body.vertex_groups[name].add([vertex.index],weight,"REPLACE")
if len(used) != len(rows):
    raise ValueError(f"Located {len(used)} of {len(rows)} fitted detail vertices")
body.data.update()
rig = bpy.data.objects["Rig"]
scene = bpy.context.scene


def ease_limit(value, start, end):
    if value <= start:
        return value
    return start + (end - start) * (1 - math.exp(-(value - start) / (end - start)))


def fit_rotation(bone, wrist):
    rotation = bone.rotation_quaternion.normalized()
    swing, twist = rotation.to_swing_twist("Y")
    if swing.w < 0:
        swing.negate()
    if wrist:
        angle = swing.angle
        limited = ease_limit(angle, math.radians(50), math.radians(59))
        if limited == angle:
            return
        swing = Quaternion().slerp(swing, limited / angle)
    else:
        limited = ease_limit(abs(twist), math.radians(80), math.radians(89))
        if limited == abs(twist):
            return
        twist = math.copysign(limited, twist)
    fitted = swing @ Quaternion((0, 1, 0), twist)
    fitted.make_compatible(rotation)
    bone.rotation_quaternion = fitted
    bone.keyframe_insert("rotation_quaternion", frame=scene.frame_current)


for action in bpy.data.actions:
    rig.animation_data.action = action
    if action.slots:
        rig.animation_data.action_slot = action.slots[0]
    for frame in range(int(action.frame_range[0]), int(action.frame_range[1]) + 1):
        scene.frame_set(frame)
        for side in ("L", "R"):
            fit_rotation(rig.pose.bones[f"B_{side}_Forearm"], False)
            fit_rotation(rig.pose.bones[f"B_{side}_Hand"], True)
        if action.name not in ("Death", "Dead"):
            continue
        bpy.context.view_layer.update()
        evaluated = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = evaluated.to_mesh()
        coordinates = np.empty((len(mesh.vertices), 3), np.float32)
        mesh.vertices.foreach_get("co", coordinates.ravel())
        evaluated.to_mesh_clear()
        floor = float(coordinates[:, 2].min())
        if abs(floor) > .00001:
            pelvis = rig.pose.bones["B_Pelvis"]
            matrix = pelvis.matrix.copy()
            matrix.translation -= Vector((0, 0, floor))
            pelvis.matrix = matrix
            pelvis.keyframe_insert("location", frame=frame)
rig.animation_data.action = None
for bone in rig.pose.bones:
    bone.matrix_basis = Matrix.Identity(4)
scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=str(project/"work/body_uv.blend"))
runpy.run_path(str(project/"scripts/review_body.py"), run_name="__main__")
