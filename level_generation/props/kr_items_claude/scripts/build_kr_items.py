"""Blender geometry for Kore's procedural ground items (designs.json `geometry: procedural`): work/procedural/<icon>.glb.

Each item is a few closed parts (ellipsoid bodies deformed into an acorn, a winged key, a wrinkled pit, a coiled pod,
four lobes; filigree rings and clasp bands; studs; lofted blades), modelled lying on the ground the way it rests, Z up,
the front of the icon toward -Y. Units are arbitrary: codex_texture.py prep centres and grounds the mesh and the
binding's `length` sets its world size. The paint is the GI route's (guides, Codex paint and mask, bake), not here.
Usage: blender --background --factory-startup --python build_kr_items.py -- [icon ...]   (no icons: all)"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'work', 'procedural')
DESIGNS = json.load(open(os.path.join(HERE, 'designs.json')))
PARTS = []


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PARTS.clear()


def finish(bm, name='part'):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    PARTS.append(ob)
    return ob


def ellipsoid(centre, radii, segments=24, rings=14, shape=None, rotation=None):
    """A UV sphere scaled to radii; shape(u, v, w) -> radial factor on the unit sphere point (u along x)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=1.0)
    for vert in bm.verts:
        u, v, w = vert.co
        factor = shape(u, v, w) if shape else 1.0
        vert.co = Vector((u * radii[0] * factor[0] if isinstance(factor, tuple) else u * radii[0] * factor,
                          v * radii[1] * (factor[1] if isinstance(factor, tuple) else factor),
                          w * radii[2] * (factor[2] if isinstance(factor, tuple) else factor)))
    if rotation:
        bmesh.ops.transform(bm, matrix=rotation, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(centre), verts=bm.verts)
    return finish(bm, 'ellipsoid')


def ring(centre, axis, radii, minor, segments=36, sides=8, tilt=None, minor_z=None):
    """A torus (ring) round `axis` ('x', 'y', 'z'), elliptical major radii in the plane: (x, y) round z, (y, z)
    round x, (x, z) round y; round tube `minor`."""
    bm = bmesh.new()
    if axis == 'x':   # the quarter turn about y takes the first radius to z
        radii = (radii[1], radii[0])
    rows = []
    mz = minor if minor_z is None else minor_z
    for i in range(segments):
        a = 2 * math.pi * i / segments
        cx, cy = radii[0] * math.cos(a), radii[1] * math.sin(a)
        # outward normal of the ellipse at a
        nx, ny = math.cos(a) / radii[0], math.sin(a) / radii[1]
        n = math.hypot(nx, ny)
        nx, ny = nx / n, ny / n
        row = []
        for j in range(sides):
            b = 2 * math.pi * j / sides
            r, h = minor * math.cos(b), mz * math.sin(b)
            row.append(bm.verts.new((cx + nx * r, cy + ny * r, h)))
        rows.append(row)
    for i in range(segments):
        for j in range(sides):
            a, b = rows[i], rows[(i + 1) % segments]
            bm.faces.new((a[j], b[j], b[(j + 1) % sides], a[(j + 1) % sides]))
    rot = {'z': Matrix.Identity(3), 'x': Matrix.Rotation(math.pi / 2, 3, 'Y'),
           'y': Matrix.Rotation(math.pi / 2, 3, 'X')}[axis].to_4x4()
    if tilt:
        rot = tilt @ rot
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(centre), verts=bm.verts)
    return finish(bm, 'ring')


def cylinder(centre, axis, radius, depth, segments=24, radius_b=None, ry=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments, radius1=radius,
                          radius2=radius if radius_b is None else radius_b, depth=depth)
    if ry is not None:
        for v in bm.verts:
            v.co.y *= ry / radius
    rot = {'z': Matrix.Identity(4), 'x': Matrix.Rotation(math.pi / 2, 4, 'Y'),
           'y': Matrix.Rotation(math.pi / 2, 4, 'X')}[axis]
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(centre), verts=bm.verts)
    return finish(bm, 'cylinder')


