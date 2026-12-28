"""Blender study file. Keep the original socket axes when attaching the rigid tiller."""
import bpy,sys
from pathlib import Path
from mathutils import Matrix
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.render.fps=60
for path in ('mm8_m632.glb','mm8_m632_crossbow_astra.glb'):
    bpy.ops.import_scene.gltf(filepath=str(root/'export'/path),bone_heuristic='BLENDER')
rig=next(o for o in scene.objects if o.type=='ARMATURE')
assert len(bpy.data.actions)>=10
wood=next(o for o in scene.objects if o.type=='MESH' and o.name.startswith('CrossbowWood'))
body=next(o for o in scene.objects if o.type=='MESH' and o!=wood)
arm=rig.data
for ob in [wood,body]:
    assert not ob.data.uv_layers
    print(ob.name,len(ob.data.vertices),len(ob.data.polygons))
print('joints',len(arm.bones))
action=next(a for a in bpy.data.actions if a.name.startswith('Standing'))
for track in rig.animation_data.nla_tracks:track.mute=True
rig.animation_data.action=action
if getattr(action,"slots",None):rig.animation_data.action_slot=action.slots[0]
socket=arm.bones['Crossbow']
wood.parent=rig
wood.parent_type='BONE'
wood.parent_bone=socket.name
wood.matrix_parent_inverse=Matrix.Identity(4)
wood.matrix_basis=Matrix.Translation((0,-socket.length,0))@socket.matrix_local.inverted()@Matrix.Translation(socket.head_local)
rig.show_in_front=False
rig.display_type='WIRE'
arm.display_type='STICK'
scene.frame_start=0;scene.frame_end=120
scene.frame_set(0)
bpy.context.view_layer.update()
for a in bpy.data.actions:a.use_fake_user=True
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.overlay.show_overlays=False
        space.shading.color_type='VERTEX'
        space.region_3d.view_distance=2.65
        space.region_3d.view_location=(0,0,.70)
        space.region_3d.view_rotation=(.78,.59,-.10,-.18)
assert (wood.matrix_world.translation-rig.matrix_world@rig.pose.bones['Crossbow'].head).length<.001
print('socket',wood.matrix_world)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'work/m632.blend'),compress=True)
