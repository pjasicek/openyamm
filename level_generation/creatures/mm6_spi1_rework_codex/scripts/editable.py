"""Import the staged skinned surface and clips into an editable, packed Blender scene."""
from pathlib import Path
import bpy
import json
p=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(p/'export/mm6_spi1.glb'))
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
assert {'Thorax','Abdomen','Fang_L','Fang_R','Tarsus_L1','Tarsus_R4'} <= set(arm.data.bones.keys())
actions=sorted(a.name for a in bpy.data.actions)
for clip in ('Standing','Walking','Attack','Hit','Death','Dead'):
    assert any(clip in a for a in actions),clip
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'work/mm6_spi1_motion.blend'),compress=True)
(p/'review/after/blender.json').write_text(json.dumps({'version':bpy.app.version_string,'actions':actions,
    'bones':list(arm.data.bones.keys())},indent=2)+'\n')
