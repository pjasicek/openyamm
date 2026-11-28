"""The Grafted Custodian: hes_custodian's LOD0 (mesh, rig, clips kept) with flesh grafts grown through it.
-- [out.blend]   (default work/cust_grafted.blend). Prints per-part triangle counts."""
import bpy, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
from common import *
import graftlib as G

a = args()
out = a[0] if a else os.path.join(HERE, 'work', 'cust_grafted.blend')
reset()
import_glb(os.path.join(HERE, 'source', 'hes_custodian_lod0.glb'))
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.startswith('Icosphere'):
        bpy.data.objects.remove(o, do_unlink=True)
rig = bpy.data.objects['Custodian_Rig']
body = bpy.data.objects['Custodian']
rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
host = G.Host(body)
C = Vector((0, 0, 1.84))
base_tris = len(body.data.polygons)

F = G.Flesh('CustFlesh')
# 1. the cracked panel, upper front-left (+X): the big mass bursting out of the hole
p1, n1 = F.mass(host, C, (0.5, -0.5, 0.7), 0.34, lobes=6, flat=0.7, spread=0.6, rise=0.3, seed=1)
# 2. the belt seam, back-right: a band spilling out along the equator
p2, n2 = F.mass(host, C, (-0.62, 0.74, 0.02), 0.22, lobes=4, flat=0.55, spread=0.6, seed=2)
# 3. the belt seam, front-right low
p3, n3 = F.mass(host, C, (-0.72, -0.6, -0.12), 0.15, lobes=3, flat=0.55, spread=0.55, seed=3)
# 4./5. over the shoulder mounts (on the sphere, above the hubs)
p4, n4 = F.mass(host, C, (0.82, 0.05, 0.5), 0.17, lobes=3, flat=0.6, spread=0.55, seed=4)
p5, n5 = F.mass(host, C, (-0.72, 0.22, 0.62), 0.13, lobes=3, flat=0.55, spread=0.55, seed=5)
# 6. round the sensor post's foot, behind it
p6, n6 = F.mass(host, C, (0.12, 0.42, 0.9), 0.15, lobes=4, flat=0.55, spread=0.6, seed=6)
# 7. lower back: the egg-sac bed
p7, n7 = F.mass(host, C, (0.35, 0.7, -0.45), 0.2, lobes=4, flat=0.6, spread=0.6, seed=7)
# veins crawling over the shell between the masses and out into the clean alloy
VEINS = [((0.5, -0.5, 0.7), (0.05, -0.75, 0.55), 0.045), ((0.5, -0.5, 0.7), (0.82, 0.05, 0.5), 0.05),
         ((0.5, -0.5, 0.7), (0.12, 0.42, 0.9), 0.045), ((0.12, 0.42, 0.9), (-0.72, 0.22, 0.62), 0.04),
         ((-0.62, 0.74, 0.02), (0.35, 0.7, -0.45), 0.045), ((-0.62, 0.74, 0.02), (-0.5, 0.55, 0.62), 0.035),
         ((-0.72, -0.6, -0.12), (-0.62, 0.74, 0.02), 0.035), ((0.35, 0.7, -0.45), (0.85, 0.2, -0.25), 0.035),
         ((0.82, 0.05, 0.5), (0.7, 0.6, 0.25), 0.03), ((-0.72, -0.6, -0.12), (-0.3, -0.85, -0.35), 0.028)]
# flesh swelling out of the belt seam (the equator gap between the rings), back-right and front-left
for i, (d0, d1) in enumerate((((-0.87, 0.49, 0.0), (-0.25, 0.97, 0.0)), ((0.9, -0.43, 0.0), (0.5, -0.86, 0.0)))):
    F.vein(host, C, d0, d1, 0.065, 0.05, steps=12, wiggle=0.03, seed=40 + i, lift=0.2)
for i, (d, cnt, ln, r) in enumerate((((0.5, -0.5, 0.7), 7, 0.55, 0.035), ((-0.62, 0.74, 0.02), 5, 0.45, 0.03),
                                     ((-0.72, -0.6, -0.12), 4, 0.35, 0.025), ((0.82, 0.05, 0.5), 4, 0.35, 0.028),
                                     ((-0.72, 0.22, 0.62), 3, 0.3, 0.024), ((0.12, 0.42, 0.9), 5, 0.4, 0.028),
                                     ((0.35, 0.7, -0.45), 5, 0.4, 0.03))):
    F.roots(host, C, d, cnt, ln, r, seed=i)
for i, (d0, d1, r) in enumerate(VEINS):
    F.vein(host, C, d0, d1, r * 0.62, steps=9, seed=10 + i)
F.clear([(1.4, -0.124, 1.73), (-1.4, -0.124, 1.73)], 0.3)   # the shoulder hubs turn: keep flesh 30 cm off
flesh = F.build(host, 2700, seed=3, amp=0.026, freq=5.0)
G.skin(flesh, host, rigid='Body')   # every body graft rigid on Body (the arms swing past, gate_clips.py)
assert flesh.vertex_groups['Body'] is not None

# no flesh on the arms: every arm graft tried met the upper-arm pistons or the disc in some clip (gate_clips.py);
# the joints are covered by the shoulder masses on the sphere
parts = [flesh]
# bone spurs out of the big mass and the back band; chitin egg sacs on the masses
t1 = (n1 + Vector((0.2, 0.1, 0.5))).normalized()
SPURS = [(p1 + n1 * 0.05, (n1 + Vector((0.3, 0.2, 0.6))).normalized(), 0.85, 0.1, (-0.3, 0.3, 0.0)),
         (p1 + n1 * 0.05 + Vector((-0.12, -0.15, -0.08)), (n1 + Vector((0.0, -0.6, 0.1))).normalized(), 0.5, 0.065, (0, 0, 0.35)),
         (p2 + n2 * 0.03, (n2 + Vector((0.2, 0.5, 0.3))).normalized(), 0.4, 0.055, (0.3, 0, 0.2)),
         (p6 + n6 * 0.03, (n6 + Vector((0.0, 0.8, 0.1))).normalized(), 0.34, 0.045, (0, 0.2, -0.2))]
for i, (root, d, L, r, bend) in enumerate(SPURS):
    s = G.spur(f'Spur{i}', root, d, L, r, bend=bend)
    G.skin(s, host, rigid=True)
    parts.append(s)
SACS = [((0.5, -0.5, 0.7), (0.2, 0.05, -0.1), 0.15), ((0.5, -0.5, 0.7), (0.05, 0.24, 0.05), 0.12),
        ((0.35, 0.7, -0.45), (0.1, 0.08, 0.0), 0.17), ((0.35, 0.7, -0.45), (-0.16, 0.02, 0.06), 0.14),
        ((0.35, 0.7, -0.45), (0.02, -0.04, -0.18), 0.12), ((-0.62, 0.74, 0.02), (0.12, -0.05, 0.1), 0.12),
        ((0.82, 0.05, 0.5), (0.0, -0.1, 0.06), 0.07)]
for i, (d, off, r) in enumerate(SACS):
    p, n, _ = host.hit(C, d)
    q, qn, _ = host.surface(p + Vector(off))
    s = G.nodule(f'Sac{i}', q + qn * r * 0.8, qn, r, flat=0.85, seed=i)
    G.skin(s, host, rigid=True)
    parts.append(s)
counts = {o.name: len(o.data.polygons) for o in parts}
G.join_into(body, parts)
graft = sum(counts.values())
print('GRAFTS', counts)
print('TRIS base', base_tris, 'grafts', graft, 'total', len(body.data.polygons))
os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SAVED', out)
