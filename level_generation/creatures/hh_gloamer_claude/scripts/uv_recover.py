"""Recover the frozen Gloamer layout (uv_layout.py's first run wrote texturing/gloamer_upload.glb and
work/uv_report.json, then failed before saving work/uv.blend). Repeats the join of base.blend (sac into the body,
same weld as uv_atlas.unwrap), then copies every corner UV from the upload GLB by matching each face's corner
positions (no re-layout: the upload is the frozen layout), and finishes as uv_layout.py: per-triangle sac atlas UVs,
separation, work/uv.blend."""
import bpy, os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', 'claude_shared'))
import uv_atlas
MESH, RIG, UPLOAD = 'Gloamer', 'Gloamer_Rig', 'gloamer_upload.glb'
ATT = {'Sac': 'ThroatSac'}                         # attachment object -> vertex group (layout part, density)
HEAD = ('B_Head', 'B_Neck', 'ThroatSac')
HEAD_FACTOR = 1.8
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'base.blend'))
mesh = bpy.data.objects[MESH]; rig = bpy.data.objects[RIG]
rig.data.pose_position = 'REST'
nbody = len(mesh.data.polygons)
att_counts = []
for name, group in ATT.items():
    o = bpy.data.objects[name]
    g = o.vertex_groups.new(name=group); g.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    att_counts.append((name, len(o.data.polygons), o.data.materials[0].name))
for o in bpy.data.objects: o.select_set(o.name == MESH or o.name in ATT)
bpy.context.view_layer.objects.active = mesh
bpy.ops.object.join()
print('JOINED tris', len(mesh.data.polygons), 'body', nbody, 'attachments', att_counts)
import struct
before, after, note = uv_atlas._weld(mesh, 1e-5)
print('WELD', before, after, note)
raw = open(os.path.join(HERE, 'texturing', UPLOAD), 'rb').read()
n = struct.unpack('<I', raw[12:16])[0]; g = json.loads(raw[20:20 + n]); binary = raw[20 + n + 8:]
def acc(i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]
    dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]
    k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
    return np.frombuffer(binary, dt, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
uv_tris, pos_tris = [], []
for pr in g['meshes'][0]['primitives']:
    t = acc(pr['indices']).reshape(-1, 3).astype(int)
    P = acc(pr['attributes']['POSITION']); U = acc(pr['attributes']['TEXCOORD_0'])
    pos_tris.append(P[t]); uv_tris.append(U[t])
P = np.concatenate(pos_tris).astype(np.float64); U = np.concatenate(uv_tris).astype(np.float64)
P = np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)        # glTF Y-up -> Blender
U[..., 1] = 1 - U[..., 1]
from mathutils.kdtree import KDTree
cent = P.mean(1)
tree = KDTree(len(cent))
for i, c in enumerate(cent):
    tree.insert(tuple(c), i)
tree.balance()
me = mesh.data
if not me.uv_layers:
    me.uv_layers.new(name='UVMap')
uvl = me.uv_layers.active.data
miss = 0; worst = 0.0
for p in me.polygons:
    co = np.array([tuple(mesh.matrix_world @ me.vertices[v].co) for v in p.vertices])
    _, i, dist = tree.find(tuple(co.mean(0)))
    worst = max(worst, dist)
    if dist > 1e-4:
        miss += 1
        if miss < 4:
            print('MISS', co.mean(0), cent[i], dist)
        continue
    for li, c in zip(p.loop_indices, co):
        j = int(np.argmin(np.linalg.norm(P[i] - c, axis=1)))
        uvl[li].uv = tuple(U[i, j])
print('RECOVERED faces', len(me.polygons), 'unmatched', miss, 'worst centroid distance', worst, 'upload tris', len(P))
assert miss == 0
# per-triangle atlas UVs of each attachment (faces keep their order through the join and the unwrap)
me = mesh.data; uvl = me.uv_layers.active.data
mats = [m.name for m in me.materials]
for name in ATT:
    mi = mats.index(dict((a[0], a[2]) for a in att_counts)[name])
    faces = [p for p in me.polygons if p.material_index == mi]
    tri_uv = np.array([[tuple(uvl[l].uv) for l in p.loop_indices] for p in faces], np.float64)
    np.savez(os.path.join(HERE, 'work', f'{name}_atlas_uv.npz'), tri_uv=tri_uv)
    print('ATT_UV', name, len(faces))
# separate the attachments again (by material)
for name in ATT:
    mi = mats.index(dict((a[0], a[2]) for a in att_counts)[name])
    for o in bpy.data.objects: o.select_set(o == mesh)
    bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in me.polygons:
        p.select = p.material_index == mi
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    sep = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name not in (MESH,) and o.name not in ATT
               and o.name.startswith(MESH))
    sep.name = name
    sep.modifiers.clear(); sep.parent = None
    sep.vertex_groups.clear()
for o in (mesh,):
    used = {p.material_index for p in o.data.polygons}
    for i in reversed(range(len(o.data.materials))):
        if i not in used:
            o.data.materials.pop(index=i)
print('AFTER', MESH, len(mesh.data.polygons), [m.name for m in mesh.data.materials],
      [(n, len(bpy.data.objects[n].data.polygons)) for n in ATT])
assert len(mesh.data.polygons) == nbody
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'uv.blend'))
print('SAVED uv.blend')
