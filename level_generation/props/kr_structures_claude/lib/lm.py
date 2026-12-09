"""Shared bpy helpers for Kore's structure BModels (lane P, route S; copied from Hesper's hh_landmarks_claude).

Every landmark is a Blender GLB that Map Studio imports as outdoor BModels (`kind: model`, `from: {glb}`, H-44).
Rules the importer enforces (openyamm-studio/README.md, core/OutdoorGlb): material name = the world's face texture;
coplanar same-material faces with one continuous picture join into convex faces of up to 20 corners; no face under
32 square units, no corner sharper than 2 degrees, no concave face, at most 1000 faces per mesh.

Conventions here:
- Map units, Blender X east, Y north, Z up (exported with Blender's default +Y up; Studio's `up: y` turns it back).
- Faces are built as explicit convex polygons with outward winding (`out` hint), never with shared vertices
  between faces, so every face keeps its own planar picture.
- Texel density: one texel per map unit at the texture's logical size (SIZES), as the native BModels.
  Planar UVs project every face on its own plane with world-fixed axes, so coplanar neighbours carry one picture.
- Horns use the horn picture once along their length (ivory tip, dark root).
"""
import math
import os

import bpy
from mathutils import Vector

# Logical sizes (texture x2 PNG / 2), the importer's picture sizes. Kore's structure textures (lane T's names; the
# hull, hedge and sky-panel ones are lane P's requests of lane T, placeholders until T delivers them).
SIZES = {
    # Rime Alloy (t01) and Glasshouse (t02), lane T's wave-0 sets.
    'kr_rahull': (256, 256), 'kr_rawall': (256, 256), 'kr_ratrim': (256, 64), 'kr_rafloor': (256, 256),
    'kr_raglass': (256, 256), 'kr_ghrib': (256, 64), 'kr_ghpane': (256, 256), 'kr_ghtrim': (256, 64),
    # Requested of lane T by lane P (wave 0): deck hull wall, its rib and trim; hedges; the Fall's sky panel.
    'kr_hullpn': (512, 512), 'kr_hullms': (512, 512), 'kr_hullrb': (256, 512), 'kr_hulltr': (512, 128),
    'kr_hedgewl': (256, 256), 'kr_hedgetp': (256, 256), 'kr_hedgebr': (256, 256),
    'kr_skypn': (512, 512), 'kr_skybrk': (256, 256),
}

UP = Vector((0.0, 0.0, 1.0))


def V(p):
    return Vector((float(p[0]), float(p[1]), float(p[2])))


def newell(points):
    n = Vector((0.0, 0.0, 0.0))
    for i, p in enumerate(points):
        q = points[(i + 1) % len(points)]
        n.x += (p.y - q.y) * (p.z + q.z)
        n.y += (p.z - q.z) * (p.x + q.x)
        n.z += (p.x - q.x) * (p.y + q.y)
    return n


def planar_uv(points, normal, mat, origin=(0.0, 0.0, 0.0), shift=(0.0, 0.0)):
    w, h = SIZES.get(mat, (256, 256))
    n = normal.normalized()
    o = V(origin)
    if abs(n.z) > 0.94:
        uax, vax = Vector((1, 0, 0)), Vector((0, 1, 0))
    else:
        uax = Vector((-n.y, n.x, 0.0)).normalized()
        vax = n.cross(uax).normalized()
        if vax.z < 0:
            vax = -vax
    return [((p - o).dot(uax) / w + shift[0], (p - o).dot(vax) / h + shift[1]) for p in points]


