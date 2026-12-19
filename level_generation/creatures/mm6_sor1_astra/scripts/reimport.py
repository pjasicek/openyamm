"""Round-trip the actual delivery file in an empty Blender scene at 30 fps."""
from pathlib import Path
import sys
import bpy, json, numpy as np
from mathutils.kdtree import KDTree

p = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=str(p / 'export' / 'mm6_sor1_astra.glb'), merge_vertices=False, disable_bone_shape=True)
mesh, = [ob for ob in sc.objects if ob.type == 'MESH']
arm, = [ob for ob in sc.objects if ob.type == 'ARMATURE']
assert len(arm.data.bones) == 110 and len(mesh.data.polygons) == 11966
assert len(mesh.data.materials) == 2
d=np.load(p/'work/s2/rig.npz')
v=d['v']*.001
j,w=d['joints'],d['weights']
points=np.c_[d['v'],np.ones(len(v))]
tree = KDTree(len(v))
for i, point in enumerate(v):
    tree.insert(point, i)
tree.balance()
ids = np.array([tree.find(point.co)[1] for point in mesh.data.vertices])
assert len(np.unique(ids)) == len(v)
out=p/'review'/('s4b' if 's4b' in sys.argv else 's4')
clips=json.loads((p/'work/s2/clips.json').read_text())
assert set(clips) == set(bpy.data.actions.keys()), bpy.data.actions.keys()
arm.animation_data.use_nla = False
result = {}
for role, info in clips.items():
    action = bpy.data.actions[role]
    arm.animation_data.action = action
    arm.animation_data.action_slot = action.slots[0]
    poses=np.load(p/'work/s2'/(role+'_bake.npy'))
    xyz = np.empty((len(ids),3),'f')
    errors = []
    for key in range(info[1]*2+1):
        sc.frame_set(key//2, subframe=.5*(key%2))
        posed = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        posed.data.vertices.foreach_get('co', xyz.ravel())
        matrix = np.array(posed.matrix_world)
        world = xyz @ matrix[:3,:3].T + matrix[:3,3]
        mats=np.einsum('nk,nkij->nij',w,poses[key,j,:3])
        expected=np.einsum('nij,nj->ni',mats,points)
        errors.append(np.max(np.linalg.norm(world*1000-expected[ids],axis=1)))
    print(role,len(errors),max(errors),'mm')
    assert max(errors) < .04
    result[role] = dict(keys=len(errors), max_error_mm=float(max(errors)))
(out/'reimport.json').write_text(json.dumps(result, indent=2)+'\n')
