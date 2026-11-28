"""UV layout (claude_shared/uv_atlas.py defaults: PartUV charts, seam pass, sparrow) on the rest mesh, then the neutral
static Meshy upload. Never re-run an output name once its upload went to Meshy (packing differs per run).
Args: <in blend> <mesh object> <rig object> <out blend> <upload glb> [group_factors json, e.g. '{"Mouth": 1.5}']"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

project = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project.parent / "claude_shared"))
import uv_atlas

argv = sys.argv[sys.argv.index("--") + 1:]
source, mesh_name, rig_name, target, upload = argv[:5]
factors = json.loads(argv[5]) if len(argv) > 5 else None
bpy.ops.wm.open_mainfile(filepath=str(project / source))
body = bpy.data.objects[mesh_name]
rig = bpy.data.objects[rig_name]
rig.animation_data.action = None
for bone in rig.pose.bones:
    bone.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
bpy.context.view_layer.objects.active = body
report = uv_atlas.unwrap(body, group_factors=factors)
Path(project / target).with_suffix(".json").write_text(json.dumps(report, indent=2, default=str) + "\n")
bpy.ops.wm.save_as_mainfile(filepath=str(project / target))
static = body.copy()
static.data = body.data.copy()
static.modifiers.clear()
static.vertex_groups.clear()
static.parent = None
static.matrix_world = body.matrix_world.copy()
bpy.context.collection.objects.link(static)
bpy.ops.object.select_all(action="DESELECT")
static.select_set(True)
bpy.context.view_layer.objects.active = static
bpy.ops.export_scene.gltf(filepath=str(project / upload), use_selection=True, export_format="GLB",
                          export_materials="NONE", export_animations=False, export_skins=False)
print("OUT", mesh_name, len(body.data.polygons), "triangles; UV",
      {k: v for k, v in report.items() if not isinstance(v, (list, dict))}, flush=True)
# Short-range AO on the same layout (rest pose), for the gentle grade: argv[6] = out png, argv[7] = reach (m).
if len(argv) > 7:
    bpy.data.objects.remove(static)
    sys.argv = [sys.argv[0], '--', mesh_name, str(project / argv[6]), argv[7], '2048']
    exec(open(project.parent / 'claude_shared' / 'bake_creature_ao.py').read())
    print("OUT AO", argv[6], flush=True)