def box(centre, size, rotation=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if rotation:
        bmesh.ops.transform(bm, matrix=rotation, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(centre), verts=bm.verts)
    return finish(bm, 'box')


def stud(centre, r=0.035):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    bmesh.ops.translate(bm, vec=Vector(centre), verts=bm.verts)
    return finish(bm, 'stud')


def loft(sections, cap_start=True, cap_end=True, tip_start=None, tip_end=None):
    """Closed loft through equal-length rings of points; optional tip points close an end to a point."""
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in s] for s in sections]
    n = len(sections[0])
    for a, b in zip(rows, rows[1:]):
        for j in range(n):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    for row, tip, cap in ((rows[0], tip_start, cap_start), (rows[-1], tip_end, cap_end)):
        if tip is not None:
            t = bm.verts.new(tip)
            for j in range(n):
                bm.faces.new((row[j], row[(j + 1) % n], t))
        elif cap:
            bm.faces.new(row)
    return finish(bm, 'loft')


def leaf(centre, length, width, angle, lift=0.0, thick=0.012):
    rot = (Matrix.Rotation(angle, 4, 'Z') @ Matrix.Rotation(-lift, 4, 'Y'))
    return ellipsoid(centre, (length / 2, width / 2, thick), 12, 6, rotation=rot)


def band_studs(centre_x, ry, rz, angles, r=0.035):
    for a in angles:
        stud((centre_x, ry * math.cos(math.radians(a)), rz * math.sin(math.radians(a))), r)


# ---------------------------------------------------------------- seeds (lying on their side, long axis along x)
def seed_ironwood():
    ellipsoid((-0.06, 0, 0), (0.42, 0.34, 0.32))
    ellipsoid((0.27, 0, 0), (0.2, 0.37, 0.35), shape=lambda u, v, w: 1.0 + 0.03 * math.sin(14 * math.atan2(w, v)))
    cylinder((0.5, 0, 0.02), 'x', 0.05, 0.14, 10, radius_b=0.03)
    ring((-0.02, 0, 0), 'x', (0.348, 0.328), 0.026)
    band_studs(-0.02, 0.36, 0.34, (90, 35, 145))
    leaf((-0.12, -0.18, 0.3), 0.18, 0.07, 0.6, 0.3)


def seed_skyseed():
    ellipsoid((-0.18, 0, 0), (0.32, 0.22, 0.2))
    for side in (-1, 1):
        rot = Matrix.Rotation(side * math.radians(24), 4, 'Z') @ Matrix.Rotation(math.radians(-8), 4, 'Y')
        ellipsoid((0.36, side * 0.2, 0.06), (0.44, 0.14, 0.018), 16, 8, rotation=rot,
                  shape=lambda u, v, w: 1.0 - 0.25 * max(0.0, -u))
    ring((0.1, 0, 0), 'x', (0.13, 0.12), 0.035)
    ring((-0.46, 0, 0), 'x', (0.08, 0.075), 0.02, 24, 6)
    band_studs(0.1, 0.16, 0.15, (90, 0, 180))


def seed_pearl():
    ellipsoid((0, 0, 0), (0.5, 0.36, 0.32))
    tilt = Matrix.Rotation(math.radians(28), 4, 'Z')
    ring((0, 0, 0), 'x', (0.345, 0.315), 0.022, tilt=tilt)
    for a in (90, 30, 150):
        p = Vector((0, 0.36 * math.cos(math.radians(a)), 0.33 * math.sin(math.radians(a))))
        stud(tilt.to_3x3() @ p, 0.032)
    leaf((0.2, -0.1, 0.28), 0.16, 0.06, -0.4, 0.2)


def seed_stonefruit():
    def furrows(u, v, w):
        a = math.atan2(w, v)
        return 1.0 + 0.055 * math.sin(7 * a + 5 * u) + 0.03 * math.sin(13 * a - 9 * u)
    ellipsoid((0, 0, 0), (0.5, 0.4, 0.36), 32, 20, shape=furrows)
    tilt = Matrix.Rotation(math.radians(-22), 4, 'Z')
    ring((0.05, 0, 0), 'x', (0.41, 0.37), 0.024, tilt=tilt)
    for a in (90, 25, 155):
        p = Vector((0.05, 0.42 * math.cos(math.radians(a)), 0.38 * math.sin(math.radians(a))))
        stud(tilt.to_3x3() @ p, 0.034)


