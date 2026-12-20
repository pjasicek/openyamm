"""Reimport the final candidate and compare every split vertex to the frozen Blender evaluation."""
from pathlib import Path
import bpy,json,sys,numpy as np
from mathutils.kdtree import KDTree
p=Path(__file__).resolve().parents[1]
src=p/'work'
m=np.load(src/'bound.npz')
dst=src/'s6'
faces=np.load(dst/'reduced.npz')['faces']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(p/'export/mm7_m362_s6.glb'),merge_vertices=False,
                          disable_bone_shape=True,bone_heuristic='BLENDER')
mesh,=[o for o in sc.objects if o.type=='MESH']
arm,=[o for o in sc.objects if o.type=='ARMATURE']
assert len(arm.data.bones)==110 and len(mesh.data.polygons)==len(faces)
assert len(mesh.data.materials)==2
def order(obj,source):
    tree=KDTree(len(source))
    for j,v in enumerate(source):tree.insert(v,j)
    tree.balance()
    pairs=[tree.find(v.co) for v in obj.data.vertices]
    assert max(a[2] for a in pairs)<1e-6
    ids=np.array([a[1] for a in pairs])
    assert np.array_equal(np.unique(ids),np.unique(faces))
    return ids

ids=order(mesh,m['v'])
tri=np.array([ids[list(f.vertices)] for f in mesh.data.polygons])
def keys(t):
    a,b,c=np.sort(t,axis=1).T
    return np.sort((a.astype(np.int64)*len(ids)+b)*len(ids)+c)
assert np.array_equal(keys(tri),keys(faces))
arm.animation_data.use_nla=False
result={}
assert len(bpy.data.actions)==7
for act in bpy.data.actions:
    role=act.name
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    expected=np.load(src/(role+'_actual.npy'),mmap_mode='r')
    loaded=np.empty_like(expected)
    xyz=np.empty((len(ids),3),'f')
    errors=[]
    for k in range(len(expected)):
        sc.frame_set(k//2,subframe=.5*(k%2))
        posed=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        posed.data.vertices.foreach_get('co',xyz.ravel())
        matrix=np.array(posed.matrix_world)
        world=xyz@matrix[:3,:3].T+matrix[:3,3]
        loaded[k]=world[0]*1000
        loaded[k,ids]=world*1000
        errors.append(np.linalg.norm(world*1000-expected[k,ids],axis=1).max())
    np.save(dst/(role+'_reimport.npy'),loaded)
    e=float(max(errors))
    print(role,len(errors),e,'mm')
    assert e<.04
    result[role]=dict(keys=len(errors),body_mm=e)
assert sum(x['keys'] for x in result.values())==611
(p/'review/s6/reimport.json').write_text(json.dumps(result,indent=2))