class Part:
    """One mesh (one BModel in the game). Faces are lists of points with a material and UVs."""

    def __init__(self, name):
        self.name = name
        self.faces = []  # (points, mat, uvs)

    def face(self, pts, mat, out=None, uvs=None, origin=(0.0, 0.0, 0.0), shift=(0.0, 0.0)):
        points = [V(p) for p in pts]
        # Drop repeated corners (a degenerate corner makes a sliver), with their UVs: a UV left behind would shift
        # every later face's pictures by one corner (lane V-Q found it on the Hall of Sins' ledges).
        clean, kept_uvs = [], []
        for index, p in enumerate(points):
            if not clean or (p - clean[-1]).length > 0.5:
                clean.append(p)
                if uvs is not None:
                    kept_uvs.append(uvs[index])
        if uvs is not None:
            uvs = kept_uvs
        if len(clean) > 2 and (clean[0] - clean[-1]).length <= 0.5:
            clean.pop()
            if uvs is not None:
                uvs = uvs[:len(clean)]
        if len(clean) < 3:
            return
        n = newell(clean)
        if n.length < 1e-6:
            return
        if out is not None and n.dot(V(out)) < 0:
            clean.reverse()
            if uvs is not None:
                uvs = list(reversed(uvs))
            n = -n
        planar = uvs is None
        if len(clean) == 4 and not getattr(self, '_splitting', False):
            # A long thin quad: cut it across into strips no longer than ~6x their width, so its triangles are not
            # slivers (the importer joins the strips back into one face when their pictures run on).
            a, b, c, d = clean
            la, lb = ((b - a).length + (c - d).length) / 2, ((d - a).length + (c - b).length) / 2
            ratio = max(la, lb) / max(1e-6, min(la, lb))
            if ratio > 8 and min_corner(clean) < 5.0:
                k = int(math.ceil(ratio / 10))
                q = uvs
                if la < lb:  # make a->b the long side
                    a, b, c, d = b, c, d, a
                    q = None if uvs is None else [uvs[1], uvs[2], uvs[3], uvs[0]]
                self._splitting = True
                for i in range(k):
                    t0, t1 = i / k, (i + 1) / k
                    pa, pb = a.lerp(b, t0), a.lerp(b, t1)
                    pd, pc = d.lerp(c, t0), d.lerp(c, t1)
                    sub = None
                    if q is not None:
                        lerp = lambda u, v, t: (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)  # noqa: E731
                        sub = [lerp(q[0], q[1], t0), lerp(q[0], q[1], t1), lerp(q[3], q[2], t1), lerp(q[3], q[2], t0)]
                    self.face([pa, pb, pc, pd], mat, out=n, uvs=sub, origin=origin, shift=shift)
                self._splitting = False
                return
        if planar:
            uvs = planar_uv(clean, n, mat, origin, shift)
        self.faces.append((clean, mat, list(uvs), planar))

    def count(self):
        return len(self.faces)

    def build(self, collection=None):
        verts, polys, mats, uv_list = [], [], [], []
        names = []
        for pts, mat, uvs, _ in self.faces:
            assert len(uvs) == len(pts), (self.name, mat, len(pts), len(uvs))
            if mat not in names:
                names.append(mat)
            ids = []
            for p in pts:
                verts.append(tuple(p))
                ids.append(len(verts) - 1)
            polys.append(ids)
            mats.append(names.index(mat))
            uv_list.extend(uvs)
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(verts, [], polys)
        for m in names:
            mesh.materials.append(material(m))
        for poly, index in zip(mesh.polygons, mats):
            poly.material_index = index
        layer = mesh.uv_layers.new(name='UVMap')
        for i, loop in enumerate(mesh.loops):
            layer.data[i].uv = uv_list[loop.index]
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        (collection or bpy.context.scene.collection).objects.link(obj)
        return obj


def min_corner(quad):
    """The sharpest corner (degrees) of the quad's triangles on its shorter diagonal."""
    a, b, c, d = quad
    tris = [(a, b, c), (a, c, d)] if (a - c).length <= (b - d).length else [(a, b, d), (b, c, d)]
    least = 180.0
    for t in tris:
        for i in range(3):
            p, q, r = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
            u, v = q - p, r - p
            if u.length < 1e-6 or v.length < 1e-6:
                continue
            least = min(least, math.degrees(u.angle(v)))
    return least


def material(name):
    found = bpy.data.materials.get(name)
    return found if found is not None else bpy.data.materials.new(name)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def export(path, parts):
    reset()
    for part in parts:
        if part.count():
            part.build()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_apply=True)
    total = sum(p.count() for p in parts)
    print(f'wrote {path}: ' + ', '.join(f'{p.name} {p.count()}' for p in parts) + f' (polygons {total})')


# ---------------------------------------------------------------- shapes

def centroid(points):
    s = Vector((0.0, 0.0, 0.0))
    for p in points:
        s += V(p)
    return s / len(points)


