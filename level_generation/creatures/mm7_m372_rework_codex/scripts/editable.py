from pathlib import Path
import bpy
p=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(p/'export/mm7_m372.glb'))
assert len(bpy.data.actions)>=8 and any(o.type=='ARMATURE' for o in bpy.data.objects)
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'export/mm7_m372.blend'),compress=True)
