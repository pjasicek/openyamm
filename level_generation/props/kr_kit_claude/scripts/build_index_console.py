"""kr_index_console (route BP): D02's index console and manifest desk (intended view d02_v1: the low desk at the end of
the Index hall with three lit panels): a desk 768 long, 384 deep and 352 tall, chamfered ends, a recessed plinth, the
top sloping down toward the reader (the front, -Y) with three framed glass panels in it. Writes
work/kr_index_console/geometry.glb.
Usage: blender -b --factory-startup --python build_index_console.py"""
import math
import os
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bp_lib as B  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, D = 384.0, 192.0                     # half length, half depth
B.reset()
outline = [(-170, 0), (170, 0), (170, 40), (D, 48), (D, 330), (170, 352), (40, 352), (-D, 250), (-D, 48), (-170, 40)]
desk = B.prism_yz('desk', outline, -W, W)
for sx in (-1, 1):
    for sy in (-1, 1):
        c = 72.0
        tri = [(sx * W, sy * D), (sx * (W - c), sy * D), (sx * W, sy * (D - c))]
        tri = tri if sx * sy < 0 else tri[::-1]
        bm = bmesh.new()
        lo = [bm.verts.new((x, y, -10)) for x, y in tri]
        hi = [bm.verts.new((x, y, 400)) for x, y in tri]
        bm.faces.new(lo)
        bm.faces.new(hi[::-1])
        for i in range(3):
            j = (i + 1) % 3
            bm.faces.new((lo[j], lo[i], hi[i], hi[j]))
        B.boolean(desk, B.obj_from_bmesh('corner', bm))
# The slope: from the front edge (y -192, z 250) up to (y 40, z 352).
a = math.atan2(352 - 250, 40 + D)
S = (0.0, math.cos(a), math.sin(a))
N = (0.0, -math.sin(a), math.cos(a))
O = (0.0, -D, 250.0)
length = math.hypot(352 - 250, 40 + D)


def slab(name, u0, u1, v0, v1, w0, w1):
    bm = bmesh.new()
    pts = []
    for w in (w0, w1):
        for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
            pts.append(bm.verts.new((O[0] + u, O[1] + v * S[1] + w * N[1], O[2] + v * S[2] + w * N[2])))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([pts[i] for i in f])
    return B.obj_from_bmesh(name, bm)


for k, cx in enumerate((-232.0, 0.0, 232.0)):
    v0, v1 = 0.18 * length, 0.86 * length
    frame = slab(f'frame{k}', cx - 104, cx + 104, v0, v1, -4, 9)
    B.boolean(frame, slab('inner', cx - 86, cx + 86, v0 + 16, v1 - 16, -10, 20))
    B.boolean(desk, frame, 'UNION')
    B.boolean(desk, slab('glass', cx - 86, cx + 86, v0 + 16, v1 - 16, -5, 10))
B.finish_solid(desk, bevel=3.0)
# Even triangles for the layout gate (208 long thin ones stretched every chart): two simple cuts an edge.
import bpy  # noqa: E402
bpy.context.view_layer.objects.active = desk
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.subdivide(number_cuts=2, smoothness=0.0)
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.object.mode_set(mode='OBJECT')
B.export(os.path.join(KIT, 'work', 'kr_index_console', 'geometry.glb'), [desk])
