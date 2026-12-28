"""Blender review file with the eight imported actions and a rigid billhook on Sword."""
import bpy
from pathlib import Path
from mathutils import Matrix
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(P/'export/mm7_7m452.glb'))
rig=next(o for o in scene.objects if o.type=='ARMATURE')
assert len(rig.data.bones)>=63
bpy.ops.import_scene.gltf(filepath=str(P/'export/mm7_7m452_billhook_astra.glb'))
bill=next(o for o in scene.objects if o.type=='MESH' and o.name.startswith('Billhook'))
# The importer turns a glTF vector (x,y,z) into (x,-z,y). Match the
# weapon bone's bind orientation, including Blender's bone roll correction.
bone=rig.data.bones['Sword']
bill.parent=rig;bill.parent_type='BONE';bill.parent_bone='Sword'
bill.matrix_parent_inverse=Matrix.Identity(4)
bill.matrix_basis=(bone.matrix_local@Matrix.Translation((0,bone.length,0))).inverted()@Matrix.Translation((.172,-.279,.945))@Matrix.Rotation(-1.57079632679,4,'X')
for track in rig.animation_data.nla_tracks:track.mute=True
actions=list(bpy.data.actions)
for a in actions:a.use_fake_user=True
print([a.name for a in actions])
assert len(actions)>=8
a=next(a for a in actions if a.name.startswith('Standing'))
rig.animation_data.action=a
if a.slots:rig.animation_data.action_slot=a.slots[0]
scene.frame_start=0;scene.frame_end=96;scene.frame_set(0)
bpy.context.view_layer.update()
print('grip',bill.matrix_world.translation[:])
assert (bill.matrix_world.translation-Matrix.Translation((.171,-.317,.949)).translation).length<.003
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/rigged.blend'))
