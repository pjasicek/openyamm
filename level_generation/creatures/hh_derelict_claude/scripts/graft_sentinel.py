"""The corrupted sentinel: hes_sentinel LOD0 (mesh, rig, clips kept) with light flesh grafts on the base dome and
the head's rear shells (clear of the barrels' pitch and recoil). -- [out.blend] (default work/sentinel_grafted.blend)"""
import bpy, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
from common import *
import graftlib as G

a = args()
out = a[0] if a else os.path.join(HERE, 'work', 'sentinel_grafted.blend')
reset()
import_glb(os.path.join(HERE, 'source', 'hes_sentinel_lod0.glb'))
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.startswith('Icosphere'):
        bpy.data.objects.remove(o, do_unlink=True)
rig = bpy.data.objects['SentinelRig']
body = bpy.data.objects['Sentinel']
rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
host = G.Host(body)
base_tris = len(body.data.polygons)
CB, CH = Vector((0, 0.05, 0.0)), Vector((0, 0.25, 0.85))
parts = []
# base dome: spills from under the head onto the dome, front-left and back-right
F = G.Flesh('BaseFlesh', resolution=0.011)
for i, (d, r) in enumerate((((0.72, -0.5, 0.32), 0.14), ((-0.62, 0.62, 0.3), 0.15), ((-0.82, -0.3, 0.28), 0.1))):
    F.mass(host, CB, d, r, lobes=4, flat=0.65, spread=0.6, rise=0.4, seed=50 + i)
    F.roots(host, CB, d, 4, 0.35, 0.016, seed=60 + i)
F.vein(host, CB, (0.72, -0.5, 0.32), (0.3, 0.85, 0.3), 0.016, steps=10, seed=70)
swept = F.clear_swept(body, 'B_Head', (0, 0, 0.315), 22, 0.09)
from mathutils.kdtree import KDTree
kd = KDTree(len(swept))
for i, p_ in enumerate(swept):
    kd.insert(p_, i)
kd.balance()   # the head scans +-20 degrees over the base
base = F.build(host, 1000, seed=7, amp=0.008, freq=14.0, cull_depth=0.015)
import bmesh
bm = bmesh.new()
bm.from_mesh(base.data)
near = [f for f in bm.faces if any(kd.find(v.co)[2] < 0.035 for v in f.verts)]
bmesh.ops.delete(bm, geom=near, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(base.data)
bm.free()
print('SWEEP cull', len(near), 'base flesh faces')
G.skin(base, host, rigid='B_Root')
parts.append(base)
# head: a mass on each rear shell
H = G.Flesh('HeadFlesh', resolution=0.011)
for i, (d, r) in enumerate((((0.9, 0.42, 0.15), 0.085), ((-0.85, 0.5, 0.3), 0.07))):
    H.mass(host, CH, d, r, lobes=3, flat=0.55, spread=0.6, seed=80 + i)
    H.roots(host, CH, d, 3, 0.3, 0.014, seed=90 + i)
head = H.build(host, 600, seed=9, amp=0.007, freq=14.0, cull_depth=0.015)
G.skin(head, host, rigid='B_Head')
parts.append(head)
for i, (c, d, r, bone) in enumerate(((CB, (0.72, -0.5, 0.32), 0.055, 'B_Root'), (CB, (-0.62, 0.62, 0.3), 0.06, 'B_Root'),
                                     (CB, (-0.62, 0.62, 0.3), 0.045, 'B_Root'), (CH, (0.9, 0.42, 0.15), 0.045, 'B_Head'))):
    p, n, _ = host.hit(c, d)
    q, qn, _ = host.surface(p + Vector((0.05 * (i % 2), 0.06 * ((i + 1) % 2), 0.02)))
    if bone == 'B_Root' and kd.find(q)[2] < r * 1.3 + 0.03:
        print('SKIP sac', i, 'in the head sweep')
        continue
    s = G.nodule(f'Sac{i}', q + qn * r * 0.8, qn, r, flat=0.85, seed=i)
    G.skin(s, host, rigid=bone)
    parts.append(s)
p, n, _ = host.hit(CB, (-0.62, 0.62, 0.3))
s = G.spur('Spur0', p + n * 0.02, (n + Vector((-0.4, 0.4, 0.25))).normalized(), 0.24, 0.035, bend=(0, 0, 0.25))
G.skin(s, host, rigid='B_Root')
parts.append(s)
for o in list(parts[2:]):          # sacs and spurs on the base must stay out of the head's sweep too
    gi = o.vertex_groups['B_Root'].index
    if any(g.group == gi and g.weight > 0.5 for g in o.data.vertices[0].groups) and min(kd.find(v.co)[2] for v in o.data.vertices) < 0.05:
        print('SKIP', o.name, 'in the head sweep')
        parts.remove(o)
        bpy.data.objects.remove(o, do_unlink=True)
counts = {o.name: len(o.data.polygons) for o in parts}
G.join_into(body, parts)
print('GRAFTS', counts)
print('TRIS base', base_tris, 'grafts', sum(counts.values()), 'total', len(body.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SAVED', out)
