"""Only sampled landmarks for comparisons. No FBX is saved to the project."""
from pathlib import Path
import bpy
import numpy as np
P=Path(__file__).resolve().parents[1]
for clip in ['Female Walk','Running (5)','Look Behind Run']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    bpy.ops.import_scene.fbx(filepath=str(P.parents[2]/'anim_library/mixamo'/(clip+'.fbx')))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    bones=list(arm.pose.bones)
    names=[b.name.split(':')[-1] for b in bones]
    ids=[names.index(n) for n in ['Hips','Spine2','Neck','Head']+
         [s+n for parts in (['Arm','ForeArm','Hand','HandMiddle1'],['Leg','Foot','ToeBase'])
          for s in ['Right','Left'] for n in parts]]
    parents=[bones.index(b.parent) if b.parent else -1 for b in bones]
    a,b=arm.animation_data.action.frame_range
    frames=[]
    for f in range(round(a),round(b)+1):
        sc.frame_set(f)
        frames.append([tuple(arm.matrix_world@j.head) for j in bones])
    v=np.array(frames)
    if v[0,ids[4],0]>v[0,ids[8],0]: v[:,:,:2]*=-1
    v*=1.46/np.median(v[:,ids[3],2])
    np.savez(P/'work'/(clip+'.npz'),v=v,ids=ids,parents=parents,fps=sc.render.fps)
    print(clip,len(v),v[0,ids].round(2))
