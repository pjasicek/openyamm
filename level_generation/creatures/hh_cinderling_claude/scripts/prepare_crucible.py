"""Fit the Crucible Mother's cauldron to Socket_Back and unwrap its neutral upload mesh."""
import json
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

project = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project.parent / "claude_shared"))
import uv_atlas

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(project / "meshy/crucible_geometry_v1/model_urls_glb.glb"))
parts = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for obj in parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
obj = bpy.context.object
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
obj.name = "Crucible"
obj.data.materials.clear()
mesh = bmesh.new()
mesh.from_mesh(obj.data)
bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=0.00001)
bounds = [v.co.copy() for v in mesh.verts]
lo = Vector(tuple(min(v[d] for v in bounds) for d in range(3)))
hi = Vector(tuple(max(v[d] for v in bounds) for d in range(3)))
center = Vector(((lo.x + hi.x) * 0.5, (lo.y + hi.y) * 0.5, lo.z))
scale = 0.34 / max(hi.x - lo.x, hi.y - lo.y)
for vert in mesh.verts:
    vert.co = (vert.co - center) * scale
mesh.to_mesh(obj.data)
mesh.free()
reduction = obj.modifiers.new("Cauldron silhouette", "DECIMATE")
reduction.ratio = min(1, 1800 / len(obj.data.polygons))
bpy.ops.object.modifier_apply(modifier=reduction.name)
for face in obj.data.polygons:
    face.use_smooth = True
report = uv_atlas.unwrap(obj, size=1024)
(project / "work/crucible_uv.json").write_text(json.dumps(report, indent=2) + "\n")
bpy.ops.wm.save_as_mainfile(filepath=str(project / "work/crucible_uv.blend"))
bpy.ops.export_scene.gltf(filepath=str(project / "export/crucible_upload.glb"), use_selection=True,
                          export_format="GLB", export_materials="NONE", export_animations=False)
print("Crucible", len(obj.data.polygons), "triangles", "dimensions", list(obj.dimensions), report)
