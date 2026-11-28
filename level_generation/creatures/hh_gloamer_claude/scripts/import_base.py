"""Import the accepted old Gloamer (source/hes_gloamer.glb = hes_gloamer_codex/export/hes_gloamer.glb, the reduced
9,070-triangle body with its 57-bone rig and nine clips) and its elder throat sac (source/hes_gloamer_sac.glb).
Keeps the LOD0 body (materials GloamerBody_A, GloamerHead_A, GloamerPores_A), the rig and every action; welds the
vertices the GLB split at the old UV seams (the old UVs are replaced). The sac LOD0 is placed at the ThroatSac
node's rest transform (computed from the GLB node chain) as object Sac, so the shared atlas and the Meshy paint
include it; its own UVs are kept in the sac GLB and its maps are resampled from the atlas later
(scripts/sac_maps.py). Saves work/base.blend (objects Gloamer, Sac, Gloamer_Rig) and work/sac_rest.npz."""
import bpy, bmesh, os, json, struct
import numpy as np
from mathutils import Matrix, Quaternion, Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def glb(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    d = json.loads(b[20:20 + n])
    return d, b[20 + n + 8:]


def accessor(d, binary, i):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]
    comp = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a['componentType']]
    k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = v.get('byteStride', 0)
    item = np.dtype(comp).itemsize * k
    if stride and stride != item:
        raw = np.frombuffer(binary, np.uint8, a['count'] * stride, off).reshape(a['count'], stride)[:, :item]
        return np.frombuffer(raw.tobytes(), comp).reshape(a['count'], k)
    return np.frombuffer(binary, comp, a['count'] * k, off).reshape(a['count'], k)


def node_matrix(nd):
    if 'matrix' in nd:
        return Matrix(np.array(nd['matrix']).reshape(4, 4).T.tolist())
    t = Matrix.Translation(nd.get('translation', (0, 0, 0)))
    q = nd.get('rotation', (0, 0, 0, 1)); r = Quaternion((q[3], q[0], q[1], q[2])).to_matrix().to_4x4()
    s = nd.get('scale', (1, 1, 1)); sm = Matrix.Diagonal((s[0], s[1], s[2], 1))
    return t @ r @ sm


# world matrix of the ThroatSac node (glTF, Y up), rest pose
d, _ = glb(os.path.join(HERE, 'source', 'hes_gloamer.glb'))
parent = {}
for i, nd in enumerate(d['nodes']):
    for c in nd.get('children', []):
        parent[c] = i
idx = next(i for i, nd in enumerate(d['nodes']) if nd['name'] == 'ThroatSac')
world = Matrix.Identity(4); i = idx
while i is not None:
    world = node_matrix(d['nodes'][i]) @ world
    i = parent.get(i)
sd, sbin = glb(os.path.join(HERE, 'source', 'hes_gloamer_sac.glb'))
pr = sd['meshes'][sd['nodes'][0]['mesh']]['primitives'][0]
pos = accessor(sd, sbin, pr['attributes']['POSITION']).astype(np.float64)
uv = accessor(sd, sbin, pr['attributes']['TEXCOORD_0']).astype(np.float64)
tri = accessor(sd, sbin, pr['indices']).astype(np.int64).reshape(-1, 3)
sac_node = node_matrix(sd['nodes'][0])          # the attachment's own root transform
M = world @ sac_node
wp = np.array([tuple(M @ Vector(p)) for p in pos])
# glTF Y-up -> Blender Z-up
bp = np.stack([wp[:, 0], -wp[:, 2], wp[:, 1]], -1)
np.savez(os.path.join(HERE, 'work', 'sac_rest.npz'), pos_gltf=pos, uv_own=uv, tri=tri, pos_blender=bp)
print('SAC verts', len(pos), 'tris', len(tri), 'node', d['nodes'][idx].get('translation'))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'source', 'hes_gloamer.glb'))
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
for o in list(bpy.data.objects):
    if o not in (rig, mesh):
        print('EXTRA', o.name, o.type); bpy.data.objects.remove(o)
rig.name = 'Gloamer_Rig'; mesh.name = 'Gloamer'
bm = bmesh.new(); bm.from_mesh(mesh.data)
nv0, nf0 = len(bm.verts), len(bm.faces)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
degen = [f for f in bm.faces if f.calc_area() < 1e-12 or len(set(f.verts)) < 3]
bmesh.ops.delete(bm, geom=degen, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
print('WELD verts', nv0, '->', len(bm.verts), 'faces', nf0, '->', len(bm.faces), 'degenerate', len(degen))
bm.to_mesh(mesh.data); bm.free()
# the sac as a static object in the rest position (material GloamerSac)
me = bpy.data.meshes.new('Sac')
me.from_pydata([tuple(p) for p in bp], [], [tuple(int(x) for x in t) for t in tri])
me.update()
sac = bpy.data.objects.new('Sac', me); bpy.context.scene.collection.objects.link(sac)
sm = bpy.data.materials.new('GloamerSac'); me.materials.append(sm)
print('OBJ', mesh.name, 'tris', len(mesh.data.polygons), 'verts', len(mesh.data.vertices),
      'mats', [m.name for m in mesh.data.materials])
print('GROUPS', [g.name for g in mesh.vertex_groups][:80])
print('ACTIONS', [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
print('FPS', bpy.context.scene.render.fps)
xs = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
print('BBOX', [round(min(v[i] for v in xs), 3) for i in range(3)], [round(max(v[i] for v in xs), 3) for i in range(3)])
print('SAC_BBOX', bp.min(0).round(3).tolist(), bp.max(0).round(3).tolist())
print('RIG_XFORM', [tuple(round(c, 4) for c in r) for r in rig.matrix_world], 'MESH_PARENT',
      mesh.parent.name if mesh.parent else None)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'base.blend'))
print('SAVED base.blend')
