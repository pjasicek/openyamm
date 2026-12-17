"""The Succubus's lyre horns joined into the witch's Body mesh (part 11, own material and texture, rigid on Bip01 Head).
Geometry from horn_mesh.py (camera space of the witch's head masters: the rest pose lifted onto the floor, so blend
z = camera z + the Body's lowest z here). UVs: u round the tube (0..1 with a seam column), v along it (root 0, tip 1)
into textures/horn_*.png (horn_texture.py). Other UV layers get 0; attributes part 11, head 0, hand 0.
Args: <in blend> <out blend>"""
import bpy, bmesh, sys, os
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from horn_mesh import horn_tube, SIDES
IN, OUT = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
Mw = body.matrix_world
zmin = min((Mw @ v.co).z for v in me.vertices)
Mi = Mw.inverted()
objs = []
for side in ('right', 'left'):
    V, F, ring, tt = horn_tube(side)
    V = V.copy(); V[:, 2] += zmin
    nring = (len(V) - 1) // SIDES
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    vs = [bm.verts.new((Mi @ Vector(p.tolist()))) for p in V]
    for f in F:
        face = bm.faces.new([vs[i] for i in f])
        js = [(i % SIDES) if i < nring * SIDES else None for i in f]
        real = [j for j in js if j is not None]
        wrap = (0 in real) and (SIDES - 1 in real)
        for l, i, j in zip(face.loops, f, js):
            if j is None:
                u = (np.mean(real) + 0.5) / SIDES
            else:
                u = (SIDES if (wrap and j == 0) else j) / SIDES
            l[uvl].uv = (u, float(tt[i]))
    bm.normal_update()
    # outward: away from the tube's own centreline (the ring centres)
    for face in bm.faces:
        c = np.array(face.calc_center_median())
        idx = [v.index for v in face.verts]
        k = min(ring[i] for i in idx)
        rc = np.array([np.mean([tuple(vs[k * SIDES + j].co) for j in range(SIDES)], axis=0)]).ravel() \
            if k < nring else c
        if np.dot(np.array(face.normal), c - rc) < 0: face.normal_flip()
    m = bpy.data.meshes.new(f'Horn_{side}'); bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(f'Horn_{side}', m); bpy.context.scene.collection.objects.link(o)
    o.matrix_world = Mw.copy()
    nf = len(m.polygons)
    for name, val in (('part', 11), ('hand', 0), ('head', 0)):
        if name in me.attributes:
            a = m.attributes.new(name, 'INT', 'FACE'); a.data.foreach_set('value', [val] * nf)
    for uvn in [u.name for u in me.uv_layers if u.name not in m.uv_layers]: m.uv_layers.new(name=uvn)
    g = o.vertex_groups.new(name='Bip01 Head'); g.add(list(range(len(m.vertices))), 1.0, 'REPLACE')
    for p in m.polygons: p.use_smooth = True
    objs.append(o)
    print('HORN', side, 'tris', nf, 'root', np.round(V[0], 3).tolist(), 'tip', np.round(V[-1], 3).tolist())
for o in bpy.data.objects: o.select_set(o in objs or o is body)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('HORNS joined, body faces', len(body.data.polygons), 'zmin', round(zmin, 4), '->', OUT)