def seed_aimgrain():
    def almond(u, v, w):
        t = max(0.06, 1.0 - 0.85 * max(0.0, u) ** 1.3)
        return (1.0, t, t)
    ellipsoid((0, 0, 0), (0.5, 0.3, 0.27), 16, 12, shape=almond)
    ring((-0.3, 0, 0), 'x', (0.245, 0.22), 0.026)
    band_studs(-0.3, 0.26, 0.235, (90, 30, 150))


def seed_quickpod():
    def coil(u, v, w):
        a = math.atan2(w, v)
        return 1.0 + 0.07 * math.cos(2 * a - 9 * u)
    ellipsoid((0, 0, 0), (0.5, 0.36, 0.34), 32, 18, shape=coil)
    ring((-0.28, 0, 0), 'x', (0.3, 0.285), 0.025)
    ring((0.2, 0, 0), 'x', (0.33, 0.315), 0.022)
    band_studs(-0.28, 0.315, 0.3, (90, 35))
    leaf((0.3, 0.05, 0.33), 0.2, 0.075, 0.3, 0.15)
    leaf((0.36, -0.08, 0.3), 0.16, 0.06, -0.5, 0.1)


def seed_clover():
    for sx in (-1, 1):
        for sy in (-1, 1):
            ellipsoid((sx * 0.22, sy * 0.22, 0), (0.3, 0.3, 0.19), 20, 12)
    ring((0, 0, 0.0), 'y', (0.42, 0.13), 0.026)
    ring((0, 0, 0.0), 'x', (0.42, 0.13), 0.026)
    stud((0, 0, 0.15), 0.06)
    leaf((0.42, 0.42, 0.06), 0.18, 0.07, math.radians(45), 0.1)


# ---------------------------------------------------------------- type seeds (a seed in a brass clasp)
def plate(centre, w=0.24, d=0.13, t=0.028, tilt=0.0):
    box(centre, (w, d, t), Matrix.Rotation(tilt, 4, 'X'))


def typeseed_mantis():
    ellipsoid((0, 0, 0.0), (0.46, 0.33, 0.11), 12, 8)
    ring((0, 0, 0.0), 'z', (0.49, 0.36), 0.06, 40, 8)
    box((0, -0.43, 0.03), (0.34, 0.035, 0.11), Matrix.Rotation(math.radians(-25), 4, 'X'))
    for a in (40, 140, 220, 320):
        stud((0.5 * math.cos(math.radians(a)), 0.37 * math.sin(math.radians(a)), 0.05), 0.04)


def typeseed_queen():
    ellipsoid((0.08, 0, 0), (0.42, 0.25, 0.23), shape=lambda u, v, w: max(0.1, 1.0 - 0.45 * max(0.0, u) ** 1.8))
    cylinder((-0.2, 0, 0), 'x', 0.27, 0.24, 28)
    plate((-0.2, 0, 0.275))
    band_studs(-0.2, 0.28, 0.28, (30, 150, 270))
    leaf((-0.38, 0.16, 0.12), 0.16, 0.08, 2.6, -0.2)
    leaf((-0.38, -0.16, 0.12), 0.16, 0.08, -2.6, -0.2)


def typeseed_hydra():
    def ridges(u, v, w):
        a = math.atan2(w, v)
        return max(0.08, (1.0 + 0.08 * math.cos(7 * a)) * (1.0 - 0.5 * max(0.0, u) ** 1.7))
    ellipsoid((0.08, 0, 0), (0.44, 0.3, 0.28), 28, 16, shape=ridges)
    cylinder((-0.24, 0, 0), 'x', 0.3, 0.24, 28)
    plate((-0.24, 0, 0.305))
    band_studs(-0.24, 0.31, 0.31, (30, 150, 270))


