"""Round-trip the actual delivery file in an empty Blender scene at 30 fps."""
from pathlib import Path
import sys
import bpy, json, numpy as np
from mathutils.kdtree import KDTree

p = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=str(p / 'export' / 'mm6_cle.glb'), merge_vertices=False, disable_bone_shape=True)
mesh, = [ob for ob in sc.objects if ob.type == 'MESH']
arm, = [ob for ob in sc.objects if ob.type == 'ARMATURE']
assert len(arm.data.bones) == 109 and len(mesh.data.polygons) == 12000
assert len(mesh.data.materials) == 2
v = np.load(p/'work/bound4.npz')['v']
tree = KDTree(len(v))
for i, point in enumerate(v):
    tree.insert(point, i)
tree.balance()
ids = np.array([tree.find(point.co)[1] for point in mesh.data.vertices])
assert len(np.unique(ids)) == len(v)
s5='s5' in sys.argv
out=p/('review/s5' if s5 else 'review/s4')
clips = json.loads((out/'runtime.json').read_text())['clips']
assert set(clips) == set(bpy.data.actions.keys()), bpy.data.actions.keys()
arm.animation_data.use_nla = False
result = {}
for role, info in clips.items():
    action = bpy.data.actions[role]
    arm.animation_data.action = action
    arm.animation_data.action_slot = action.slots[0]
    expected = np.load(p/'work'/('s4_'+role+'.npy'), mmap_mode='r')
    if s5:
        expected=np.load(p/'work/s5'/(role+'_skin.npy'),mmap_mode='r')
        evaluated=np.empty_like(expected)
    xyz = np.empty((len(ids),3),'f')
    errors = []
    for key in range(info['keys']):
        sc.frame_set(key//2, subframe=.5*(key%2))
        posed = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        posed.data.vertices.foreach_get('co', xyz.ravel())
        matrix = np.array(posed.matrix_world)
        world = xyz @ matrix[:3,:3].T + matrix[:3,3]
        if s5:evaluated[key,ids]=world*1000
        errors.append(np.max(np.linalg.norm(world*1000-expected[key,ids],axis=1)))
    if s5:np.save(p/'work/s5'/(role+'_actual.npy'),evaluated)
    print(role,len(errors),max(errors),'mm')
    assert max(errors) < .04
    result[role] = dict(keys=len(errors), max_error_mm=float(max(errors)))
(out/'reimport.json').write_text(json.dumps(result, indent=2)+'\n')
