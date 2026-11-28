"""Export neutral cauldron LODs with the accepted UVs and bake short-range AO for the iron and claw sockets."""
import runpy
import sys
from pathlib import Path

import bpy

project = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(project / "work/crucible_uv.blend"))
base = bpy.data.objects["Crucible"]
for level, ratio in enumerate([.5, .25, .125], 1):
    copy = base.copy()
    copy.data = base.data.copy()
    copy.name = f"Crucible_LOD{level}"
    bpy.context.collection.objects.link(copy)
    bpy.context.view_layer.objects.active = copy
    modifier = copy.modifiers.new("Simplify distant pot", "DECIMATE")
    modifier.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=modifier.name)
bpy.ops.export_scene.gltf(filepath=str(project / "work/crucible_lods.glb"), export_format="GLB",
                          export_materials="NONE", export_animations=False)
for obj in list(bpy.data.objects):
    if obj.name.startswith("Crucible_LOD"):
        bpy.data.objects.remove(obj, do_unlink=True)
bake = project.parent / "claude_shared" / "bake_creature_ao.py"
sys.argv = [str(bake), "--", "Crucible", str(project / "textures/crucible_ao.png"), ".026", "1024"]
runpy.run_path(str(bake), run_name="__main__")
