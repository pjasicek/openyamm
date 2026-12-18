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
bpy.ops.wm.open_mainfile(filepath=str(work/'model.blend'))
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
        b.use_connect=(b.head-b.parent.tail).length<1e-6 and not name.startswith('Skirt')
bpy.ops.object.mode_set(mode='OBJECT')
for k,w in zip(keys,data['weights'].T):
    g=ob.vertex_groups.new(name=k)
    for i in np.flatnonzero(w): g.add([int(i)],float(w[i]),'REPLACE')
ob.parent=arm
arm.select_set(False)
bpy.context.view_layer.objects.active=ob

def reduce():
    # Keep the original bust, every digit, belt hardware, joints and hem creases.
    keep=set()
    for f in ob.data.polygons:
        if ob.data.materials[f.material_index].name not in ('Skin','Neck','Bodice','Chemise','Sleeve','Calf',
                                                            'Skirt','Shoe','Foot','Strap','Sole'):
            keep.update(f.vertices)
    # Preserve the two armholes to keep the sleeve edge in place on raised arms.
    def region(name):
        return {i for f in ob.data.polygons if ob.data.materials[f.material_index].name==name for i in f.vertices}
    keep.update(region('Bodice') & region('Sleeve'))
    keep.update(i for i in region('Bodice')|region('Sleeve') if ob.data.vertices[i].co.z>1.17)
    keep.update(i for i in region('Skirt') if .43<ob.data.vertices[i].co.z<.64)
    g=ob.vertex_groups.new(name='Simplify')
    g.add([i for i in range(len(ob.data.vertices)) if i not in keep],1,'REPLACE')
    m=ob.modifiers.new('Post-weight reduction','DECIMATE')
    # Preserve the original body reduction after trimming the frozen head set.
    m.ratio=11478/len(ob.data.loop_triangles)
    m.vertex_group=g.name
    m.vertex_group_factor=1000
    m.use_symmetry=True
    bpy.ops.object.modifier_apply(modifier=m.name)
    ob.vertex_groups.remove(ob.vertex_groups['Simplify'])
    for v in ob.data.vertices:
        groups=sorted([(j.weight,j.group) for j in v.groups if j.group<len(keys)],reverse=True)
        for w,i in groups[4:]: ob.vertex_groups[i].remove([v.index])
        total=sum(w for w,i in groups[:4])
        assert total>0
        for w,i in groups[:4]: ob.vertex_groups[i].add([v.index],w/total,'REPLACE')

if 'full' not in args: reduce()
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
# Keep the original triangulation, UV corners and weights when tailoring the reduced body.
uploaded=V.copy()
loops=np.array([t.loops[:] for t in me.loop_triangles])
tone=[me.materials[t.material_index].diffuse_color[0] for t in me.loop_triangles]
def region(label): return np.unique(T[tags==label])
neck=np.setdiff1d(region('Neck'),np.union1d(region('Face'),region('Hair')))
x,y,z=V[neck].T*1000
V[neck,0]*=np.interp(z,[1373,1379,1393,1419],[.97,.855,.815,.87])
V[neck,1]-=.006*np.exp(-((abs(x)-32)/16)**2)*np.clip((4-y)/18,0,1)
V[neck,2]+=.004*np.clip((1400-z)/20,0,1)*np.clip((abs(x)-20)/35,0,1)
# Cut both stripes on the same shallow arc. Keep the raised lips and the original radial pleats.
first=region('Hem upper').min()
rings=np.arange(first,first+8*56).reshape(8,56)
assert np.array_equal(region('Hem lower'),rings[4:].ravel())
assert np.array_equal(region('Hem upper'),rings[:3].ravel())
arc=.004*np.sin(np.arange(56)*np.pi/28)**2
V[rings,2]=np.array([.355,.341,.302,.296,.248,.242,.150,.145])[:,None]+arc
me.vertices.foreach_set('co',V.astype('f').ravel())
me.update()
V=np.array([v.co[:] for v in me.vertices])
normals=np.array([n.vector[:] for n in me.corner_normals])[loops]
bm=bmesh.new()
bm.from_mesh(me)
bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
bm.free()
tree=BVHTree.FromPolygons(V.tolist(),T.tolist(),all_triangles=True)
crosses=[(tags[i],tags[j]) for i,j in tree.overlap(tree) if i<j and set(T[i]).isdisjoint(T[j])]
print('REST',len(T),bad,Counter(crosses),Counter(tags).most_common(10),flush=True)
np.savez(work/'bound.npz',v=V,tri=T,e=E,tag=tags,W=W,bad=bad,crosses=len(crosses),
         tone=tone,uploaded=uploaded,normals=normals)
arm.animation_data_create()
basis=np.array([np.array(arm.data.bones[k].matrix_local)[:3,:3] for k in keys])
roles=['Standing','Walking','Running','Fidget','Attack','Hit','Death','Dead']
def bake(role):
    X=data[role+'X']
    R=data[role+'R']
    act=bpy.data.actions.new(role)
    act.use_fake_user=True
    if role=='Attack':
        act.pose_markers.new('impact').frame=15
        act['impact_s']=.5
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
                bone.keyframe_insert(data_path='location',frame=f,group=k)
            if turn or f in (0,len(X)-1):
                a=Matrix(q[f]).to_quaternion()
                if last is not None and last.dot(a)<0: a.negate()
                bone.rotation_quaternion=a
                bone.keyframe_insert(data_path='rotation_quaternion',frame=f,group=k)
                last=a
    bag=act.layers[0].strips[0].channelbag(act.slots[0])
    for fc in bag.fcurves:
        for point in fc.keyframe_points: point.interpolation='LINEAR'
    assert list(act.frame_range)==[0,len(X)-1]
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
        sc.frame_set(f//2,subframe=.5*(f%2))
        coords_all.append(coords())
        if f in (0,2*(count//2),2*count-2):
            expected=data[role+'X'][f//2]
            err=np.abs(np.array([arm.pose.bones[k].head[:] for k in keys])-expected)
            assert err.max()<5e-6,(role,keys[err.argmax()//3],err.max())
    np.save(work/(role+'.npy'),coords_all)
    print(role,len(coords_all),flush=True)
reset()
sc.frame_set(0)
assert np.allclose(V,coords(),atol=2e-6)
assert not me.uv_layers and len(bpy.data.actions)==8 and all(b.use_deform for b in arm.data.bones)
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
    assert len(bpy.data.actions)==8 and bpy.data.actions['Attack'].pose_markers['impact'].frame==15
    for role in roles:
        act=bpy.data.actions[role]
        assert act.use_fake_user
        arm.animation_data.action=act
        arm.animation_data.action_slot=act.slots[0]
        saved=np.load(work/(role+'.npy'),mmap_mode='r')
        for f in (0,len(saved)//2,len(saved)-1):
            sc.frame_set(f//2,subframe=.5*(f%2))
            assert abs(coords()-saved[f]).max()<2e-6,(role,f)
    print('All eight saved actions match the measured poses.')
