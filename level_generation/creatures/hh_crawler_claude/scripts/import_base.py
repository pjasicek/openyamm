"""Import the old acid crawler (source/hes_crawler.glb = hes_crawler_claude/export/hes_crawler.glb: 7,529-triangle
body of 29 rigid pieces, 29-bone rig, nine clips, Socket_Mouth) and its attachments (B's egg pods on node Pods, C's
acid sacs on Sacs_F/M/R). Keeps the LOD0 body, rig and actions; welds the GLB's seam-split vertices. Each attachment
LOD0 is placed at its node's rest transform (from the GLB node chain) as a static object so the shared atlas and the
Meshy paint include it; the attachments keep their own UVs and get their maps resampled from the atlas later
(scripts/attachment_maps.py). Saves work/base.blend (Crawler, Crawler_Rig, Pods, Sacs_F, Sacs_M, Sacs_R) and
work/att_<node>.npz."""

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


ATT = [('hes_crawler_pods.glb', 'Pods'), ('hes_crawler_sacs_f.glb', 'Sacs_F'), ('hes_crawler_sacs_m.glb', 'Sacs_M'),
       ('hes_crawler_sacs_r.glb', 'Sacs_R')]
d, _ = glb(os.path.join(HERE, 'source', 'hes_crawler.glb'))
parent = {}
for i, nd in enumerate(d['nodes']):
    for c in nd.get('children', []):
        parent[c] = i
placed = {}
for fname, node in ATT:
    idx = next(i for i, nd in enumerate(d['nodes']) if nd['name'] == node)
    world = Matrix.Identity(4); i = idx
    while i is not None:
        world = node_matrix(d['nodes'][i]) @ world
        i = parent.get(i)
    sd, sbin = glb(os.path.join(HERE, 'source', fname))
    pr = sd['meshes'][sd['nodes'][0]['mesh']]['primitives'][0]
    pos = accessor(sd, sbin, pr['attributes']['POSITION']).astype(np.float64)
    uv = accessor(sd, sbin, pr['attributes']['TEXCOORD_0']).astype(np.float64)
    tri = accessor(sd, sbin, pr['indices']).astype(np.int64).reshape(-1, 3)
    M = world @ node_matrix(sd['nodes'][0])
    wp = np.array([tuple(M @ Vector(p)) for p in pos])
    bp = np.stack([wp[:, 0], -wp[:, 2], wp[:, 1]], -1)
    placed[node] = (bp, tri)
    np.savez(os.path.join(HERE, 'work', f'att_{node}.npz'), pos_gltf=pos, uv_own=uv, tri=tri, pos_blender=bp)
    print('ATT', node, 'verts', len(pos), 'tris', len(tri), 'bbox', bp.min(0).round(3).tolist(), bp.max(0).round(3).tolist())

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'source', 'hes_crawler.glb'))
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = next(o for o in bpy.data.objects if o.type == 'MESH' and o.parent == rig)
for o in list(bpy.data.objects):
    if o not in (rig, mesh):
        print('EXTRA', o.name, o.type); bpy.data.objects.remove(o)
rig.name = 'Crawler_Rig'; mesh.name = 'Crawler'
bm = bmesh.new(); bm.from_mesh(mesh.data)
nv0, nf0 = len(bm.verts), len(bm.faces)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
degen = [f for f in bm.faces if f.calc_area() < 1e-12 or len(set(f.verts)) < 3]
bmesh.ops.delete(bm, geom=degen, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
print('WELD verts', nv0, '->', len(bm.verts), 'faces', nf0, '->', len(bm.faces), 'degenerate', len(degen))
bm.to_mesh(mesh.data); bm.free()
for node, (bp, tri) in placed.items():
    me = bpy.data.meshes.new(node)
    me.from_pydata([tuple(p) for p in bp], [], [tuple(int(x) for x in t) for t in tri])
    me.update()
    o = bpy.data.objects.new(node, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(bpy.data.materials.new('Crawler_' + node))
print('OBJ', mesh.name, 'tris', len(mesh.data.polygons), 'verts', len(mesh.data.vertices),
      'mats', [m.name for m in mesh.data.materials])
print('GROUPS', [g.name for g in mesh.vertex_groups])
print('ACTIONS', [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
xs = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
print('BBOX', [round(min(v[i] for v in xs), 3) for i in range(3)], [round(max(v[i] for v in xs), 3) for i in range(3)])
print('RIG_XFORM', [tuple(round(c, 4) for c in r) for r in rig.matrix_world], 'MESH_PARENT',
      mesh.parent.name if mesh.parent else None)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'base.blend'))
print('SAVED base.blend')