def typeseed_phoenix():
    ellipsoid((0.06, -0.13, 0), (0.38, 0.22, 0.2), shape=lambda u, v, w: max(0.1, 1.0 - 0.5 * max(0.0, u) ** 1.6))
    ellipsoid((0.02, 0.2, -0.03), (0.28, 0.16, 0.15), shape=lambda u, v, w: max(0.1, 1.0 - 0.45 * max(0.0, u) ** 1.6))
    cylinder((-0.26, 0.02, -0.01), 'x', 0.22, 0.2, 28, ry=0.4)
    plate((-0.26, 0.02, 0.2), 0.18, 0.11)
    for k, a in enumerate((140, 170, 200, 220)):
        leaf((-0.4 + 0.03 * k, 0.25 * math.sin(math.radians(a - 180)) * 2, 0.08), 0.22, 0.1, math.radians(a), 0.15)


def typeseed_bull():
    ellipsoid((0.1, 0, 0), (0.42, 0.24, 0.24), shape=lambda u, v, w: max(0.06, 1.0 - 0.75 * max(0.0, u) ** 1.4))
    cylinder((-0.2, 0, 0), 'x', 0.27, 0.34, 28)
    ring((-0.37, 0, 0), 'x', (0.29, 0.29), 0.03)
    plate((-0.2, 0, 0.275), 0.26, 0.15)
    band_studs(-0.06, 0.28, 0.28, (30, 150))


# ---------------------------------------------------------------- relics and the graft
def blade_petal(angle, r0, r1, w0, t=0.035):
    sections, n = [], 10
    ca, sa = math.cos(angle), math.sin(angle)
    for k in range(n + 1):
        s = k / n
        r = r0 + (r1 - r0) * s
        w = max(0.004, w0 * math.sin(math.pi * (0.2 + 0.8 * s)) ** 0.8 * (1 - s) ** 0.35)
        th = t * (1 - 0.7 * s) / 2
        pts = [(r, -w / 2, 0.004), (r, 0, th), (r, w / 2, 0.004), (r, w / 2, -0.004), (r, 0, -th), (r, -w / 2, -0.004)]
        sections.append([(x * ca - y * sa, x * sa + y * ca, z) for x, y, z in pts])
    tip = (r1 * ca, r1 * sa, 0.0)
    loft(sections[:-1], tip_end=tip)


def relic_hatch_seal():
    cylinder((0, 0, 0), 'z', 0.22, 0.07, 32, ry=0.25)
    ellipsoid((0, 0, 0.04), (0.12, 0.165, 0.06), 20, 10)
    ring((0, 0, 0.04), 'z', (0.135, 0.18), 0.026, 32, 8)
    for k in range(8):
        a = math.pi / 2 + k * math.pi / 4
        long_ = k % 2 == 0
        r1 = (0.62 if k % 4 == 0 else 0.46) if long_ else 0.36
        blade_petal(a, 0.16, r1, 0.16 if long_ else 0.11)
    for k in range(8):
        a = math.pi / 2 + math.pi / 8 + k * math.pi / 4
        stud((0.24 * math.cos(a), 0.27 * math.sin(a), 0.03), 0.03)


def graft_mycelial_net():
    ellipsoid((0, 0, 0.0), (0.46, 0.34, 0.05), 28, 8)
    ring((0, 0, 0.0), 'z', (0.48, 0.36), 0.07, 44, 8, minor_z=0.06)
    for a in (20, 80, 140, 200, 260, 320):
        stud((0.49 * math.cos(math.radians(a)), 0.37 * math.sin(math.radians(a)), 0.055), 0.035)
    for k, x in enumerate((-0.12, 0.0, 0.11)):
        cylinder((x, -0.43, 0.06), 'z', 0.012, 0.05, 8)
        ellipsoid((x, -0.43, 0.09), (0.035, 0.035, 0.018), 12, 6)


