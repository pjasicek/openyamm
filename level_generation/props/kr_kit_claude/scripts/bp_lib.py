"""bpy helpers for lane P's built props (route BP: our own mesh, painted by Meshy on our UVs).

Map units, Z up, the front toward Blender -Y (glTF +Z), origin at the bottom centre. Solids are made as closed meshes
and combined with exact Booleans; `finish_solid` bevels hard edges a little (rounded Ancient edges, and so prep_uv's
smooth shading does not smear across them) and triangulates.
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def obj_from_bmesh(name, bm):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def revolve_x(name, profile, segments=48, zc=0.0, yc=0.0, a0=0.0, closed=False):
    """A closed solid of revolution about the line (y = yc, z = zc) parallel to X. profile: [(x, r)], r = 0 at a pole;
    closed=True: the profile is a loop (a ring with that cross-section)."""
    bm = bmesh.new()
    rings = []
    for x, r in profile:
        if r <= 1e-6:
            rings.append([bm.verts.new((x, yc, zc))])
        else:
            rings.append([bm.verts.new((x, yc + r * math.cos(a0 + 2 * math.pi * j / segments),
                                        zc + r * math.sin(a0 + 2 * math.pi * j / segments)))
                          for j in range(segments)])
    _skin(bm, rings, segments, closed)
    return obj_from_bmesh(name, bm)


def revolve_z(name, profile, segments=48, a0=0.0, closed=False):
    """A closed solid of revolution about the Z axis. profile: [(r, z)] from bottom to top, r = 0 at a pole;
    closed=True: the profile is a loop."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 1e-6:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(a0 + 2 * math.pi * j / segments),
                                        r * math.sin(a0 + 2 * math.pi * j / segments), z))
                          for j in range(segments)])
    _skin(bm, rings, segments, closed)
    return obj_from_bmesh(name, bm)


def _skin(bm, rings, segments, closed=False):
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for j in range(segments):
                bm.faces.new((a[0], b[(j + 1) % segments], b[j]))
        elif len(b) == 1:
            for j in range(segments):
                bm.faces.new((a[j], a[(j + 1) % segments], b[0]))
        else:
            for j in range(segments):
                k = (j + 1) % segments
                bm.faces.new((a[j], a[k], b[k], b[j]))
    if closed:
        return
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])


def box(name, x0, y0, z0, x1, y1, z1):
    bm = bmesh.new()
    v = [bm.verts.new(c) for c in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                   (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f])
    return obj_from_bmesh(name, bm)


def prism_yz(name, outline, x0, x1):
    """A prism along X from a convex or simple outline [(y, z)] (counter-clockwise seen from +X)."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in outline]
    b = [bm.verts.new((x1, y, z)) for y, z in outline]
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return obj_from_bmesh(name, bm)


def prism_xz(name, outline, y0, y1):
    """A prism along Y from an outline [(x, z)]."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in outline]
    b = [bm.verts.new((x, y1, z)) for x, z in outline]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[j], a[i], b[i], b[j]))
    return obj_from_bmesh(name, bm)


def boolean(target, other, op='DIFFERENCE', keep=False):
    mod = target.modifiers.new('b', 'BOOLEAN')
    mod.operation = op
    mod.solver = 'EXACT'
    mod.object = other
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if not keep:
        bpy.data.objects.remove(other, do_unlink=True)
    return target


def union_all(target, others):
    for o in others:
        boolean(target, o, 'UNION')
    return target


def finish_solid(ob, bevel=2.5, segments=1, angle=40.0):
    """Bevel edges sharper than `angle`, then triangulate."""
    if bevel > 0:
        mod = ob.modifiers.new('bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = segments
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(angle)
        mod.harden_normals = False
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='SHORT_EDGE', ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def bounds(objs):
    lo = Vector((1e9,) * 3)
    hi = Vector((-1e9,) * 3)
    for o in objs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    return lo, hi


def tri_count(objs):
    return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)


