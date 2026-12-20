"""Reopen the delivered GLB in a fresh Blender scene and compare all actions at 60 Hz."""
import bpy,numpy as np,json
from mathutils.kdtree import KDTree
from pathlib import Path
p=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(p/'export/mm7_m322_astra.glb'),merge_vertices=False,disable_bone_shape=True)
mesh,=[ob for ob in sc.objects if ob.type=='MESH']
arm,=[ob for ob in sc.objects if ob.type=='ARMATURE']
assert len(arm.data.bones)==58 and len(mesh.data.polygons)==11974
assert len(mesh.data.materials)==2 and len(mesh.data.uv_layers)==1
v=np.load(p/'work/motion.npz')['v']
tree=KDTree(len(v))
for j,point in enumerate(v):tree.insert(point,j)
tree.balance()
ids=np.array([tree.find(point.co)[1] for point in mesh.data.vertices])
assert len(np.unique(ids))==len(v)
clips=json.loads((p/'review/s4/gate.json').read_text())['clips']
assert set(clips)==set(bpy.data.actions.keys()),bpy.data.actions.keys()
arm.animation_data.use_nla=False
result={}
for role in clips:
    action=bpy.data.actions[role]
    # The importer omits constant channels. Reset any bone keyed only in the preceding action.
    arm.animation_data.action=None
    for bone in arm.pose.bones:bone.matrix_basis.identity()
    arm.animation_data.action=action
    arm.animation_data.action_slot=action.slots[0]
    expected=np.load(p/f'work/{role}_combined.npy',mmap_mode='r')
    xyz=np.empty((len(ids),3),'f')
    error=[]
    for key in range(len(expected)):
        sc.frame_set(key//2,subframe=.5*(key%2))
        posed=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        posed.data.vertices.foreach_get('co',xyz.ravel())
        matrix=np.array(posed.matrix_world)
        world=xyz@matrix[:3,:3].T+matrix[:3,3]
        error.append(np.max(np.linalg.norm(world*1000-expected[key,ids],axis=1)))
    print(role,len(error),max(error),'mm',np.argmax(error),max(error[::2]),flush=True)
    assert max(error)<.05
    result[role]=dict(samples=len(error),max_error_mm=float(max(error)))
(p/'review/s4/reimport.json').write_text(json.dumps(result,indent=2))
