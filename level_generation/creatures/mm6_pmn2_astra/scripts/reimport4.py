"""Compare both exported assets against evaluated positions in the saved master at every half frame."""
from pathlib import Path
import bpy,json,sys,numpy as np
from mathutils.kdtree import KDTree

p=Path(__file__).resolve().parents[1]
src=p/'work/s3a'
m=np.load(src/'actions.npz')
stage6='s6b' in sys.argv
samples=p/'work/s6b' if stage6 else src
if stage6:
    bpy.ops.wm.open_mainfile(filepath=str(p/'work/s6a/motion.blend'))
    sc=bpy.context.scene
    master=bpy.data.objects['Astra']
    prop=bpy.data.objects['Ash staff']
    verts=np.load(src/'pole.npz')['v']
    for action in bpy.data.actions:
        master.animation_data.action=action
        master.animation_data.action_slot=action.slots[0]
        count=round(action.frame_range[1]*2)+1
        body=np.empty((count,len(m['v']),3),'f')
        pole=np.empty((count,len(verts),3),'f')
        for k in range(count):
            sc.frame_set(k//2,subframe=.5*(k%2))
            graph=bpy.context.evaluated_depsgraph_get()
            mesh=sc.objects['Mage'].evaluated_get(graph)
            assert np.allclose(mesh.matrix_world,np.eye(4))
            mesh.data.vertices.foreach_get('co',body[k].ravel())
            transform=np.array(prop.evaluated_get(graph).matrix_world)
            pole[k]=verts@transform[:3,:3].T+transform[:3,3]*1000
        np.save(samples/(action.name+'_actual.npy'),body*1000)
        np.save(samples/(action.name+'_master_staff.npy'),pole)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
for asset in ('mm6_pmn2_astra','mm6_pmn2_staff_astra'):
    bpy.ops.import_scene.gltf(filepath=str(p/'export'/(asset+'.glb')),merge_vertices=False,
                              disable_bone_shape=True,bone_heuristic='BLENDER')
mesh,staff=[sc.objects[k] for k in ('Mage','Staff')]
arm,=[o for o in sc.objects if o.type=='ARMATURE']
assert len(arm.data.bones)==101 and len(mesh.data.polygons)==11988 and len(staff.data.polygons)==592
assert len(mesh.data.materials)==2 and len(staff.data.materials)==1
def order(obj,source):
    tree=KDTree(len(source))
    for j,v in enumerate(source):tree.insert(v,j)
    tree.balance()
    pairs=[tree.find(v.co) for v in obj.data.vertices]
    assert max(a[2] for a in pairs)<1e-6
    ids=np.array([a[1] for a in pairs])
    assert len(np.unique(ids))==len(source)
    return ids

ids=order(mesh,m['v'])
ash=order(staff,np.load(src/'pole.npz')['v']/1000)
wood=np.array([list(v.co) for v in staff.data.vertices])
assert np.allclose(staff.matrix_world,np.eye(4))
arm.animation_data.use_nla=False
result={}
bone=arm.pose.bones['Staff']
assert np.allclose(arm.data.bones['Staff'].matrix_local.to_3x3(),m['basis'][list(m['names']).index('Staff')],atol=1e-5)
assert len(bpy.data.actions)==10
for act in bpy.data.actions:
    role=act.name
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    expected=np.load(samples/(role+'_actual.npy'),mmap_mode='r')
    prop=np.load(samples/(role+('_master_staff.npy' if stage6 else '_stick.npy')),mmap_mode='r')
    if stage6:
        loaded=np.empty_like(expected)
        rigid=np.empty_like(prop)
    xyz=np.empty((len(ids),3),'f')
    errors=[]
    for k in range(len(expected)):
        sc.frame_set(k//2,subframe=.5*(k%2))
        posed=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        posed.data.vertices.foreach_get('co',xyz.ravel())
        matrix=np.array(posed.matrix_world)
        world=xyz@matrix[:3,:3].T+matrix[:3,3]
        transform=np.array(arm.matrix_world@bone.matrix)
        stick=wood[:,[0,2,1]]*[1,1,-1]@transform[:3,:3].T+transform[:3,3]
        if stage6:
            loaded[k,ids]=world*1000
            rigid[k,ash]=stick*1000
        errors.append([np.linalg.norm(world*1000-expected[k,ids],axis=1).max(),
                       np.linalg.norm(stick*1000-prop[k,ash],axis=1).max()])
    if stage6:
        np.save(samples/(role+'_glb.npy'),loaded)
        np.save(samples/(role+'_stick.npy'),rigid)
    e,t=np.max(errors,axis=0)
    print(role,len(errors),e,t,'mm')
    assert max(e,t)<.04
    result[role]=dict(keys=len(errors),body_mm=e,staff_mm=t)
(p/'review'/('s6b' if stage6 else 's4')/'reimport.json').write_text(json.dumps(result,indent=2))
