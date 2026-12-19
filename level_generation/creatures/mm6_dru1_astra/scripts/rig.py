"""Adapted from the pmn2 action bake. Check the actual saved Blender rig at every frame."""
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix,Vector

work=Path(__file__).resolve().parents[1]/'work'
data=np.load(work/'motion.npz')
keys=data['names'].tolist()
par,H,W=data['parents'],data['H'],data['weights']
roles=[k[:-1] for k in data if k.endswith('X')]
assert len(roles)==9 and len(keys)<=110
bpy.ops.wm.open_mainfile(filepath=str(work/'dru1_astra.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['Druidess']
sc=bpy.context.scene
sc.render.fps=30
sc.frame_start=0
sc.frame_end=(max(len(data[k+'X']) for k in roles)-1)//2
import sys
sys.path.insert(0,str(work.parent/'scripts'))
from regions import linear
for material in ob.data.materials:
    if material.users:material.diffuse_color=linear(material.name)
arm=bpy.data.objects.new('Astra',bpy.data.armatures.new('Druidess'))
sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm
arm.select_set(True)
arm.data.display_type='STICK'
bpy.ops.object.mode_set(mode='EDIT')
for i,name in enumerate(keys):
    b=arm.data.edit_bones.new(name)
    b.head=H[i]
    children=np.flatnonzero(par==i)
    if len(children):
        b.tail=H[children[0]]
        if name.endswith('Hand'):b.tail=H[keys.index(name[:-4]+'Middle1')]
        if name=='B_Head':b.tail=b.head+Vector((0,0,.142))
    else:
        d=Vector(H[i]-H[par[i]]).normalized()
        b.tail=b.head+d*(.022 if any(f in name for f in ('Thumb','Index','Middle','Ring','Pinky','Socket')) else .05)
    if par[i]>=0:b.parent=arm.data.edit_bones[keys[par[i]]]
    if name.startswith('Socket'):b.use_deform=False
bpy.ops.object.mode_set(mode='OBJECT')
assert len(arm.data.bones)==len(keys)
for k,weights in zip(keys,W.T):
    g=ob.vertex_groups.new(name=k)
    for i in np.flatnonzero(weights):g.add([int(i)],float(weights[i]),'REPLACE')
ob.parent=arm
mod=ob.modifiers.new('Skin','ARMATURE')
mod.object=arm
arm.animation_data_create()
basis=np.array([np.array(arm.data.bones[k].matrix_local)[:3,:3] for k in keys])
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
            if move or k.endswith('_Foot') or (not bone.bone.use_connect and f in (0,len(X)-1)):
                bone.location=loc[f]
                bone.keyframe_insert(data_path='location',frame=f/2,group=k)
            if turn or f in (0,len(X)-1):
                a=Matrix(q[f]).to_quaternion()
                if last is not None and last.dot(a)<0: a.negate()
                bone.rotation_quaternion=a
                bone.keyframe_insert(data_path='rotation_quaternion',frame=f/2,group=k)
                last=a
    for fc in act.layers[0].strips[0].channelbag(act.slots[0]).fcurves:
        for point in fc.keyframe_points:point.interpolation='LINEAR'
    assert list(act.frame_range)==[0,(len(X)-1)/2]
    return act


for role in roles:bake(role)
arm.animation_data.action=None
for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
sc.frame_set(0)
path=str(work/'stage2.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
import rig_check
