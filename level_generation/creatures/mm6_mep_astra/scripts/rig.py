"""Bake the world targets as editable 30 fps quaternion actions, then audit the actual Blender deformation."""
from pathlib import Path
import bpy,bmesh,json,sys
import numpy as np
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
P=Path(__file__).resolve().parents[1]
work=P/'work'
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(work/'mep_astra.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['Mep']
prop=np.load(work/'mep_staff.npz')
wood=prop['v']
mesh=bpy.data.meshes.new('Staff')
mesh.from_pydata(wood.tolist(),[],prop['tri'].tolist())
staff=bpy.data.objects.new('Staff',mesh)
bpy.context.scene.collection.objects.link(staff)
mat=bpy.data.materials.new('Wood')
mat.diffuse_color=(.18,.10,.045,1)
mesh.materials.append(mat)
sc=bpy.context.scene
sc.render.fps=30
sc.frame_start=0
sc.frame_end=120
data=np.load(work/'actions.npz')
keys=data['names'].tolist()
par=data['parent']
H,B=data['h'],data['basis']
me=ob.data
fixed=np.load(work/'surface.npz')
me.clear_geometry()
me.from_pydata(data['v'].tolist(),[],fixed['tri'].tolist())
material={mat.name:j for j,mat in enumerate(me.materials)}
for f,tag in zip(me.polygons,fixed['tags']):
    f.material_index=material[tag]
    f.use_smooth=True
me.update()
me.calc_loop_triangles()
sharp={tuple(edge) for edge in fixed['sharp']}
for e in me.edges:e.use_edge_sharp=tuple(e.key) in sharp
normal=np.array([n.vector[:] for n in me.corner_normals]).reshape(-1,3,3)
mask=fixed['tri'].max(1)<4612
normal[mask]=fixed['n'][mask]
normal[fixed['tags']=='Tail']=data['tail_normals']
me.normals_split_custom_set(normal.reshape(-1,3).tolist())
assert np.array_equal(np.load(work/'surface.npz')['tri'],[tuple(t.vertices) for t in me.loop_triangles])
arm=bpy.data.objects.new('Astra',bpy.data.armatures.new('StaffMep'))
sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm
arm.select_set(True)
arm.data.display_type='STICK'
bpy.ops.object.mode_set(mode='EDIT')
for i,name in enumerate(keys):
    b=arm.data.edit_bones.new(name)
    b.head=H[i]
    b.tail=H[i]+.044*B[i,:,1]
    b.matrix=Matrix(B[i]).to_4x4()
    b.head=H[i]
    b.tail=H[i]+(.018 if any(d in name for d in ['Thumb','Ring','Middle','Pinky','Index']) else .052)*B[i,:,1]
    b.align_roll(Vector(B[i,:,2]))
    if par[i]>=0:
        b.parent=arm.data.edit_bones[keys[par[i]]]
bpy.ops.object.mode_set(mode='OBJECT')
for k,w in zip(keys,data['weights'].T):
    g=ob.vertex_groups.new(name=k)
    for i in np.flatnonzero(w): g.add([int(i)],float(w[i]),'REPLACE')
ob.parent=arm
bpy.context.view_layer.update()
staff.parent=arm
staff.parent_type='BONE'
staff.parent_bone='Staff'
staff.matrix_world=Matrix.Translation(Vector(H[keys.index('Staff')]))@Matrix(B[keys.index('Staff')]@np.array([[1.,0,0],[0,0,1],[0,-1,0]])).to_4x4()
wood=wood*1000
arm.select_set(False)
bpy.context.view_layer.objects.active=ob

mod=ob.modifiers.new('Skin','ARMATURE')
mod.object=arm
me=ob.data
V=np.array([v.co[:] for v in me.vertices])
T=np.array([t.vertices[:] for t in me.loop_triangles])
tags=np.array([me.materials[t.material_index].name for t in me.loop_triangles])
E=np.array([e.key for e in me.edges])
W=np.zeros((len(V),len(keys)))
for v in me.vertices:
    for m in v.groups: W[v.index,m.group]=m.weight
assert np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
bm=bmesh.new()
bm.from_mesh(me)
bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
bm.free()
tree=BVHTree.FromPolygons(V.tolist(),T.tolist(),all_triangles=True)
crosses=[(tags[i],tags[j]) for i,j in tree.overlap(tree) if i<j and set(T[i]).isdisjoint(T[j])]
print('REST',len(T),bad,Counter(crosses),Counter(tags).most_common(10),flush=True)
arm.animation_data_create()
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
    expected_staff=np.load(work/(role+'_stick.npy'))
    stick=[]
    for f in range(0,count,step):
        sc.frame_set(f//2,subframe=.5*(f%2))
        coords_all.append(coords())
        pole=staff.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
        pts=wood@np.array(pole)[:3,:3].T+np.array(pole)[:3,3]*1000
        stick.append(pts)
        err=np.max(abs(pts-expected_staff[f]))
        assert err<.04,(role,f,err)
        if f in (0,count//2,count-1):
            expected=data[role+'X'][f]
            err=np.abs(np.array([arm.pose.bones[k].head[:] for k in keys])-expected)
            assert err.max()<.00003,(role,keys[err.argmax()//3],err.max())
    actual=np.array(coords_all)*1000
    check=np.load(work/(role+'_skin.npy'))[::step]
    assert np.abs(check-actual).max()<.04,(role,np.abs(check-actual).max())
    np.save(work/(role+'_actual.npy'),actual)
    np.save(work/(role+'_wood.npy'),np.asarray(stick))
    print(role,len(coords_all),flush=True)
reset()
sc.frame_set(0)
assert np.allclose(V,coords(),atol=2e-6)
assert not me.uv_layers and len(bpy.data.actions)==12 and all(b.use_deform for b in arm.data.bones)
arm.select_set(True)
bpy.context.view_layer.objects.active=arm
if not args:
    assert not bad and not crosses and len(T)<=12000
    path=str(work/'stage2.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    sc=bpy.context.scene
    arm=bpy.data.objects['Astra']
    ob=bpy.data.objects['Mep']
    assert len(sc.objects)==3 and not ob.data.uv_layers and len(arm.data.bones)==len(keys)
    assert arm.animation_data.action is None and np.allclose(V,coords(),atol=2e-6)
    assert len(bpy.data.actions)==12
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
    print('All twelve saved actions match the measured poses.')
