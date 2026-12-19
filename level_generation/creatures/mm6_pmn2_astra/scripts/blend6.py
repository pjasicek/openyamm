"""Bake the world targets as editable 30 fps quaternion actions, then audit the actual Blender deformation."""
from pathlib import Path
import bpy,bmesh,json,sys
import numpy as np
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
P=Path(__file__).resolve().parents[1]
import os
work=P/'work'
if os.getenv('ASTRA3A'):work=work/'s3a'
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(work/'uv.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['Mage']
staff=bpy.data.objects['Ash staff']
staff.name='Ash staff'
sc=bpy.context.scene
sc.render.fps=30
sc.frame_start=0
sc.frame_end=90
data=np.load(work/'actions.npz')
keys=data['names'].tolist()
par=data['parent']
H,B=data['h'],data['basis']
V=np.array([v.co[:] for v in ob.data.vertices])
wood=np.load(work/'pole.npz')['v']
arm=bpy.data.objects['Astra']
arm.animation_data_create()
arm.animation_data.action=None
for action in list(bpy.data.actions):bpy.data.actions.remove(action)
frozen=work
work=P/'work/s6a'
data=np.load(work/'motion.npz')
basis=np.array([np.array(arm.data.bones[k].matrix_local)[:3,:3] for k in keys])
assert np.max(abs(basis-B))<1e-4
roles=[k[:-1] for k in data if k.endswith('X')]
def bake(role):
    X=data[role+'X']
    R=data[role+'R']
    act=bpy.data.actions.new(role)
    act.use_fake_user=True
    arm.animation_data.action=act
    for i,k in enumerate(keys):
        p=par[i]
        bone=arm.pose.bones[k]
        bone.rotation_mode='QUATERNION'
        pre=R[:,p].transpose(0,2,1) if p>=0 else np.eye(3)[None,:,:]
        q=basis[i].T@pre@R[:,i]@basis[i]
        trans=X[:,i]-X[:,p] if p>=0 else X[:,i]
        loc=(pre@trans[:,:,None])[:,:,0]-H[i]+(H[p] if p>=0 else 0)
        loc=loc@basis[i]
        move=abs(loc).max()>1e-6
        turn=abs(q-np.eye(3)).max()>1e-6
        last=None
        for f in range(len(X)):
            # Keep static endpoints so switching actions never inherits the preceding pose.
            if move or (not bone.bone.use_connect and f in (0,len(X)-1)):
                bone.location=loc[f]
                bone.keyframe_insert(data_path='location',frame=f/2,group=k)
            if turn or f in (0,len(X)-1):
                a=Matrix(q[f]).to_quaternion()
                if last is not None and last.dot(a)<0: a.negate()
                bone.rotation_quaternion=a
                bone.keyframe_insert(data_path='rotation_quaternion',frame=f/2,group=k)
                last=a
    bag=act.layers[0].strips[0].channelbag(act.slots[0])
    for fc in bag.fcurves:
        for point in fc.keyframe_points: point.interpolation='LINEAR'
    assert list(act.frame_range)==[0,(len(X)-1)/2]
    return act

def reset():
    arm.animation_data.action=None
    for pb in arm.pose.bones: pb.matrix_basis=Matrix.Identity(4)
def coords():
    evaluated=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v=np.empty(V.size,dtype=np.float32)
    evaluated.data.vertices.foreach_get('co',v)
    return v.reshape(-1,3)
for role in roles:
    reset()
    act=bake(role)
    step=4 if 'quick' in args else 1
    count=len(data[role+'X'])
    coords_all=[]
    source=frozen if role in ('Standing','Fidget') else work
    expected_staff=np.load(source/(role+'_stick.npy'))
    for f in range(0,count,step):
        sc.frame_set(f//2,subframe=.5*(f%2))
        coords_all.append(coords())
        pole=staff.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
        pts=wood@np.array(pole)[:3,:3].T+np.array(pole)[:3,3]*1000
        err=np.max(abs(pts-expected_staff[f]))
        assert err<.04,(role,f,err)
        if f in (0,count//2,count-1):
            expected=data[role+'X'][f]
            err=np.abs(np.array([arm.pose.bones[k].head[:] for k in keys])-expected)
            assert err.max()<.00003,(role,keys[err.argmax()//3],err.max())
    actual=np.array(coords_all)*1000
    check=np.load(source/(role+'_skin.npy'))[::step]
    assert np.abs(check-actual).max()<.04,(role,np.abs(check-actual).max())
    np.save(work/(role+'_actual.npy'),actual)
    print(role,len(coords_all),flush=True)
reset()
sc.frame_set(0)
assert np.allclose(V,coords(),atol=2e-6)
assert ob.data.uv_layers and len(bpy.data.actions)==10 and all(b.use_deform for b in arm.data.bones)
arm.select_set(True)
bpy.context.view_layer.objects.active=arm
if not args:
    path=str(work/'motion.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    sc=bpy.context.scene
    arm=bpy.data.objects['Astra']
    ob=bpy.data.objects['Mage']
    assert len(sc.objects)==3 and ob.data.uv_layers and len(arm.data.bones)==len(keys)
    assert arm.animation_data.action is None and np.allclose(V,coords(),atol=2e-6)
    assert len(bpy.data.actions)==10
    for role in roles:
        act=bpy.data.actions[role]
        assert act.use_fake_user
        arm.animation_data.action=act
        arm.animation_data.action_slot=act.slots[0]
        saved=np.load(work/(role+'_actual.npy'),mmap_mode='r')
        for f in (0,len(saved)//2,len(saved)-1):
            sc.frame_set(f//2,subframe=.5*(f%2))
            assert abs(coords()-saved[f]/1000).max()<2e-6,(role,f)
    assert np.max(abs(np.load(work/'Death_actual.npy')[-1]-np.load(work/'Dead_actual.npy')))<.002
    print('All ten saved actions match the measured poses.')
