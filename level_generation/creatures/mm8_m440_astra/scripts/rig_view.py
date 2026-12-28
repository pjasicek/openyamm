"""Build the editable Blender inspection file from both exports. Keep every clip."""
import bpy
from pathlib import Path
from mathutils import Matrix,Vector
import sys
sys.path.insert(0,str(Path(__file__).parent))
from fk import G
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.render.fps=60
for asset in ('mm8_m440','mm8_m440_club_astra'):
    bpy.ops.import_scene.gltf(filepath=str(P/'export'/(asset+'.glb')))
rig=next(o for o in s.objects if o.type=='ARMATURE')
assert len(bpy.data.actions)>=10
action=next(a for a in bpy.data.actions if a.name.split('_')[0]=='Attack')
rig.animation_data_create()
for track in rig.animation_data.nla_tracks:track.mute=True
rig.animation_data.action=action
if getattr(action,'slots',None):rig.animation_data.action_slot=action.slots[0]
s.frame_start=0;s.frame_end=round(action.frame_range[1])
s.frame_set(0)
bpy.context.view_layer.update()
club=next(o for o in s.objects if o.type=='MESH' and o.data.name.startswith('Club'))
# Rebase to the actual imported bone axes, then check against glTF at three poses.
times,W=G('',P/'export/mm8_m440.glb').world('Attack')
axis=Matrix.Rotation(1.57079632679,4,'X')
def world(i):return axis@Matrix(W['Club'][i])@axis.inverted()
club.parent=rig
club.parent_type='BONE'
club.parent_bone='Club'
club.matrix_parent_inverse=Matrix.Identity(4)
bpy.context.view_layer.update()
club.matrix_world=world(0)
for i in [31,57,0]:
    s.frame_set(i)
    bpy.context.view_layer.update()
    tip=Vector((0,-1.022,0))
    assert (club.matrix_world@tip-world(i)@tip).length<.003
rig.show_in_front=False
rig.hide_set(True)
s.timeline_markers.new('Stamp',frame=54)
s.timeline_markers.new('Impact 0.955',frame=57)
s.timeline_markers.new('Floor',frame=64)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_distance=3.35
        area.spaces.active.region_3d.view_location=(0,0,.92)
        area.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/rig.blend'),compress=True)
