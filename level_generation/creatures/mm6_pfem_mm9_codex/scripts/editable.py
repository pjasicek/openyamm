from pathlib import Path
import bpy
p=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(p/'work/lods/near.glb'))
assert any(o.type=='ARMATURE' for o in bpy.data.objects)
assert len(bpy.data.actions)>=9
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'export/mm6_pfem.blend'),compress=True)
