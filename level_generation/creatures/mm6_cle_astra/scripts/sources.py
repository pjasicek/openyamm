"""Sample the unmodified library skeletons. Kept in the private work directory."""
import bpy,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
work=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'cle_staff_astra.blend'))
me=bpy.data.objects['Staff'].data
np.savez(work/'staff.npz',v=np.array([v.co[:] for v in me.vertices])*1000,
         tri=np.array([t.vertices[:] for t in me.loop_triangles]))
for source,file in (('Spell Cast','spell'),('Dying (7)','fall')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    bpy.ops.import_scene.fbx(filepath=str(P.parents[2]/'anim_library/mixamo'/(source+'.fbx')),
                             automatic_bone_orientation=False)
    rig,=[o for o in sc.objects if o.type=='ARMATURE']
    act=rig.animation_data.action
    names=[b.name.split(':')[-1] for b in rig.pose.bones]
    times=np.arange(*[float(x)+i*.1 for i,x in enumerate(act.frame_range)],.5)
    def sample():
        return np.array([np.array(rig.matrix_world@b.matrix)[:3] for b in rig.pose.bones])
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    rest=sample()
    rig.data.pose_position='POSE'
    frames=[]
    for f in times:
        sc.frame_set(int(f),subframe=f-int(f))
        frames.append(sample())
    print(source,act.frame_range,len(frames),rest[names.index('LeftUpLeg'),:,3])
    np.savez(work/(file+'.npz'),names=names,rest=rest,frames=frames)
