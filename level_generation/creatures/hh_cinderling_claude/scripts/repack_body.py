"""Give the accepted PartUV charts a longer packing pass and keep the densest measured layout."""
from pathlib import Path
import sys
import json
import numpy as np
import bpy

p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/"claude_shared"))
import uv_atlas
bpy.ops.wm.open_mainfile(filepath=str(p/"work/body_uv.blend"))
body=bpy.data.objects["Body"];mesh=body.data
mesh.calc_loop_triangles()
tri=np.array([list(t.vertices) for t in mesh.loop_triangles])
loops=np.array([list(t.loops) for t in mesh.loop_triangles])
layer=mesh.uv_layers.active
flat=np.zeros((len(mesh.loops),2),np.float32);layer.data.foreach_get("uv",flat.ravel())
original=flat[loops].astype(float);islands=uv_atlas._islands(original,tri)
area=lambda u:float(np.abs(uv_atlas._signed(u)).sum())
old=area(original)
# Sparrow has already established chart separation. Its narrow strip may leave an outer margin:
# stretch that margin in each axis up to 2.5%, preserving a two-texel perimeter and every inter-chart gutter.
lo=original.min(axis=(0,1));hi=original.max(axis=(0,1));padding=2/2048
scale=np.minimum((1-2*padding)/(hi-lo),1.025)
best=(original-lo)*scale+padding
if area(best)<.65:
    for seconds,runs,initial in ((45,8,.675),(75,8,.685)):
        candidate,k=uv_atlas._sparrow(original,islands,2048,1.0,4,seconds,runs,initial)
        if area(candidate)>area(best):
            best=candidate
        print("Body UV candidate",round(area(candidate),5),"best",round(area(best),5),flush=True)
        if area(best)>=.65:break
if area(best)<.65:
    raise ValueError(f"Body atlas still covers only {area(best):.3%}")
flat[loops]=best.astype(np.float32)
layer.data.foreach_set("uv",flat.ravel())
report=json.loads((p/"work/body_uv.json").read_text())
report["use"]=round(area(best),4);report["previous_use"]=round(old,4)
(p/"work/body_uv.json").write_text(json.dumps(report,indent=2)+"\n")
bpy.ops.wm.save_as_mainfile(filepath=str(p/"work/body_uv.blend"))
static=body.copy();static.data=mesh.copy();static.modifiers.clear();world=body.matrix_world.copy()
static.parent=None;static.matrix_world=world;bpy.context.collection.objects.link(static)
bpy.ops.object.select_all(action="DESELECT");static.select_set(True);bpy.context.view_layer.objects.active=static
bpy.ops.export_scene.gltf(filepath=str(p/"export/body_upload.glb"), use_selection=True, export_format="GLB",
                          export_materials="NONE",export_animations=False,export_skins=False)
