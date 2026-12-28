"""Editable review scene from the delivery pair. No mesh changes or UV unwrap."""
import bpy,sys
from pathlib import Path
from mathutils import Matrix
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.render.fps=30
for model in ['mm7_m430','mm7_m430_dagger_astra']:
    folder='ready' if 'ready' in sys.argv else 'export'
    bpy.ops.import_scene.gltf(filepath=str(P/f'{folder}/{model}.glb'))
rig=next(o for o in s.objects if o.type=='ARMATURE')
gear=next(o for o in s.objects if o.type=='MESH' and o.name.startswith('Knife'))
bind=rig.matrix_world@rig.data.bones['Dagger'].matrix_local
gear.matrix_world=Matrix.Translation(bind.translation)
constraint=gear.constraints.new('CHILD_OF')
constraint.target=rig
constraint.subtarget='Dagger'
constraint.inverse_matrix=bind.inverted()
ad=rig.animation_data
for track in ad.nla_tracks:track.mute=True
for a in bpy.data.actions:a.use_fake_user=True
print([a.name for a in bpy.data.actions])
assert len(bpy.data.actions)==10
ad.action=next(a for a in bpy.data.actions if a.name.startswith('Attack'))
if ad.action.slots:ad.action_slot=ad.action.slots[0]
s.frame_start=0;s.frame_end=45
s.timeline_markers.new('Contact',frame=18)
for frame in (0,11,18,45,0):
    s.frame_set(frame)
    bpy.context.view_layer.update()
    offset=(gear.matrix_world.translation-(rig.matrix_world@rig.pose.bones['Dagger'].matrix).translation).length
    print(frame,'socket error',offset)
    assert offset<.0001
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        sp=a.spaces.active
        sp.shading.color_type='MATERIAL'
        sp.overlay.show_overlays=False
        sp.region_3d.view_distance=3
        sp.region_3d.view_location=(0,0,.9)
bpy.ops.wm.save_as_mainfile(filepath=str(P/('work/wight_s5.blend' if 'ready' in sys.argv else 'work/wight.blend')),compress=True)
