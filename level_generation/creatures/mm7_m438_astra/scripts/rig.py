"""Reopen the clay files for editing and check the imported weapon socket against its bind frame."""
import bpy,numpy as np
from pathlib import Path
from mathutils import Matrix
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0;scene.frame_end=72
bpy.ops.import_scene.gltf(filepath=str(P/'export/mm7_m438.glb'))
rig=next(o for o in scene.objects if o.type=='ARMATURE')
assert len(bpy.data.actions)==11
bpy.ops.import_scene.gltf(filepath=str(P/'export/mm7_m438_forearm_astra.glb'))
club=next(o for o in scene.objects if o.type=='MESH' and o.name.startswith('Sword'))
socket=rig.data.bones['Sword']
bind=np.load(P/'work/bind.npz')
j=list(bind['names']).index('Sword')
world=Matrix.Translation(bind['p'][j])@Matrix(bind['r'][j]).to_4x4()
club.parent=rig;club.parent_type='BONE';club.parent_bone=socket.name
club.matrix_parent_inverse=Matrix.Identity(4)
club.matrix_basis=Matrix.Translation((0,-socket.length,0))@socket.matrix_local.inverted()@rig.matrix_world.inverted()@world
rig.data.pose_position='REST'
bpy.context.view_layer.update()
err=np.max(np.abs(np.array(world)-np.array(club.matrix_world)))
print('bind error',err)
assert err<1e-5
rig.data.pose_position='POSE'
for track in rig.animation_data.nla_tracks:track.mute=True
action=next(a for a in bpy.data.actions if a.name.startswith('Standing'))
rig.animation_data.action=action
if action.slots:rig.animation_data.action_slot=action.slots[0]
scene.frame_set(0)
bpy.context.view_layer.update()
print('actions',len(bpy.data.actions),'bones',len(rig.data.bones),'socket',tuple(club.matrix_world.translation))
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/zombie.blend'),compress=True)
