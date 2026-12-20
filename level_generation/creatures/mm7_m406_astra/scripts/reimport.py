"""Round-trip the actual delivery file in an empty Blender scene at 30 fps."""
from pathlib import Path
import bpy, json, sys, numpy as np
from mathutils.kdtree import KDTree

p = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=str(p / 'export' / (p.name + '.glb')), merge_vertices=False, disable_bone_shape=True)
mesh, = [ob for ob in sc.objects if ob.type == 'MESH']
arm, = [ob for ob in sc.objects if ob.type == 'ARMATURE']
stage5=any(k in sys.argv for k in ('s5','s5b','s6'))
if stage5:
    picked=(p/'work/s5/picked.txt').read_text().strip()
    reduced=np.load(p/f'work/s5/mesh_{picked}.npz')
assert len(arm.data.bones) == 94 and len(mesh.data.polygons) == (len(reduced['faces']) if stage5 else 11688)
assert len(mesh.data.materials) == 2
v = np.load(p/'work/s4/bound.npz')['v']
tree = KDTree(len(v))
for i, point in enumerate(v):
    tree.insert(point, i)
tree.balance()
ids = np.array([tree.find(point.co)[1] for point in mesh.data.vertices])
assert np.array_equal(np.unique(ids),reduced['src_index'] if stage5 else np.arange(len(v)))
clips = json.loads((p/'review/s4/clips.json').read_text())
assert set(clips) == set(bpy.data.actions.keys()), bpy.data.actions.keys()
arm.animation_data.use_nla = False
result = {}
for role, info in clips.items():
    action = bpy.data.actions[role]
    arm.animation_data.action = action
    arm.animation_data.action_slot = action.slots[0]
    if 's6' in sys.argv:
        expected = np.load(p/'work/s6'/(role+'_actual.npy'), mmap_mode='r')
    elif role=='Attack' and 's5b' in sys.argv:
        expected = np.load(p/'work/s5b/samples.npz')['v']
    else:
        expected = np.load(p/'work/s4'/(role+'_actual.npy'), mmap_mode='r')
    xyz = np.empty((len(ids),3),'f')
    errors = []
    for key in range(info['keys']):
        sc.frame_set(key//2, subframe=.5*(key%2))
        posed = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        posed.data.vertices.foreach_get('co', xyz.ravel())
        matrix = np.array(posed.matrix_world)
        world = xyz @ matrix[:3,:3].T + matrix[:3,3]
        errors.append(np.max(np.linalg.norm(world*1000-expected[key,ids],axis=1)))
    print(role,len(errors),max(errors),'mm')
    assert max(errors) < .04
    result[role] = dict(keys=len(errors), max_error_mm=float(max(errors)))
revision=next((v for v in sys.argv if v in ('s4b','s4c','s5','s5b','s6')), 's4')
(p/'review'/revision/'reimport.json').write_text(json.dumps(result, indent=2)+'\n')
