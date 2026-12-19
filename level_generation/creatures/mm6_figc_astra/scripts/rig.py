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
shirt='shirt' in args
if shirt:
    work=work/'s8'
    args.remove('shirt')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    data=np.load(work/'motion.npz')
    mesh=bpy.data.meshes.new('Complete shirt')
    mesh.from_pydata((data['v']/1000).tolist(),[],data['tri'].tolist())
    obj=bpy.data.objects.new('FighterChain',mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    mesh.materials.append(bpy.data.materials.new('Body'))
else:
    bpy.ops.wm.open_mainfile(filepath=str(work/'bind.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.context.object
sc=bpy.context.scene
sc.render.fps=30
sc.frame_start=0
sc.frame_end=109
data=np.load(work/'motion.npz')
ob.data.vertices.foreach_set('co',(data['v']/1000).astype(np.float32).ravel())
ob.data.update()
ob.data.calc_loop_triangles()
durations=json.loads((P/'work/inputs.json').read_text())['clips_s']
def frame(role,f):
    return min(durations[role]*30,f/2)
def seek(role,f):
    a=frame(role,f)
    sc.frame_set(int(a),subframe=a%1)
keys=data['names'].tolist()
par=data['parent']
H,B=data['h'],data['basis']
arm=bpy.data.objects.new('Astra',bpy.data.armatures.new('FighterChain'))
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
    b.tail=H[i]+(.018 if 'Finger' in name else .052)*B[i,:,1]
    b.align_roll(Vector(B[i,:,2]))
    if par[i]>=0:
        b.parent=arm.data.edit_bones[keys[par[i]]]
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
from contact_zone import surfaces
cover,shirt_faces=surfaces(T)
crosses=[(tags[i],tags[j]) for i,j in tree.overlap(tree) if i<j and set(T[i]).isdisjoint(T[j])
         and not (shirt and ((cover[i] and shirt_faces[j]) or (cover[j] and shirt_faces[i])))]
print('REST',len(T),bad,Counter(crosses),Counter(tags).most_common(10),flush=True)
assert np.array_equal(data['tri'],T),np.sum(np.any(T!=data['tri'],axis=1))
arm.animation_data_create()
basis=np.array([np.array(arm.data.bones[k].matrix_local)[:3,:3] for k in keys])
assert np.max(abs(basis-B))<1e-4
roles=[k[:-1] for k in data if k.endswith('X')]
def bake(role):
    X=data[role+'X']
    R=data[role+'R']
    act=bpy.data.actions.new(role)
    act.use_fake_user=True
    if role=='Attack':
        act.pose_markers.new('impact').frame=26
        act['impact_s']=.85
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
                bone.keyframe_insert(data_path='location',frame=frame(role,f),group=k)
            if turn or f in (0,len(X)-1):
                a=Matrix(q[f]).to_quaternion()
                if last is not None and last.dot(a)<0: a.negate()
                bone.rotation_quaternion=a
                bone.keyframe_insert(data_path='rotation_quaternion',frame=frame(role,f),group=k)
                last=a
    bag=act.layers[0].strips[0].channelbag(act.slots[0])
    for fc in bag.fcurves:
        for point in fc.keyframe_points: point.interpolation='LINEAR'
    assert np.allclose(act.frame_range,[0,30*durations[role]],atol=1e-5)
    return act

def reset():
    arm.animation_data.action=None
    for pb in arm.pose.bones: pb.matrix_basis=Matrix.Identity(4)
def coords():
    evaluated=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v=np.empty(V.size,dtype=np.float32)
    evaluated.data.vertices.foreach_get('co',v)
    return v.reshape(-1,3)
errors={}
for role in roles:
    reset()
    act=bake(role)
    step=4 if 'quick' in args else 1
    count=len(data[role+'X'])
    coords_all=[]
    for f in range(0,count,step):
        seek(role,f)
        coords_all.append(coords())
        if f in (0,count//2,count-1):
            expected=data[role+'X'][f]
            err=np.abs(np.array([arm.pose.bones[k].head[:] for k in keys])-expected)
            assert err.max()<.00003,(role,keys[err.argmax()//3],err.max())
    actual=np.array(coords_all)*1000
    check=np.load(work/(role+'_skin.npy'))[::step,:len(V)]
    assert np.abs(check-actual).max()<.04,(role,np.abs(check-actual).max())
    errors[role]=float(np.abs(check-actual).max())
    np.save(work/(role+'_actual.npy'),actual)
    print(role,len(coords_all),flush=True)
reset()
sc.frame_set(0)
assert np.allclose(V,coords(),atol=2e-6)
assert not me.uv_layers and len(bpy.data.actions)==10 and all(b.use_deform for b in arm.data.bones)
arm.select_set(True)
bpy.context.view_layer.objects.active=arm
if not args:
    assert not bad and not crosses and len(T)<=12000
    path=str(work/'rig.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    sc=bpy.context.scene
    arm=bpy.data.objects['Astra']
    ob,=[o for o in sc.objects if o.type=='MESH']
    assert len(sc.objects)==2 and not ob.data.uv_layers and len(arm.data.bones)==len(keys)
    assert arm.animation_data.action is None and np.allclose(V,coords(),atol=2e-6)
    assert len(bpy.data.actions)==10 and bpy.data.actions['Attack'].pose_markers['impact'].frame==26
    for role in roles:
        act=bpy.data.actions[role]
        assert act.use_fake_user
        arm.animation_data.action=act
        arm.animation_data.action_slot=act.slots[0]
        saved=np.load(work/(role+'_actual.npy'),mmap_mode='r')
        for f in (0,len(saved)//2,len(saved)-1):
            seek(role,f)
            assert abs(coords()-saved[f]/1000).max()<2e-6,(role,f)
    assert np.max(abs(np.load(work/'Death_actual.npy')[-1]-np.load(work/'Dead_actual.npy')))<.002
    (P/'review'/('s8' if shirt else 's2')/'rig.json').write_text(json.dumps(dict(joints=len(keys),triangles=len(T),bad_edges=bad,
        collisions=len(crosses),max_error_mm=errors),indent=2))
    print('All ten saved actions match the measured poses.')

if shirt:
    reset()
    me=ob.data
    atlas=me.uv_layers.new(name='Atlas')
    d=np.load(work/'bound.npz')
    uv=np.zeros((len(T),3,2),'f')
    mats=np.zeros(len(T),'i')
    from shader import material
    tex=P/'textures'
    me.materials.clear()
    for i,info in enumerate(json.loads((tex/'figc_ramps.json').read_text())['materials']):
        a=np.load(work/('body_uv.npz' if i==0 else 'head_uv.npz'))
        uv[a['which']]=a['uv']
        mats[a['which']]=i
        stem=info['mask'].removesuffix('_region_mask.png')
        for tier,ramps in info['ramps'].items():
            mat=material(stem+'_'+tier[-1],ramps,stem,tex)
            if tier=='figc_a':me.materials.append(mat)
    atlas.data.foreach_set('uv',uv.ravel())
    me.polygons.foreach_set('material_index',mats)
    me.polygons.foreach_set('use_smooth',np.ones(len(T),bool))
    me.normals_split_custom_set(d['normals'].reshape(-1,3).tolist())
    sc.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    file=P/'work/figc_astra.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(file))
    bpy.ops.wm.open_mainfile(filepath=str(file))
    assert len([im for im in bpy.data.images if im.packed_file])==8
    assert len(bpy.data.objects['FighterChain'].data.polygons)==11998