def split_quad(part, a, b, c, d, mat, out, tol=0.002, **kw):
    """A quad, as one face when planar, else two triangles on the shorter diagonal."""
    a, b, c, d = V(a), V(b), V(c), V(d)
    n = newell([a, b, c, d])
    if n.length > 0:
        n.normalize()
        size = max((a - c).length, (b - d).length)
        off = abs((d - a).dot(n)) + abs((c - a).dot(n)) + abs((b - a).dot(n))
        if off <= tol * size:
            part.face([a, b, c, d], mat, out=out, **kw)
            return
    if (a - c).length <= (b - d).length:
        part.face([a, b, c], mat, out=out, **kw)
        part.face([a, c, d], mat, out=out, **kw)
    else:
        part.face([a, b, d], mat, out=out, **kw)
        part.face([b, c, d], mat, out=out, **kw)


def loft(part, rings, mats, cap_bottom=None, cap_top=None, closed=True, inward=False, axis_out=False):
    """Side faces between consecutive rings (same corner count). mats: one material or one per band.
    uvmode 'band' maps each band's quads with u along the ring (by length) and v up the band (by length)."""
    rings = [[V(p) for p in r] for r in rings]
    n = len(rings[0])
    for band in range(len(rings) - 1):
        r0, r1 = rings[band], rings[band + 1]
        mat = mats[band] if isinstance(mats, (list, tuple)) else mats
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            quad = [r0[i], r0[j], r1[j], r1[i]]
            # Rings counter-clockwise from above, bottom to top: this order faces out (a step out faces down).
            # axis_out: away from the rings' middle line instead (any ring order; not for coplanar rings).
            out = centroid(quad) - (centroid(r0) + centroid(r1)) / 2 if axis_out else newell(quad)
            if out.length < 1e-6:
                continue
            if inward:
                out = -out
            split_quad(part, *quad, mat, out)
    axis = centroid(rings[-1]) - centroid(rings[0])
    if cap_bottom:
        part.face(rings[0], cap_bottom, out=axis if inward else -axis)
    if cap_top:
        part.face(rings[-1], cap_top, out=-axis if inward else axis)


def ngon(cx, cy, z, r, sides, rot=0.0, rx=None, ry=None):
    rx = r if rx is None else rx
    ry = r if ry is None else ry
    return [(cx + rx * math.cos(rot + 2 * math.pi * i / sides), cy + ry * math.sin(rot + 2 * math.pi * i / sides), z)
            for i in range(sides)]


def prism(part, poly, z0, z1, side, top=None, bottom=None):
    """Upright prism over a convex polygon (counter-clockwise from above)."""
    loft(part, [[(x, y, z0) for x, y in poly], [(x, y, z1) for x, y in poly]], side, cap_bottom=bottom, cap_top=top)


def box(part, x0, y0, z0, x1, y1, z1, side, top=None, bottom=None):
    prism(part, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, side, top, bottom)


def frustum(part, cx, cy, z0, z1, r0, r1, sides, side, top=None, bottom=None, rot=None):
    rot = math.pi / sides if rot is None else rot
    loft(part, [ngon(cx, cy, z0, r0, sides, rot), ngon(cx, cy, z1, r1, sides, rot)], side,
         cap_bottom=bottom, cap_top=top)


def pyramid(part, base, apex, mat):
    """Faces from each base edge to the apex (base counter-clockwise from outside-below is not needed)."""
    base = [V(p) for p in base]
    c = centroid(base)
    ap = V(apex)
    for i in range(len(base)):
        a, b = base[i], base[(i + 1) % len(base)]
        mid = (a + b + ap) / 3
        part.face([a, b, ap], mat, out=mid - c)


def spire(part, cx, cy, z0, levels, sides, mat, tip, tipmat=None, rot=None):
    """Stacked frustums: levels = [(z, r), ...] from z0 up, ending in a point at `tip` height."""
    rot = math.pi / sides if rot is None else rot
    rings = [ngon(cx, cy, z, r, sides, rot) for z, r in levels]
    loft(part, rings, mat)
    pyramid(part, rings[-1], (cx, cy, tip), tipmat or mat)


def frame_along(points):
    """Unit tangents and a parallel-transported normal along a polyline."""
    pts = [V(p) for p in points]
    tangents = []
    for i in range(len(pts)):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        tangents.append((b - a).normalized())
    ref = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.9 else Vector((1, 0, 0))
    normal = (ref - tangents[0] * ref.dot(tangents[0])).normalized()
    normals = [normal]
    for i in range(1, len(pts)):
        t = tangents[i]
        n = normals[-1] - t * normals[-1].dot(t)
        normals.append(n.normalized())
    return pts, tangents, normals


