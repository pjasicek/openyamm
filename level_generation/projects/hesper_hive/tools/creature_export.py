"""Export all approved 30 fps actions, including non-deforming attachment sockets, and bake short-range body AO."""
from pathlib import Path
import runpy
import sys

import bpy
from mathutils import Matrix

p=Path(sys.argv[sys.argv.index("--")+1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(p/"work/body_uv.blend"))
rig=bpy.data.objects["Rig"];body=bpy.data.objects["Body"];scene=bpy.context.scene
keep={"Standing","Walking","Running","Attack","Cast","Throw","Hit","Death","Dead","Fidget"}
for action in list(bpy.data.actions):
    if action.name not in keep:bpy.data.actions.remove(action)
rig.animation_data.action=None
for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
scene.render.fps=30;scene.render.fps_base=1
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True);body.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(p/"work/skeleton.glb"),use_selection=True,export_format="GLB",export_yup=True,
                         export_animations=True,export_animation_mode="ACTIONS",export_force_sampling=True,
                         export_frame_step=1,export_skins=True,export_all_influences=True,export_attributes=False,
                         export_materials="NONE",export_morph=False,export_reset_pose_bones=True,
                         export_anim_slide_to_zero=True,export_def_bones=False)
bake=p.parent/"claude_shared/bake_creature_ao.py"
sys.argv=[str(bake),"--","Body",str(p/"textures/body_ao.png"),".038","1024"]
runpy.run_path(str(bake),run_name="__main__")
