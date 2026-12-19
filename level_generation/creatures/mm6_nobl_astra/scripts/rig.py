"""Keep a Blender copy for inspection. Socket prop uses its glTF frame, in metres."""
import bpy,numpy as np
from pathlib import Path
from mathutils import Matrix
w=Path(__file__).resolve().parents[1]/'work'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(w/'candidate.glb'))
arm=next(o for o in sc.objects if o.type=='ARMATURE')
assert len(arm.data.bones)==110 and len(bpy.data.actions)==11
arm.animation_data_create()
for track in arm.animation_data.nla_tracks:track.mute=True
act=next(a for a in bpy.data.actions if a.name.startswith('Standing'))
arm.animation_data.action=act
if getattr(act,'slots',None):arm.animation_data.action_slot=act.slots[0]
sc.frame_set(0)
sc.frame_end=60
arm.data.display_type='STICK'
a=np.load(w/'Standing.npz')
q=np.load(w/'sword.npz')
m=bpy.data.meshes.new('Sword')
v=q['v']*.001
s=np.load(w/'sword_bind.npz')
m.from_pydata((v@s['socket'].T+s['anchor']*.001).tolist(),[],q['tri'].tolist())
m.update()
o=bpy.data.objects.new('Review sword',m)
sc.collection.objects.link(o)
o.vertex_groups.new(name='Sword').add(list(range(len(v))),1.,'REPLACE')
o.modifiers.new('Grip','ARMATURE').object=arm
bpy.context.view_layer.update()
for i,n in enumerate(s['keys']):
    actual=np.array(arm.matrix_world@arm.pose.bones[n].head)
    assert np.linalg.norm(actual-a['x'][0,i]/1000)<.0002,(n,actual,a['x'][0,i])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(w/'nobl_rig.blend'))
