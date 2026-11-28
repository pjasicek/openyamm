"""The corrupted drone: hes_drone (reduced, hes_drone_reduce_claude) LOD0 with mesh, rig, clips, thrust and gear
bones kept, plus light flesh grafts on the clean forward casing. -- [out.blend] (default work/drone_grafted.blend)"""
import bpy, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
from common import *
import graftlib as G

a = args()
out = a[0] if a else os.path.join(HERE, 'work', 'drone_grafted.blend')
reset()
import_glb(os.path.join(HERE, 'source', 'hes_drone.glb'), keep=['HDR', 'HDR_Thrust'])
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.startswith('Icosphere'):
        bpy.data.objects.remove(o, do_unlink=True)
rig = bpy.data.objects['HDR_Rig']
body = bpy.data.objects['HDR']
rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
host = G.Host(body)
C = Vector((0, 0.0, 0.26))
base_tris = len(body.data.polygons)
F = G.Flesh('DroneFlesh', resolution=0.0055)
# the casing's clean left flank (+X) and top, between the lens collar and the old overgrowth
p1, n1 = F.mass(host, C, (1.0, -0.05, 0.15), 0.055, lobes=4, flat=0.6, spread=0.6, rise=0.3, seed=21)
p2, n2 = F.mass(host, C, (0.55, -0.35, 0.75), 0.035, lobes=3, flat=0.55, spread=0.6, seed=22)
p3, n3 = F.mass(host, C, (0.75, 0.2, -0.55), 0.04, lobes=3, flat=0.55, spread=0.6, seed=23)
for i, (d, cnt, ln, r) in enumerate((((1.0, -0.05, 0.15), 5, 0.5, 0.009), ((0.55, -0.35, 0.75), 3, 0.45, 0.007),
                                     ((0.75, 0.2, -0.55), 3, 0.4, 0.007))):
    F.roots(host, C, d, cnt, ln, r, seed=30 + i)
F.vein(host, C, (1.0, -0.05, 0.15), (0.6, 0.6, 0.4), 0.01, steps=8, seed=41)
F.vein(host, C, (0.55, -0.35, 0.75), (-0.2, 0.3, 0.95), 0.008, steps=8, seed=42)
flesh = F.build(host, 520, seed=5, amp=0.004, freq=30.0, cull_depth=0.008)
G.skin(flesh, host, rigid='Body')
parts = [flesh]
for i, (d, off, r) in enumerate((((1.0, -0.05, 0.15), (0.0, 0.03, 0.02), 0.022), ((1.0, -0.05, 0.15), (0.0, -0.035, -0.015), 0.017))):
    p, n, _ = host.hit(C, d)
    q, qn, _ = host.surface(p + Vector(off))
    s = G.nodule(f'Sac{i}', q + qn * r * 0.8, qn, r, flat=0.85, seg=8, ring=6, seed=i)
    G.skin(s, host, rigid='Body')
    parts.append(s)
s = G.spur('Spur0', p1 + n1 * 0.01, (n1 + Vector((0, 0.5, 0.5))).normalized(), 0.09, 0.014, bend=(0, 0.3, 0))
G.skin(s, host, rigid='Body')
parts.append(s)
counts = {o.name: len(o.data.polygons) for o in parts}
G.join_into(body, parts)
print('GRAFTS', counts)
print('TRIS base', base_tris, 'grafts', sum(counts.values()), 'total', len(body.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SAVED', out)
