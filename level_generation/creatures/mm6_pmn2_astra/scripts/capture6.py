"""Sample the unmodified library skeletons in metres, Blender axes, facing -Y."""
from pathlib import Path
import numpy as np
import bpy
P=Path(__file__).resolve().parents[1]
lib=P.parents[2]/'anim_library'
w=P/'work/s6a'
mapping=dict(Pelvis='Hips',Spine='Spine',Spine1='Spine1',Spine2='Spine2',Neck='Neck',Head='Head')
for s,p in [('L','Left'),('R','Right')]:
    for k,j in zip('Clavicle UpperArm Forearm Hand Thigh Calf Foot Toe0'.split(),
                   'Shoulder Arm ForeArm Hand UpLeg Leg Foot ToeBase'.split()):
        mapping[s+'_'+k]=p+j
for label in ['2Hand Staff','Walk','Standard Walk','Standing Walk Forward (2)','Standard Run','Running (4)','Running (3)','Medium Run','Standing React Death Backward','Standing Death Backward 01','Falling Back Death','Two Handed Sword Death','Sword And Shield Death','Standing Death Right 02']:
    if (w/(label+'.npz')).exists():continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    hs=label=='2Hand Staff'
    if hs:bpy.ops.import_scene.gltf(filepath=str(lib/'humanoid_set/2Hand Staff.glb'),import_shading='NORMALS')
    else:bpy.ops.import_scene.fbx(filepath=str(lib/'mixamo'/(label+'.fbx')),use_anim=True)
    arm,=[o for o in sc.objects if o.type=='ARMATURE']
    inv={n.name.split(':')[-1]:n.name for n in arm.pose.bones}
    ids=[inv['B_'+k if hs else v] for k,v in mapping.items()]
    arm.animation_data.use_nla=False
    def world(rest):
        x=np.array([np.array(arm.matrix_world@(arm.data.bones[b].matrix_local if rest else arm.pose.bones[b].matrix)) for b in ids])
        x[:,:3,:3]/=np.linalg.norm(x[:,:3,:3],axis=1,keepdims=True)
        if hs:x[:,:2]*=-1
        return x
    for act in bpy.data.actions:
        name=act.name.split('_')[0] if hs else label
        if hs and not (name in ['StaffWalkWithStaff','StaffWalkSlowWithStaff','StaffWalk','StaffRunForward',
                                  'StaffGetHitF1','StaffGetHitF2','StaffDeath1','StaffKnockdown1'] or name.startswith('StaffCast') or
                       name in ['StaffAttack'+str(i) for i in range(1,7)]):continue
        if (w/(name+'.npz')).exists():continue
        arm.animation_data.action=act
        arm.animation_data.action_slot=act.slots[0]
        a,b=act.frame_range
        pts=[]
        for i in range(round(a),round(b)+1):
            sc.frame_set(i)
            pts.append(world(False))
        rest=world(True)
        print('Saved',name,len(pts),np.round(rest[7,:3,3],2),flush=True)
        np.savez(w/(name+'.npz'),M=pts,B=rest,joint=list(mapping.values()))