def export(path, objs):
    """Geometry only (no materials): the source of prep_uv.py (props.json `geometry_source`)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.context.scene.objects:
        o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True,
                              export_materials='NONE', export_animations=False, export_attributes=False)
    lo, hi = bounds(objs)
    print(f'GEOMETRY {path}: triangles {tri_count(objs)}, x {lo.x:.1f}..{hi.x:.1f}, y {lo.y:.1f}..{hi.y:.1f}, '
          f'z {lo.z:.1f}..{hi.z:.1f}')


# --- wave 2 helpers (P-M stint 4): tubes, tori, revolves about any axis, glowing boxes -------------------------------

def place(ob, rot=(0.0, 0.0, 0.0), loc=(0.0, 0.0, 0.0)):
    """Rotate (degrees, XYZ Euler) then translate a mesh object, baked into its vertices."""
    from mathutils import Euler, Matrix
    m = Matrix.Translation(Vector(loc)) @ Euler(tuple(math.radians(a) for a in rot), 'XYZ').to_matrix().to_4x4()
    ob.data.transform(m)
    ob.data.update()
    return ob


def revolve_y(name, profile, segments=48, centre=(0.0, 0.0, 0.0)):
    """A solid of revolution about a line parallel to Y through `centre`; profile [(r, y)] from back (+y) to front."""
    ob = revolve_z(name, [(r, -y) for r, y in profile], segments)
    # revolve_z's axis is Z, the profile's z = -y: turn Z onto -Y (rotate +90 about X maps z -> -y... ) then shift.
    place(ob, rot=(90.0, 0.0, 0.0), loc=centre)
    return ob


def frames(path):
    """Parallel-transport frames (tangent, normal, binormal) along a polyline."""
    pts = [Vector(p) for p in path]
    tangents = []
    for i in range(len(pts)):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        tangents.append((b - a).normalized())
    t0 = tangents[0]
    helper = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    n = t0.cross(helper).normalized()
    out = []
    for t in tangents:
        n = (n - t * n.dot(t)).normalized()
        out.append((t, n, t.cross(n).normalized()))
    return pts, out


def sweep(name, path, radius, segments=16, caps=True, radii=None):
    """A closed tube of `radius` (or per-point `radii`) along a polyline path."""
    pts, fr = frames(path)
    bm = bmesh.new()
    rings = []
    for i, (p, (t, n, b)) in enumerate(zip(pts, fr)):
        r = radii[i] if radii else radius
        rings.append([bm.verts.new(p + (n * math.cos(2 * math.pi * j / segments) +
                                        b * math.sin(2 * math.pi * j / segments)) * r) for j in range(segments)])
    for a, c in zip(rings, rings[1:]):
        for j in range(segments):
            k = (j + 1) % segments
            bm.faces.new((a[j], a[k], c[k], c[j]))
    if caps:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    return obj_from_bmesh(name, bm)


def arc(centre, radius, a0, a1, steps, u=(1, 0, 0), v=(0, 0, 1)):
    """Points on a circular arc in the plane spanned by unit vectors u, v (angles in degrees, from u toward v)."""
    c, u, v = Vector(centre), Vector(u), Vector(v)
    return [c + (u * math.cos(math.radians(a0 + (a1 - a0) * i / steps)) +
                 v * math.sin(math.radians(a0 + (a1 - a0) * i / steps))) * radius for i in range(steps + 1)]


def line(a, b, steps):
    a, b = Vector(a), Vector(b)
    return [a + (b - a) * (i / steps) for i in range(steps + 1)]


def torus(name, major, minor, seg_major=32, seg_minor=12):
    """A torus about Z at the origin (rotate it with place())."""
    bm = bmesh.new()
    rings = []
    for i in range(seg_major):
        a = 2 * math.pi * i / seg_major
        c, s = math.cos(a), math.sin(a)
        rings.append([bm.verts.new(((major + minor * math.cos(2 * math.pi * j / seg_minor)) * c,
                                    (major + minor * math.cos(2 * math.pi * j / seg_minor)) * s,
                                    minor * math.sin(2 * math.pi * j / seg_minor))) for j in range(seg_minor)])
    for i in range(seg_major):
        a, b = rings[i], rings[(i + 1) % seg_major]
        for j in range(seg_minor):
            k = (j + 1) % seg_minor
            bm.faces.new((a[j], b[j], b[k], a[k]))
    return obj_from_bmesh(name, bm)


def cylinder_rings(name, r, z0, z1, segments=12, step=64.0, centre=(0.0, 0.0)):
    """A capped vertical cylinder with a ring every `step` (no long thin triangles for the layout gate)."""
    n = max(1, int(math.ceil((z1 - z0) / step)))
    return revolve_z(name, [(0, z0)] + [(r, z0 + (z1 - z0) * i / n) for i in range(n + 1)] + [(0, z1)], segments) \
        if centre == (0.0, 0.0) else place(cylinder_rings(name, r, z0, z1, segments, step), loc=(centre[0], centre[1], 0))


def write_glow(prop, boxes, objs):
    """work/<prop>/glow.json: glowing boxes in build coordinates plus the build's bounds, for scripts/glow_parts.py
    (which finds the boxes again in the locked upload through the bounds). box: [x0, y0, z0, x1, y1, z1]; optional
    `up` (min normal z of a triangle), `color` [r, g, b] (default the props.json glow colour)."""
    import json
    lo, hi = bounds(objs)
    kit = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(kit, 'work', prop, 'glow.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump({'bounds': [list(lo), list(hi)], 'boxes': boxes}, open(path, 'w'), indent=1)
    print('GLOW', path, len(boxes))