def horn(part, spine, radii, sides=4, mat='kr_hullrb', tip=True, twist=0.0, flat=1.0, side_ref=None):
    """A tapered tube along `spine` (radii per spine point; the last point is the tip when tip=True).
    flat < 1 squashes the section along the transported normal (blade-like tusks).
    UV: the horn picture once along the length (v 0 at the root, 1 at the tip), u once around per face."""
    pts, tangents, normals = frame_along(spine)
    if side_ref is not None:
        # Orient the first section's normal toward side_ref (keeps blades flat the right way).
        ref = V(side_ref)
        t0 = tangents[0]
        n0 = (ref - t0 * ref.dot(t0))
        if n0.length > 1e-6:
            pts, tangents, normals = pts, tangents, [n0.normalized()]
            for i in range(1, len(pts)):
                t = tangents[i]
                n = normals[-1] - t * normals[-1].dot(t)
                normals.append(n.normalized())
    length = [0.0]
    for i in range(1, len(pts)):
        length.append(length[-1] + (pts[i] - pts[i - 1]).length)
    total = length[-1]
    last = len(pts) - 1 if tip else len(pts)
    rings = []
    for i in range(last):
        t, n = tangents[i], normals[i]
        b = t.cross(n).normalized()
        ring = []
        for k in range(sides):
            a = twist + 2 * math.pi * k / sides + math.pi / sides
            ring.append(pts[i] + n * (radii[i] * math.cos(a) * flat) + b * (radii[i] * math.sin(a)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        mid = (pts[i] + pts[i + 1]) / 2
        for k in range(sides):
            j = (k + 1) % sides
            quad = [r0[k], r0[j], r1[j], r1[k]]
            uvs = [(0.0, length[i] / total), (1.0, length[i] / total), (1.0, length[i + 1] / total),
                   (0.0, length[i + 1] / total)]
            out = centroid(quad) - mid
            a, b, c, d = quad
            # Triangulate (tapered curved bands are rarely planar); keep the UVs per corner.
            part.face([a, b, c], mat, out=out, uvs=[uvs[0], uvs[1], uvs[2]])
            part.face([a, c, d], mat, out=out, uvs=[uvs[0], uvs[2], uvs[3]])
    if tip:
        ap = pts[-1]
        r = rings[-1]
        v0 = length[len(rings) - 1] / total
        for k in range(sides):
            j = (k + 1) % sides
            out = (r[k] + r[j]) / 2 - pts[len(rings) - 1]
            part.face([r[k], r[j], ap], mat, out=out, uvs=[(0.0, v0), (1.0, v0), (0.5, 1.0)])
    else:
        part.face(rings[-1], mat, out=tangents[-1])
    # The root is left open: it stands in the ground or in a wall.


def arc(center, radius, a0, a1, steps, axis_u=(1, 0, 0), axis_v=(0, 0, 1), rv=None):
    """Points on an arc in the plane of axis_u/axis_v round center (angles in radians); rv for an ellipse."""
    c, u, v = V(center), V(axis_u), V(axis_v)
    rv = radius if rv is None else rv
    return [c + u * (radius * math.cos(a0 + (a1 - a0) * i / steps)) + v * (rv * math.sin(a0 + (a1 - a0) * i / steps))
            for i in range(steps + 1)]


def tusk(part, base, direction, length, r0, curl=(0, 0, 1), bend=0.5, segs=4, sides=4, mat='kr_hullrb', flat=1.0):
    """A curved horn from `base` growing along `direction`, bending toward `curl` (bend 0..1)."""
    b, d, c = V(base), V(direction).normalized(), V(curl).normalized()
    spine, radii = [], []
    for i in range(segs + 1):
        s = i / segs
        ang = bend * s * (math.pi / 2)
        dirn = (d * math.cos(ang) + c * math.sin(ang)).normalized()
        if i == 0:
            p = b
        else:
            p = spine[-1] + dirn * (length / segs)
        spine.append(p)
        radii.append(max(r0 * (1.0 - s) ** 0.85, r0 * 0.12))
    horn(part, spine, radii, sides=sides, mat=mat, flat=flat)


# Lane ST (2026-11-27): the material of the invisible walking ramps over stairs (each landmark's structure maps it to
# an invisible face, landmarks.py RAMP_TEXTURES).
RAMP = 'kr_stairramp'


def stair_ramp(part, x0, x1, y_start, z_start, y_end, z_end):
    """An invisible ramp (material RAMP) across x0..x1 from (y_start, z_start) up to (y_end, z_end), facing up.

    Outdoors the party's sweep can meet a riser's top edge as a wall, whatever its height (lanes/ST.md), so it walks
    up a flight on this slope: lay it a few units over every nosing but the last, from under the ground at the foot
    to the last nosing (its top edge meets the top floor's front edge)."""
    part.face([(x0, y_start, z_start), (x1, y_start, z_start), (x1, y_end, z_end), (x0, y_end, z_end)], RAMP,
              out=(0, -(z_end - z_start) * (1 if y_end > y_start else -1), abs(y_end - y_start)))


def stairs(part, x0, x1, y_front, depth, z0, rise, steps, top_mat, side_mat, face_mat=None, direction=1):
    """A straight flight going up toward +y (direction 1) or -y (-1): each step a block."""
    face_mat = face_mat or side_mat
    for i in range(steps):
        ya = y_front + direction * depth * i
        yb = ya + direction * depth
        za = z0 + rise * i
        zb = za + rise
        lo, hi = min(ya, yb), max(ya, yb)
        # Front riser, tread, two sides. Each step block runs back to the top of the flight.
        back = y_front + direction * depth * steps
        lo2, hi2 = min(ya, back), max(ya, back)
        part.face([(x0, ya, za), (x1, ya, za), (x1, ya, zb), (x0, ya, zb)], face_mat, out=(0, -direction, 0))
        part.face([(x0, lo2, zb), (x1, lo2, zb), (x1, hi2, zb), (x0, hi2, zb)] if i == steps - 1 else
                  [(x0, lo, zb), (x1, lo, zb), (x1, hi, zb), (x0, hi, zb)], top_mat, out=(0, 0, 1))
        for x, sx in ((x0, -1), (x1, 1)):
            part.face([(x, lo2, za), (x, hi2, za), (x, hi2, zb), (x, lo2, zb)], side_mat, out=(sx, 0, 0))


def door_face(part, cx, y, z0, width, height, mat='kr_rahatch', facing=-1):
    """A picture door on the plane y, facing -y (facing=-1) or +y: the picture fills the face once."""
    x0, x1 = cx - width / 2, cx + width / 2
    if facing < 0:
        pts = [(x0, y, z0), (x1, y, z0), (x1, y, z0 + height), (x0, y, z0 + height)]
    else:
        pts = [(x1, y, z0), (x0, y, z0), (x0, y, z0 + height), (x1, y, z0 + height)]
    part.face(pts, mat, out=(0, facing, 0), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


def plate_ring(part, cx, cy, z, r, h, n, mat, lean=0.35, rot=0.0):
    """A ring of triangular chitin plates leaning out (a crown or skirt): each plate a thin pyramid."""
    for i in range(n):
        a = rot + 2 * math.pi * i / n
        w = math.pi / n * 0.8
        p0 = (cx + r * math.cos(a - w), cy + r * math.sin(a - w), z)
        p1 = (cx + r * math.cos(a + w), cy + r * math.sin(a + w), z)
        pin = (cx + (r - 40) * math.cos(a), cy + (r - 40) * math.sin(a), z)
        apex = (cx + (r + h * lean) * math.cos(a), cy + (r + h * lean) * math.sin(a), z + h)
        pyramid(part, [p0, p1, pin], apex, mat)


def transform(part, fn, start=0, replan=True):
    """Apply fn(Vector)->Vector to every point of the faces added since `start`; planar pictures are projected
    again in place (explicit UVs kept)."""
    for i in range(start, len(part.faces)):
        pts, mat, uvs, planar = part.faces[i]
        moved = [fn(p) for p in pts]
        if planar and replan:
            uvs = planar_uv(moved, newell(moved), mat)
        part.faces[i] = (moved, mat, uvs, planar)


def rotz(angle, cx=0.0, cy=0.0):
    ca, sa = math.cos(angle), math.sin(angle)

    def fn(p):
        x, y = p.x - cx, p.y - cy
        return Vector((cx + x * ca - y * sa, cy + x * sa + y * ca, p.z))
    return fn


def mirror_x(part, start=0, x=0.0):
    """Add mirrored copies (about the plane X=x) of the faces added since `start`."""
    end = len(part.faces)
    for i in range(start, end):
        pts, mat, uvs, planar = part.faces[i]
        m = [Vector((2 * x - p.x, p.y, p.z)) for p in reversed(pts)]
        part.faces.append((m, mat, planar_uv(m, newell(m), mat) if planar else list(reversed(uvs)), planar))


def affine_uv(points, origin, uax, vax, uscale, vscale, ushift=0.0, vshift=0.0):
    o, u, v = V(origin), V(uax), V(vax)
    return [((p - o).dot(u) / uscale + ushift, (p - o).dot(v) / vscale + vshift) for p in points]


def rib(part, spine, thick, width, normal, mat='kr_hullrb', cap=True):
    """A rib or tusk bent in one plane (the plane's normal `normal`): sections perpendicular to the spine,
    `thick[i]` across in the plane, `width[i]` along the normal. Outer and inner strips are planar trapezoids
    (one face per segment); the two sides split into triangles. Thickness and width 0 at the end make a point.
    The horn picture runs once along the length (v 0 at the root, 1 at the end)."""
    pts = [V(p) for p in spine]
    N = V(normal).normalized()
    tang = []
    for i in range(len(pts)):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        t = b - a
        t = t - N * t.dot(N)
        tang.append(t.normalized())
    length = [0.0]
    for i in range(1, len(pts)):
        length.append(length[-1] + (pts[i] - pts[i - 1]).length)
    L = length[-1]
    W = max(width)
    T = max(thick)
    inner, outer = [], []
    for i, p in enumerate(pts):
        m = N.cross(tang[i]).normalized()  # in-plane, perpendicular to the spine
        inner.append(p - m * thick[i] / 2)
        outer.append(p + m * thick[i] / 2)

    def corners(edge, i, s):
        return edge[i] + N * (s * width[i] / 2)

    for i in range(len(pts) - 1):
        seg = (pts[i + 1] - pts[i]).normalized()
        for edge, sign in ((outer, 1), (inner, -1)):
            m = N.cross(tang[i]).normalized() * sign
            quad = [corners(edge, i, -1), corners(edge, i, 1), corners(edge, i + 1, 1), corners(edge, i + 1, -1)]
            uvs = affine_uv(quad, edge[i], N, seg, W, L, 0.5, length[i] / L)
            # A trapezoid's corners lie in one plane; give it one affine picture.
            part.face(quad, mat, out=m + seg * 0.0, uvs=uvs)
        for s in (-1, 1):
            a, b = corners(inner, i, s), corners(outer, i, s)
            c, d = corners(outer, i + 1, s), corners(inner, i + 1, s)
            va, vb = length[i] / L, length[i + 1] / L
            out = N * s
            part.face([a, b, c], mat, out=out, uvs=[(0.0, va), (1.0, va), (1.0, vb)])
            part.face([a, c, d], mat, out=out, uvs=[(0.0, va), (1.0, vb), (0.0, vb)])
    if cap:
        for i, sign in ((0, -1), (len(pts) - 1, 1)):
            q = [corners(inner, i, -1), corners(inner, i, 1), corners(outer, i, 1), corners(outer, i, -1)]
            part.face(q, mat, out=tang[i] * sign)


def curve(p0, p1, p2, steps):
    """Quadratic Bezier points from p0 to p2 pulled toward p1."""
    a, b, c = V(p0), V(p1), V(p2)
    return [a * (1 - t) ** 2 + b * 2 * (1 - t) * t + c * t * t for t in (i / steps for i in range(steps + 1))]


def taper(n, start, end=0.0, power=1.0):
    return [start + (end - start) * (i / (n - 1)) ** power for i in range(n)]


def tusk2(part, base, mid, tip, r0, steps=4, mat='kr_hullrb', flat=0.8, end=0.0):
    """A tusk on a quadratic curve in one plane, thickness and width tapering to a point."""
    pts = curve(base, mid, tip, steps)
    a, b, c = V(base), V(mid), V(tip)
    n = (b - a).cross(c - a)
    if n.length < 1e-6:
        n = (c - a).cross(Vector((0, 0, 1)))
        if n.length < 1e-6:
            n = Vector((1, 0, 0))
    th = taper(len(pts), 2 * r0, end, 0.9)
    wd = taper(len(pts), 2 * r0 * flat, end * flat, 0.9)
    rib(part, pts, th, wd, n.normalized(), mat=mat)


def blob(part, cx, cy, z0, rx, ry, h, mat, sides=8, rings=3, seed=0, jitter=0.12, rot=0.0, top=None):
    """A low dome (ellipsoid cap) with a little irregularity: rings of `sides` corners, a top cap face."""
    import random
    rnd = random.Random(seed)
    rs = []
    for k in range(rings):
        t = k / rings
        ang = t * math.pi / 2
        z = z0 + h * math.sin(ang)
        f = math.cos(ang)
        ring = []
        for i in range(sides):
            a = rot + 2 * math.pi * i / sides
            j = 1.0 + (rnd.uniform(-jitter, jitter) if k > 0 else 0.0)
            ring.append((cx + rx * f * j * math.cos(a), cy + ry * f * j * math.sin(a), z))
        rs.append(ring)
    loft(part, rs, mat)
    capz = z0 + h
    f = math.cos(math.pi / 2 * rings / (rings + 0.6))
    cap = [(cx + rx * 0.28 * math.cos(rot + 2 * math.pi * i / sides), cy + ry * 0.28 * math.sin(rot + 2 * math.pi * i / sides),
            capz) for i in range(sides)]
    loft(part, [rs[-1], cap], mat)
    part.face(cap, top or mat, out=(0, 0, 1))
    return rs


def arch_points(cx, z0, half, spring, apex, steps=4, pointed=True):
    """The outline of an arched opening in the XZ plane from the left foot round to the right foot:
    straight jambs to `spring`, then a pointed (two arcs) or round head to `apex`."""
    pts = [(cx - half, z0)]
    rise = apex - spring
    for i in range(steps + 1):
        t = i / steps
        if pointed:
            # Left arc: from (cx-half, spring) to (cx, apex), bulging out.
            ang = t * math.pi / 2
            x = cx - half * math.cos(ang)
            z = spring + rise * math.sin(0.8 * ang) / math.sin(0.4 * math.pi)
        else:
            ang = math.pi - t * math.pi / 2
            x = cx + half * math.cos(ang)
            z = spring + rise * math.sin(ang)
        pts.append((x, z))
    right = [(2 * cx - x, z) for x, z in reversed(pts[:-1])]
    return pts + right


def wall_with_opening(part, x0, x1, y, z0, z1, opening, mat, facing=-1, soffit_mat=None, depth=None):
    """A wall face on the plane y between x0..x1, z0..z1 with an opening (a list of (x, z) from the left foot round
    to the right foot), as convex pieces: the parts left and right of the opening and one quad per opening edge to
    the top. With `depth`, also the opening's reveal (soffit and jambs) back to y + facing*-depth."""
    left_x = opening[0][0]
    right_x = opening[-1][0]
    out = (0, facing, 0)
    part.face([(x0, y, z0), (left_x, y, z0), (left_x, y, z1), (x0, y, z1)], mat, out=out)
    part.face([(right_x, y, z0), (x1, y, z0), (x1, y, z1), (right_x, y, z1)], mat, out=out)
    for (xa, za), (xb, zb) in zip(opening[:-1], opening[1:]):
        if abs(xa - xb) < 0.5:
            continue
        part.face([(xa, y, za), (xb, y, zb), (xb, y, z1), (xa, y, z1)], mat, out=out)
    if depth:
        yb = y - facing * depth
        for (xa, za), (xb, zb) in zip(opening[:-1], opening[1:]):
            mx, mz = (xa + xb) / 2, (za + zb) / 2
            cx = (left_x + right_x) / 2
            # Reveal faces look into the opening.
            nx, nz = -(zb - za), (xb - xa)
            if nx * (cx - mx) + nz * (z0 + 1 - mz) < 0 and abs(xb - xa) > 0.5:
                nx, nz = -nx, -nz
            if abs(xb - xa) < 0.5:
                nx, nz = (1.0 if xa < cx else -1.0), 0.0
            part.face([(xa, y, za), (xb, y, zb), (xb, yb, zb), (xa, yb, za)], soffit_mat or mat, out=(nx, 0, nz))


def portal(part, cx, y_front, z0, outer, inner, depth, frame='kr_rawall', reveal='kr_ratrim', back='kr_rawall',
           door=None, door_mat='kr_rahatch', door_size=(256, 256), door_uvs=None, side=None, funnel=0.0):
    """An arched portal standing along -Y: the front frame between an outer and an inner arch outline (each
    from arch_points with the same `steps`), the frame's outer sides back to y_front + depth, the reveal, and the
    back wall at y_front + depth with the door picture (`door`: the Part that holds the door face) in front of it.
    Returns the back plane's y."""
    yb = y_front + depth
    o = [(x, z) for x, z in outer]
    n = len(o)
    i = [(x, z) for x, z in inner]
    assert len(i) == n
    yi = y_front + funnel   # `funnel`: the inner outline set back, so the frame slopes into the opening
    for k in range(n - 1):
        q = [(o[k][0], y_front, o[k][1]), (o[k + 1][0], y_front, o[k + 1][1]),
             (i[k + 1][0], yi, i[k + 1][1]), (i[k][0], yi, i[k][1])]
        split_quad(part, *q, frame, (0, -1, 0))

    def sides(outline, mat, sign, y0=y_front):
        for k in range(n - 1):
            (xa, za), (xb, zb) = outline[k], outline[k + 1]
            if abs(xa - xb) < 0.5 and abs(za - zb) < 0.5:
                continue
            mx, mz = (xa + xb) / 2, (za + zb) / 2
            nx, nz = (zb - za), -(xb - xa)
            # Outward = away from the arch's middle at the floor.
            if nx * (mx - cx) + nz * (mz - z0 - 1) < 0:
                nx, nz = -nx, -nz
            part.face([(xa, y0, za), (xb, y0, zb), (xb, yb, zb), (xa, yb, za)], mat,
                      out=(sign * nx, 0, sign * nz))

    sides(o, side or frame, 1)
    sides(i, reveal, -1, yi)
    if back:
        part.face([(x, yb, z) for x, z in i], back, out=(0, -1, 0))
    if door is not None:
        w, h = door_size
        y = yb - 4
        door.face([(cx - w / 2, y, z0), (cx + w / 2, y, z0), (cx + w / 2, y, z0 + h), (cx - w / 2, y, z0 + h)],
                  door_mat, out=(0, -1, 0), uvs=door_uvs or [(0, 0), (1, 0), (1, 1), (0, 1)])
    return yb


def teeth_round(part, outline, cx, zc, y, size=60, length=140, every=1, mat='kr_hullrb', skip_ends=1):
    """Teeth on a front plane y pointing from an arch outline toward (cx, zc)."""
    pts = outline[skip_ends:len(outline) - skip_ends]
    for k, (x, z) in enumerate(pts):
        if k % every:
            continue
        dx, dz = cx - x, zc - z
        d = math.hypot(dx, dz) or 1.0
        dx, dz = dx / d, dz / d
        base = [(x - dz * size, y, z + dx * size), (x + dz * size, y, z - dx * size), (x, y - size, z)]
        pyramid(part, base, (x + dx * length, y - size * 0.4, z + dz * length), mat)


def restyle(part, start, end, choose):
    """Give faces start..end a new material by `choose(normal) -> material or None` (None keeps it); planar
    pictures are projected again for the new texture's size."""
    for i in range(start, end):
        pts, mat, uvs, planar = part.faces[i]
        n = newell(pts).normalized()
        new = choose(n)
        if new and new != mat:
            part.faces[i] = (pts, new, planar_uv(pts, newell(pts), new) if planar else uvs, planar)


def unjoin_halves(part, start, end, axis=0, at=0.0, shift=(0.37, 0.19)):
    """Studio joins coplanar faces of one texture whose pictures run on into one face, and splits that face again
    when it is concave: round a pointed arch's apex (a portal's frame, the wall over it) the split left 0-degree
    slivers it refuses (stint 4, the comb spire's door). Faces start..end whose middle lies past `at` on `axis` get
    their planar picture shifted, so the two halves never join (each half is convex on its own)."""
    for i in range(start, end):
        pts, mat, uvs, planar = part.faces[i]
        if planar and centroid(pts)[axis] > at + 0.5:
            part.faces[i] = (pts, mat, planar_uv(pts, newell(pts), mat, shift=shift), planar)
