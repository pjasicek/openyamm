"""Bake the world targets as editable 30 fps quaternion actions, then audit the actual Blender deformation."""
from pathlib import Path
import bpy,sys
import numpy as np
from mathutils import Matrix
P=Path(__file__).resolve().parents[1]
work=P/'work'
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(work/'mm7_m372_astra.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.context.object
sc=bpy.context.scene
sc.render.fps=30
sc.frame_start=0
sc.frame_end=75
data=np.load(work/'motion.npz')
keys=data['names'].tolist()
par=data['parent']
H,B=data['h'],data['b']
arm=bpy.data.objects.new('Astra',bpy.data.armatures.new('PeasantF1'))
sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm
arm.select_set(True)
arm.data.display_type='STICK'
bpy.ops.object.mode_set(mode='EDIT')
for i,name in enumerate(keys):
    b=arm.data.edit_bones.new(name)
    b.head=H[i]
    b.tail=B[i]
    if par[i]>=0:
        b.parent=arm.data.edit_bones[keys[par[i]]]
        b.use_connect=False
bpy.ops.object.mode_set(mode='OBJECT')
for k,w in zip(keys,data['weights'].T):
    g=ob.vertex_groups.new(name=k)
    for i in np.flatnonzero(w): g.add([int(i)],float(w[i]),'REPLACE')
ob.parent=arm
arm.select_set(False)
bpy.context.view_layer.objects.active=ob

mod=ob.modifiers.new('Skin','ARMATURE')
mod.object=arm
me=ob.data
import os
if os.environ.get('ASTRA_STAGE')=='5':
    source=dict(np.load(work/'surface.npz'))
    me.vertices.foreach_set('co',(source['v']/1000).astype(np.float32).ravel())
    me.update()
    assert np.array_equal([v.co[:] for v in me.vertices],source['v']/1000)
    source['normals']=np.array([n.vector[:] for n in me.corner_normals]).reshape(-1,3,3)
    np.savez(work/'surface.npz',**source)
V=np.array([v.co[:] for v in me.vertices])
T=np.array([t.vertices[:] for t in me.loop_triangles])
tags=np.array([me.materials[t.material_index].name for t in me.loop_triangles])
E=np.array([e.key for e in me.edges])
W=np.zeros((len(V),len(keys)))
for v in me.vertices:
    for m in v.groups: W[v.index,m.group]=m.weight
assert np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
assert len(T)<=12000 and len(keys)<=110
arm.animation_data_create()
basis=np.array([np.array(arm.data.bones[k].matrix_local)[:3,:3] for k in keys])
roles=['Standing','Walk2','Walking','Jog','Fidget','Hit','Death','Dead']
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
            at=26.25 if role=='Hit' and f==26 else f
            # Keep static endpoints so switching actions never inherits the preceding pose.
            if move or (not bone.bone.use_connect and f in (0,len(X)-1)):
                bone.location=loc[f]
                bone.keyframe_insert(data_path='location',frame=at,group=k)
            if turn or f in (0,len(X)-1):
                a=Matrix(q[f]).to_quaternion()
                if last is not None and last.dot(a)<0: a.negate()
                bone.rotation_quaternion=a
                bone.keyframe_insert(data_path='rotation_quaternion',frame=at,group=k)
                last=a
    bag=act.layers[0].strips[0].channelbag(act.slots[0])
    for fc in bag.fcurves:
        for point in fc.keyframe_points: point.interpolation='LINEAR'
    assert list(act.frame_range)==[0,26.25 if role=='Hit' else len(X)-1]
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
    for f in range(0,2*count-1,step):
        sc.frame_set(f//2,subframe=.25 if role=='Hit' and f==52 else .5*(f%2))
        coords_all.append(coords())
        if f in (0,2*(count//2),2*count-2):
            expected=data[role+'X'][f//2]
            err=np.abs(np.array([arm.pose.bones[k].head[:] for k in keys])-expected)
            assert err.max()<3e-5,(role,keys[err.argmax()//3],err.max())
    np.save(work/(role+'.npy'),coords_all)
    print(role,len(coords_all),flush=True)
reset()
sc.frame_set(0)
assert np.allclose(V,coords(),atol=2e-6)
assert not me.uv_layers and len(bpy.data.actions)==8 and all(b.use_deform for b in arm.data.bones)
arm.select_set(True)
bpy.context.view_layer.objects.active=arm
if not args:
    assert len(T)<=12000
    path=str(work/'rig.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    sc=bpy.context.scene
    arm=bpy.data.objects['Astra']
    ob,=[o for o in sc.objects if o.type=='MESH']
    assert len(sc.objects)==2 and not ob.data.uv_layers and len(arm.data.bones)==len(keys)
    assert arm.animation_data.action is None and np.allclose(V,coords(),atol=2e-6)
    assert len(bpy.data.actions)==8
    for role in roles:
        act=bpy.data.actions[role]
        assert act.use_fake_user
        arm.animation_data.action=act
        arm.animation_data.action_slot=act.slots[0]
        saved=np.load(work/(role+'.npy'),mmap_mode='r')
        for f in (0,len(saved)//2,len(saved)-1):
            sc.frame_set(f//2,subframe=.25 if role=='Hit' and f==52 else .5*(f%2))
            assert abs(coords()-saved[f]).max()<2e-6,(role,f)
    print('All eight saved actions match the measured poses.')
