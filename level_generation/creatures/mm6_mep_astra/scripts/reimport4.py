"""Compare both exported assets against evaluated positions in the saved master at every half frame."""
from pathlib import Path
import bpy,json,sys,numpy as np
from mathutils.kdtree import KDTree

p=Path(__file__).resolve().parents[1]
src=p/'work'
m=np.load(src/'actions.npz')
asset=p/'export/mm6_mep.glb'
source=p.parents[2]/'assets_source/worlds/mm6/models/mm6_mep_staff.glb'
def order(obj,source):
    tree=KDTree(len(source))
    for j,v in enumerate(source):tree.insert(v,j)
    tree.balance()
    pairs=[tree.find(v.co) for v in obj.data.vertices]
    # The importer recomputes inverse binds in float32. Bound the correspondence to 2 microns.
    assert max(a[2] for a in pairs)<2e-6
    return np.array([a[1] for a in pairs])

result={}
for imported in [False,True]:
    if imported:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps=30
        for file in (asset,source):
            bpy.ops.import_scene.gltf(filepath=str(file),merge_vertices=False,
                                      disable_bone_shape=True,bone_heuristic='BLENDER')
    else:
        bpy.ops.wm.open_mainfile(filepath=str(asset.with_suffix('.blend')))
        images=[im for im in bpy.data.images if im.packed_file]
        assert len(images)==8
        assert all(im.packed_file.data==(src/'s4/maps'/im.name).read_bytes() for im in images)
        assert all(bpy.data.materials[stem+tier].use_fake_user for stem in ('mep_','mep_head_') for tier in 'abc')
    sc=bpy.context.scene
    assert sc.render.fps==30 or imported
    sc.render.fps=30
    mesh,staff=[sc.objects[k] for k in ('Mep','Staff')]
    arm,=[o for o in sc.objects if o.type=='ARMATURE']
    assert len(arm.data.bones)==109 and len(mesh.data.polygons)==10300 and len(staff.data.polygons)==404
    assert len(mesh.data.materials)==2
    ids=order(mesh,m['v'])
    assert len(np.unique(ids))==5152
    if not imported:
        exported=np.load(src/'s4/final/mesh0.npz')
        tri=exported['tri']
        assert np.array_equal(ids[np.array([f.vertices[:] for f in mesh.data.polygons])],exported['ids'][tri])
        uv=np.array([p.uv[:] for p in mesh.data.uv_layers.active.data])
        assert np.allclose(uv,exported['uv'][tri.ravel()],atol=1e-7)
        assert np.array_equal(exported['parts'],[f.material_index for f in mesh.data.polygons])
    ash=order(staff,np.load(src/'mep_staff.npz')['v'])
    wood=np.array([list(v.co) for v in staff.data.vertices])
    arm.animation_data.use_nla=False
    bone=arm.pose.bones['Staff']
    assert np.allclose(arm.data.bones['Staff'].matrix_local.to_3x3(),m['basis'][list(m['names']).index('Staff')],atol=1e-5)
    assert len(bpy.data.actions)==12
    data=result['glb' if imported else 'blend']={}
    for act in bpy.data.actions:
        role=act.name
        arm.animation_data.action=act
        arm.animation_data.action_slot=act.slots[0]
        expected=np.load(src/(role+'_actual.npy'),mmap_mode='r')
        prop=np.load(src/(role+'_wood.npy'),mmap_mode='r')
        xyz=np.empty((len(ids),3),'f')
        errors=[]
        for k in range(len(expected)):
            sc.frame_set(k//2,subframe=.5*(k%2))
            graph=bpy.context.evaluated_depsgraph_get()
            posed=mesh.evaluated_get(graph)
            posed.data.vertices.foreach_get('co',xyz.ravel())
            matrix=np.array(posed.matrix_world)
            world=xyz@matrix[:3,:3].T+matrix[:3,3]
            if imported:
                transform=np.array(arm.matrix_world@bone.matrix)
                stick=wood[:,[0,2,1]]*[1,1,-1]@transform[:3,:3].T+transform[:3,3]
            else:
                transform=np.array(staff.evaluated_get(graph).matrix_world)
                stick=wood@transform[:3,:3].T+transform[:3,3]
            errors.append([np.linalg.norm(world*1000-expected[k,ids],axis=1).max(),
                           np.linalg.norm(stick*1000-prop[k,ash],axis=1).max()])
        e,t=np.max(errors,axis=0)
        print(role,len(errors),e,t,'mm',flush=True)
        assert max(e,t)<.04
        data[role]=dict(keys=len(errors),body_mm=float(e),staff_mm=float(t))
    assert sum(r['keys'] for r in data.values())==960
(p/'review/s4/reimport.json').write_text(json.dumps(result,indent=2))
