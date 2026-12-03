from pathlib import Path
import bpy
p=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(p/'export/mm7_m178.glb'))
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
assert {'B_Head','B_Neck','Jaw','B_R_Hand','B_L_Finger0','B_Tail7'}<=set(arm.data.bones.keys())
assert all(any(c in a.name for a in bpy.data.actions) for c in ('Standing','Walk2','Jog','Attack','Death','Dead'))
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'work/devil-fitted.blend'))
