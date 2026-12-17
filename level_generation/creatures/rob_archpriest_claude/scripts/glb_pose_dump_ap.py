"""Neck work (2026-12-12): a runtime GLB's LOD0 body (mesh 'Archpriest') posed at <action> <seconds> (48 fps; action
'rest' = bind pose), every vertex in Blender world space (z up, front -y), lifted into the master's space like
neck_seam_check.py (lowest rest point to the dump's lowest point), with the master dump's part labels matched by rest
position; plus the bone heads posed. Args: <glb> <dump npz (neck_probe_ap.py)> <out npz> <action:seconds>..."""
import bpy, sys, json
import numpy as np
from mathutils.kdtree import KDTree
argv = sys.argv[sys.argv.index('--') + 1:]
GLB, DUMP, OUT = argv[:3]
poses = argv[3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = 48   # before the import: the importer turns key times into frames at this rate
bpy.ops.import_scene.gltf(filepath=GLB)
print("ACTIONS", [(x.name, tuple(round(v, 1) for v in x.frame_range)) for x in bpy.data.actions])
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name == 'Archpriest')
rig = next(m.object for m in body.modifiers if m.type == 'ARMATURE')
scene = bpy.context.scene; scene.render.fps = 48


def posed():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg); me = ev.to_mesh()
    co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
    ev.to_mesh_clear()
    J = {pb.name: list(rig.matrix_world @ pb.head) for pb in rig.pose.bones}
    return co, J


rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
rest, Jr = posed()
d = np.load(DUMP)
lift = rest[:, 2].min() - d['co'][:, 2].min()
shift = np.array([0.0, 0.0, lift])
rest = rest - shift
kd = KDTree(len(d['co']))
for i, c in enumerate(d['co']): kd.insert(c, i)
kd.balance()
vlab = np.full(len(d['co']), -1)
for k in range(3): vlab[d['tri'][:, k]] = d['tpart']
vhead = np.zeros(len(d['co']), int)
for k in range(3): vhead[d['tri'][:, k]] |= d['thead']
hits = [kd.find(c) for c in rest]
lab = np.array([vlab[h[1]] if h[2] < 2e-4 else -1 for h in hits])
head = np.array([vhead[h[1]] if h[2] < 2e-4 else 0 for h in hits])
tris = np.array([tuple(p.vertices) for p in body.data.polygons if len(p.vertices) == 3])
out = {'rest': rest, 'lab': lab, 'head': head, 'tri': tris}
joints = {'rest': {k: (np.array(v) - shift).tolist() for k, v in Jr.items()}}
for spec in poses:
    act_name, secs = spec.split(':')
    act = next(a for a in bpy.data.actions if a.name == act_name or a.name.split('|')[-1] == act_name)
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act.slots:
        rig.animation_data.action_slot = act.slots[0]
    scene.frame_set(int(round(float(secs) * 48)))
    co, J = posed()
    out['pose_' + spec.replace(':', '_').replace('.', 'p')] = co - shift
    joints[spec] = {k: (np.array(v) - shift).tolist() for k, v in J.items()}
np.savez(OUT, **out)
json.dump(joints, open(OUT.replace('.npz', '_joints.json'), 'w'))
print('POSEDUMP', len(rest), 'matched', int((lab >= 0).sum()), 'lift', round(float(lift), 4), 'poses', poses,
      'actions', [a.name for a in bpy.data.actions])
