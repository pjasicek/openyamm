"""Reduce the weighted Hesper body, unwrap its rest mesh and export the neutral Meshy upload."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

project = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project.parent / "claude_shared"))
import uv_atlas

source, target, upload = (project / name for name in sys.argv[sys.argv.index("--") + 1:])
bpy.ops.wm.open_mainfile(filepath=str(source))
body = bpy.data.objects["Body"]
rig = bpy.data.objects["Rig"]
rig.animation_data.action = None
for bone in rig.pose.bones:
    bone.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
bpy.context.view_layer.objects.active = body
protected = body.vertex_groups.new(name="_silhouette")
for vertex in body.data.vertices:
    weights = [(body.vertex_groups[group.group].name, group.weight) for group in vertex.groups]
    preserve = sum(weight for name, weight in weights
                   if name == "B_Head" or "Finger" in name or name.endswith("_Hand") or name.endswith("_Toe0"))
    if preserve:
        protected.add([vertex.index], min(1, preserve), "REPLACE")
reduce = body.modifiers.new("Weighted silhouette reduction", "DECIMATE")
reduce.ratio = min(1, 9500 / len(body.data.polygons))
reduce.vertex_group = protected.name
reduce.invert_vertex_group = True
bpy.ops.object.modifier_move_to_index(modifier=reduce.name, index=0)
bpy.ops.object.modifier_apply(modifier=reduce.name)
body.vertex_groups.remove(body.vertex_groups["_silhouette"])
report = uv_atlas.unwrap(body, head_groups=("B_Head",), head_factor=1.8)
target.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
bpy.ops.wm.save_as_mainfile(filepath=str(target))
static = body.copy()
static.data = body.data.copy()
static.modifiers.clear()
world = body.matrix_world.copy()
static.parent = None
static.matrix_world = world
bpy.context.collection.objects.link(static)
bpy.ops.object.select_all(action="DESELECT")
static.select_set(True)
bpy.context.view_layer.objects.active = static
bpy.ops.export_scene.gltf(filepath=str(upload), use_selection=True, export_format="GLB",
                          export_materials="NONE", export_animations=False, export_skins=False)
print("Weighted body", len(body.data.polygons), "triangles; UV", report)
