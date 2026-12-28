"""Blender: dump_fbx.py -- <out.npz> <key=file.fbx>...: joint positions of single FBX clips at 30 Hz (Blender axes, metres, front -Y)."""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:];out={}
J=dict(hip='Hips',chest='Spine2',neck='Neck',head='Head',rth='RightUpLeg',lth='LeftUpLeg',rs='RightArm',re='RightForeArm',rw='RightHand',rk='RightHandMiddle1',ri='RightHandIndex1',rp='RightHandPinky1',ls='LeftArm',le='LeftForeArm',lw='LeftHand',lk='LeftHandMiddle1',rf='RightFoot',lf='LeftFoot')
for q in a[1:]:
    k,f=q.split('=');bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;bpy.ops.import_scene.fbx(filepath=f);arm=next(o for o in S.objects if o.type=='ARMATURE');act=arm.animation_data.action;f0,f1=act.frame_range;fps=S.render.fps/S.render.fps_base;print(k,f0,f1,fps,len(arm.pose.bones));n=int(round((f1-f0)/fps*30))+1;b={x.name.split(':')[-1]:x for x in arm.pose.bones};R=[]
    for i in range(n):
        t=f0+i*fps/30;S.frame_set(int(t),subframe=t%1);R.append([tuple(arm.matrix_world@b[v].head) if v in b else (np.nan,)*3 for v in J.values()])
    out[k]=np.array(R)
np.savez(a[0],names=np.array(list(J)),**out);print('DONE',{k:v.shape for k,v in out.items()})
