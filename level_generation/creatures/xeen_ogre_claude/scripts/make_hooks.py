"""The Giant's iron hook (Darkside image 22: a round iron bar held in each fist, the top bent into a J hook that curls
outward and down, blood on the hook and running down the bar; the fist holds it near the bottom with a short stub
below). One mesh for both hands (mirrored by the bone frame at export).
Prop space: +Y up the bar from the grip centre (origin = the solved handle centre of work/grip_pose_<S>.json), the hook
curls toward +X (export turns +X away from the body). Sizes for the 2.0 m working body: bar radius 1.7 cm, stub 11 cm
below the grip centre with a knob, 44 cm straight bar above it, the hook a 7.5 cm radius arc over 205 degrees ending in
a tapered point.
Texture (procedural, 512 x 128, u along the bar from the stub to the point, v round it): dark forged iron with hammer
marks and bright scratches; blood smeared over the hook and in runs down the bar, thinning toward the fist.
Writes work/hook_dims.json (the texture is hook_tex.py, plain python3), work/hook.blend (object 'HookMesh', UVMap) and prints the triangle count.
Args: none"""
import bpy, bmesh, os, math
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(HERE, *p)
RAD, STUB, BAR, HOOK_R, HOOK_DEG = 0.017, 0.11, 0.44, 0.075, 205.0
SIDES = 8

# ---------------------------------------------------------------- centre line (points, tangents, radius)
pts = []
for y in [-STUB, -STUB + 0.008, -STUB + 0.025, -0.05, 0.05, 0.2, 0.34, BAR]:
    pts.append((Vector((0, y, 0)), Vector((0, 1, 0))))
cx = Vector((HOOK_R, BAR, 0))
for a in np.linspace(0, math.radians(HOOK_DEG), 17)[1:]:
    p = cx + Vector((-HOOK_R * math.cos(a), HOOK_R * math.sin(a), 0))
    t = Vector((math.sin(a), math.cos(a), 0))
    pts.append((p, t))
n = len(pts)
L = [0.0]
for i in range(1, n):
    L.append(L[-1] + (pts[i][0] - pts[i - 1][0]).length)
total = L[-1]
rad = []
for i, l in enumerate(L):
    r = RAD
    if l < 0.025:                                   # knob at the stub's end
        r = RAD * (1.35 - 0.35 * (0.025 - l) / 0.025 * 0.6)
    tip = total - l
    if tip < 0.09:                                  # tapered point
        r = RAD * max(0.08, tip / 0.09) ** 0.8
    rad.append(r)

bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
rings = []
prev_n = Vector((0, 0, 1))
for (p, t), r in zip(pts, rad):
    nrm = (prev_n - t * prev_n.dot(t)).normalized(); prev_n = nrm
    b = t.cross(nrm)
    ring = []
    for k in range(SIDES):
        a = 2 * math.pi * k / SIDES
        ring.append(bm.verts.new(p + (nrm * math.cos(a) + b * math.sin(a)) * r))
    rings.append(ring)
for i in range(n - 1):
    for k in range(SIDES):
        k2 = (k + 1) % SIDES
        f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
        for lp, (ii, kk) in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))):
            lp[uvl].uv = (L[ii] / total, kk / SIDES)
# caps
for ring, rev in ((rings[0], True), (rings[-1], False)):
    c = bm.verts.new(sum((v.co for v in ring), Vector()) / SIDES)
    for k in range(SIDES):
        vs = (c, ring[(k + 1) % SIDES], ring[k]) if rev else (c, ring[k], ring[(k + 1) % SIDES])
        f = bm.faces.new(vs)
        u = 0.002 if rev else 0.998
        for lp in f.loops:
            lp[uvl].uv = (u, 0.5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bmesh.ops.triangulate(bm, faces=bm.faces)
me = bpy.data.meshes.new('HookMesh'); bm.to_mesh(me); bm.free()
for p in me.polygons:
    p.use_smooth = True

import json
os.makedirs(R('work'), exist_ok=True)
json.dump({'total': total, 'stub': STUB, 'bar': BAR, 'radius': RAD,
           'centreline': [[round(x, 5) for x in p] for p, _ in pts]}, open(R('work', 'hook_dims.json'), 'w'))
ob = bpy.data.objects.new('HookMesh', me)
bpy.context.scene.collection.objects.link(ob)
os.makedirs(R('work'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=R('work', 'hook.blend'))
print('HOOK', len(me.polygons), 'tris', 'length', round(total, 3), 'm')