def relic_petal():
    sections = []
    n = 16
    for k in range(n):
        s = k / n
        x = 0.62 * s
        w = 0.085 * (1 - s) ** 0.7 * (0.8 + 0.2 * math.sin(math.pi * s))
        t = 0.024 * (1 - 0.6 * s)
        sections.append([(x, -w / 2, 0.003), (x, 0, t / 2), (x, w / 2, 0.003), (x, w / 2, -0.003), (x, 0, -t / 2),
                         (x, -w / 2, -0.003)])
    loft(sections, tip_end=(0.64, 0, 0))
    cylinder((-0.005, 0, 0), 'x', 0.05, 0.03, 16)
    for side in (-1, 1):
        rot = Matrix.Rotation(side * math.radians(55), 4, 'Z')
        ellipsoid((-0.01, side * 0.07, 0.0), (0.06, 0.028, 0.014), 12, 6, rotation=rot)
    cylinder((-0.12, 0, 0), 'x', 0.022, 0.2, 10)
    ellipsoid((-0.25, 0, 0), (0.05, 0.035, 0.035), 12, 8, shape=lambda u, v, w: max(0.15, 1.0 - 0.6 * max(0.0, -u) ** 1.5))


def livery_vine_girdle():
    rows_out, rows_in = [], []
    n, rx, ry, h, th = 48, 0.5, 0.36, 0.14, 0.03
    sections = []
    for i in range(n):
        a = 2 * math.pi * i / n
        cx, cy = rx * math.cos(a), ry * math.sin(a)
        nx, ny = math.cos(a) / rx, math.sin(a) / ry
        m = math.hypot(nx, ny)
        nx, ny = nx / m, ny / m
        sections.append([(cx - nx * th / 2, cy - ny * th / 2, 0), (cx + nx * th / 2, cy + ny * th / 2, 0),
                         (cx + nx * th / 2, cy + ny * th / 2, h), (cx - nx * th / 2, cy - ny * th / 2, h)])
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in s] for s in sections]
    for i in range(n):
        a, b = rows[i], rows[(i + 1) % n]
        for j in range(4):
            bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
    finish(bm, 'band')
    for z in (0.012, h - 0.012):
        ring((0, 0, z), 'z', (rx + 0.018, ry + 0.018), 0.014, 48, 6)
    star = []
    for k in range(8):
        a = math.pi / 2 + k * math.pi / 4
        r = 0.14 if k % 2 == 0 else 0.06
        star.append((r * math.cos(a), r * math.sin(a)))
    bm = bmesh.new()
    front = [bm.verts.new((x, -ry - 0.03, h / 2 + y)) for x, y in star]
    back = [bm.verts.new((x, -ry - 0.005, h / 2 + y)) for x, y in star]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for k in range(8):
        bm.faces.new((front[k], back[k], back[(k + 1) % 8], front[(k + 1) % 8]))
    finish(bm, 'buckle')
    stud((0, -ry - 0.045, h / 2), 0.035)
    for a in (150, 210, 330, 30):
        stud((rx * math.cos(math.radians(a)) * 1.04, ry * math.sin(math.radians(a)) * 1.04, h / 2), 0.022)


BUILDERS = {
    'kr_seed_ironwood': seed_ironwood, 'kr_seed_skyseed': seed_skyseed, 'kr_seed_pearl': seed_pearl,
    'kr_seed_stonefruit': seed_stonefruit, 'kr_seed_aimgrain': seed_aimgrain, 'kr_seed_quickpod': seed_quickpod,
    'kr_seed_clover': seed_clover, 'kr_typeseed_mantis': typeseed_mantis, 'kr_typeseed_queen': typeseed_queen,
    'kr_typeseed_hydra': typeseed_hydra, 'kr_typeseed_phoenix': typeseed_phoenix, 'kr_typeseed_bull': typeseed_bull,
    'kr_relic_hatch_seal': relic_hatch_seal, 'kr_graft_mycelial_net': graft_mycelial_net,
    'kr_relic_petal': relic_petal, 'kr_livery_vine_girdle': livery_vine_girdle,
}


def export(icon):
    for ob in PARTS:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = PARTS[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = icon
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, icon + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_yup=True,
                              export_materials='NONE', export_animations=False)
    lo = [min(v.co[i] for v in ob.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in ob.data.vertices) for i in range(3)]
    print(f'BUILT {icon}: triangles {tris}, size {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2] - lo[2]:.2f}')


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    icons = args or [i for i in BUILDERS if DESIGNS.get(i, {}).get('geometry') == 'procedural'
                     and DESIGNS[i].get('builder') != 'arms']
    for icon in icons:
        reset()
        BUILDERS[icon]()
        export(icon)


main()
