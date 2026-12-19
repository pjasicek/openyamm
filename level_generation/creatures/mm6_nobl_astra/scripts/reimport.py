"""Round-trip the actual delivery file in an empty Blender scene at 30 fps."""
from pathlib import Path
import bpy, json, sys, numpy as np
from mathutils.kdtree import KDTree

p = Path(__file__).resolve().parents[1]
revision=next((k for k in ('4c','4d') if '--'+k in sys.argv),None)
index=int(sys.argv[-1]) if revision else 0
folder=p/'work'/('faces4d' if revision=='4d' else 'lodcut')
results=p/'review'/f'lods_{revision}'
path=folder/f'parity{index}.glb' if index else p/'export'/(p.name+'.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=str(path), merge_vertices=False, disable_bone_shape=True)
mesh, = [ob for ob in sc.objects if ob.type == 'MESH']
arm, = [ob for ob in sc.objects if ob.type == 'ARMATURE']
assert len(arm.data.bones) == 110
assert len(mesh.data.materials) == (1 if index>=5 else 2)
if index:
    report=json.loads((results/'gates.json').read_text())
    assert len(mesh.data.polygons)==report['levels'][str(index)]['triangles']
    source=dict(np.load(folder/f'parity{index}.npz'))
    v=source['bind']
else:
    assert len(mesh.data.polygons)==11950
    v=np.load(p/'work/bind4.npy')
tree = KDTree(len(v))
for i, point in enumerate(v):
    tree.insert(point, i)
tree.balance()
ids = np.array([tree.find(point.co)[1] for point in mesh.data.vertices])
assert len(np.unique(ids)) == len(v)
clips = json.loads((p/'review/rig_gate.json').read_text())['clips']
assert set(clips) == set(bpy.data.actions.keys()), bpy.data.actions.keys()
arm.animation_data.use_nla = False
result = {}
for role, info in clips.items():
    action = bpy.data.actions[role]
    arm.animation_data.action = action
    arm.animation_data.action_slot = action.slots[0]
    if index:
        mask=source['clips']==role
        take=dict(v=source['v'][mask],t=source['times'][mask],anchor=source['anchor'][mask])
        info=dict(samples=report['clips'][role])
    else:
        take=np.load(p/'work'/f'parity_{role}.npz')
    expected=take['v']
    xyz = np.empty((len(ids),3),'f')
    errors = []
    assert len(expected)==info['samples']
    for key,t in enumerate(take['t']*30):
        sc.frame_set(int(t), subframe=t%1)
        posed = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        posed.data.vertices.foreach_get('co', xyz.ravel())
        matrix = np.array(posed.matrix_world)
        world = xyz @ matrix[:3,:3].T + matrix[:3,3]
        joint=np.array(arm.matrix_world@arm.pose.bones['Sword'].head)
        errors.append(max(np.max(np.linalg.norm(world*1000-expected[key,ids],axis=1)),
                          np.linalg.norm(joint*1000-take['anchor'][key])))
    print(role,len(errors),max(errors),'mm')
    assert max(errors) < .04
    result[role] = dict(keys=len(errors), max_error_mm=float(max(errors)))
output=results/f'reimport{index}.json' if revision else p/'review/s4/reimport.json'
output.write_text(json.dumps(result, indent=2)+'\n')
