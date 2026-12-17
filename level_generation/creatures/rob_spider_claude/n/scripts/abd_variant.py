"""The big-abdomen mesh variant (Dread Spider and Black Widow, Maestro xm1203 / xm1204): the abdomen piece, rigid on
its own bone, scaled and raised about the pedicel (the Abdomen bone head). Used by anim_spider.py (so the clips'
floor fits see the big abdomen) and export_spider.py (the textured mesh), with the same spec.
Spec "sx,sy,sz,pitch,dz[,cap]" in Blender axes: scale side, length (back) and height, pitch the rear up (degrees),
lift. Vertices move by their Abdomen weight, so the pedicel blend stretches smoothly. Same maths as abd_fit.py.
",cap" (audit fix F4, 2026-12-12): the pivot is the abdomen's front cap (the mean of its rigid vertices within 2 cm of
its front) instead of the pedicel, so the cap stays against the cephalothorax and the blend band keeps about its rest
length (scaled about the pedicel it stretched 1.7x, 3.2x at most, into a grey stalk seen from the front)."""
import math

import bpy
from mathutils import Matrix, Vector


def parse(spec):
    if not spec:
        return None
    parts = spec.split(',')
    sx, sy, sz, pitch, dz = (float(x) for x in parts[:5])
    return sx, sy, sz, pitch, dz, (parts[5] if len(parts) > 5 else 'pedicel')


def apply(mesh, rig, spec):
    params = parse(spec)
    if params is None:
        return 0
    sx, sy, sz, pitch, dz, mode = params
    pivot = rig.matrix_world @ rig.data.bones['Abdomen'].head_local
    group = mesh.vertex_groups['Abdomen'].index
    to_world = mesh.matrix_world
    if mode == 'cap':
        rigid = [to_world @ v.co for v in mesh.data.vertices
                 if next((g.weight for g in v.groups if g.group == group), 0.0) >= 0.99]
        front = min(p.y for p in rigid)
        cap = [p for p in rigid if p.y < front + 0.02]
        pivot = sum(cap, Vector()) / len(cap)
    to_local = to_world.inverted()
    rot = Matrix.Rotation(math.radians(pitch), 3, 'X')
    moved = 0
    for v in mesh.data.vertices:
        w = next((g.weight for g in v.groups if g.group == group), 0.0)
        if w <= 0.0:
            continue
        p = to_world @ v.co
        d = p - pivot
        d = Vector((d.x * sx, d.y * sy, d.z * sz))
        d = rot @ d + Vector((0, 0, dz))
        v.co = to_local @ (p + ((pivot + d) - p) * w)
        moved += 1
    mesh.data.update()
    bpy.context.view_layer.update()
    print('ABDOMEN variant', params, 'vertices moved', moved)
    return moved
