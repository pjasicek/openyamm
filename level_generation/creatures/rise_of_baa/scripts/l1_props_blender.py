"""Lane L1, 2026-12-11 (coordinator item 14, for lane L7): prop profile masters built in Blender, no Meshy.

(a) The dwarf's warhammer (Maestro xm1031 attack frames): a one-handed double-faced maul about 0.9 m: a square iron
    socket block with a round boss on each flat side, two rounded hammer faces, an iron shaft with a leather-wrapped
    grip, a ring collar and a pointed butt spike. Dark iron with rust.
(b) The brute goblin's flail (Maestro xm1073/xm1074 attack frames): a dark handle with copper-bronze bands and a knot
    of rings at the top, a short chain of three links, and a black iron ball with copper spikes.

(c) Item 16, for lane L9: the outlaw's dagger (Maestro xm1208 attack frames): a curved steel blade (edge on the convex
    side), a small gold cross guard with ball ends, a dark leather grip between gold rings and a pointed gold pommel,
    about 0.33 m.

Each prop stands with its shaft vertical, butt at the bottom, on a 1024 x 2048 transparent canvas (hammer and flail at
2048 px per metre, the dagger at 4096): 01_profile (the side view: the hammer's two faces and the butt spike in
silhouette, the dagger's flat with its curve) and 02_front (seen along the head's axis: the head's width and
thickness; the dagger edge-on). The flail also gets 03_link (one chain link) and 04_ball (the ball).

    blender -b --factory-startup -P l1_props_blender.py -- [hammer=<dir>] [flail=<dir>] [dagger=<dir>]
"""
import math
import sys

import bpy
from mathutils import Vector

OUT = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:])
PX_PER_M = 2048


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    try:
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 96
        sc.cycles.device = "CPU"
        sc.cycles.use_denoising = True
    except (TypeError, AttributeError):
        pass
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.42, 0.42, 0.44, 1)
    bg.inputs[1].default_value = 0.55
    return sc


def material(name, base, metallic, rough, rust=None, stripes=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    if rust or stripes:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        if rust:
            noise = nt.nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 38.0
            noise.inputs["Detail"].default_value = 8.0
            nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = 0.56
            ramp.color_ramp.elements[0].color = (*base, 1)
            ramp.color_ramp.elements[1].position = 0.85
            ramp.color_ramp.elements[1].color = (*rust, 1)
            nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
            nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.25
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
        if stripes:
            wave = nt.nodes.new("ShaderNodeTexWave")
            wave.wave_type = "BANDS"
            wave.bands_direction = "Z"
            wave.inputs["Scale"].default_value = stripes
            wave.inputs["Distortion"].default_value = 1.5
            nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].color = (base[0] * 0.45, base[1] * 0.45, base[2] * 0.45, 1)
            ramp.color_ramp.elements[1].color = (*base, 1)
            nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
            nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.5
            nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def put(obj, mat, smooth=True, bevel=0.0):
    obj.data.materials.append(mat)
    if smooth:
        for poly in obj.data.polygons:
            poly.use_smooth = True
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        mod.limit_method = "ANGLE"
    return obj


def cyl(r, z0, z1, mat, verts=48, axis="Z", centre=(0, 0, 0), bevel=0.0):
    depth = z1 - z0
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth)
    o = bpy.context.object
    c = Vector(centre)
    if axis == "Z":
        o.location = c + Vector((0, 0, (z0 + z1) / 2))
    elif axis == "X":
        o.rotation_euler = (0, math.pi / 2, 0)
        o.location = c + Vector(((z0 + z1) / 2, 0, 0))
    else:
        o.rotation_euler = (math.pi / 2, 0, 0)
        o.location = c + Vector((0, (z0 + z1) / 2, 0))
    return put(o, mat, bevel=bevel)


def sphere(r, loc, mat, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=loc)
    o = bpy.context.object
    o.scale = scale
    return put(o, mat)


def cone(r, depth, loc, direction, mat):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r, radius2=0, depth=depth)
    o = bpy.context.object
    d = Vector(direction).normalized()
    o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    o.location = Vector(loc) + d * (depth / 2)
    return put(o, mat)


def torus(major, minor, loc, rot, mat, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=48, minor_segments=16,
                                     location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = scale
    return put(o, mat)


def lights(sc):
    for name, rot, energy in (("key", (math.radians(50), 0, math.radians(-35)), 3.2),
                              ("fill", (math.radians(65), 0, math.radians(140)), 1.2)):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy = energy
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = rot
        sc.collection.objects.link(lo)


def camera(sc, view, centre_z, w=1024, h=2048, centre=(0, 0), ppm=PX_PER_M):
    cd = bpy.data.cameras.new("cam")
    cd.type = "ORTHO"
    cd.ortho_scale = max(w, h) / ppm
    co = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    if view == "profile":    # looking along +Y: the head's axis (X) runs across the image
        co.location = (centre[0], -3, centre_z)
        co.rotation_euler = (math.pi / 2, 0, 0)
    else:                    # looking along -X: the head end-on
        co.location = (3, centre[0], centre_z)
        co.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    return co


def render(sc, path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def build_hammer():
    iron = material("iron", (0.075, 0.072, 0.07), 0.85, 0.55, rust=(0.15, 0.085, 0.05))
    dark = material("dark_iron", (0.05, 0.05, 0.052), 0.8, 0.45, rust=(0.13, 0.075, 0.045))
    leather = material("leather", (0.15, 0.085, 0.045), 0.0, 0.65, stripes=55.0)
    head_z = 0.80
    # socket block and its bosses
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, head_z))
    blk = bpy.context.object
    blk.scale = (0.085, 0.075, 0.095)
    put(blk, iron, smooth=False, bevel=0.006)
    for s in (-1, 1):
        cyl(0.024, 0, 0.012, dark, axis="Y", centre=(0, s * 0.0375 + (0 if s > 0 else -0.012), head_z), bevel=0.002)
        sphere(0.012, (0, s * 0.052, head_z), dark, scale=(1, 0.5, 1))
    # two rounded faces (a double-faced maul, as the frames show)
    for s in (-1, 1):
        cyl(0.058, 0, 0.012, dark, axis="X", centre=(s * 0.0425 + (0 if s > 0 else -0.012), 0, head_z), bevel=0.003)
        cyl(0.052, 0, 0.055, iron, axis="X", centre=(s * 0.054 + (0 if s > 0 else -0.055), 0, head_z), bevel=0.004)
        sphere(0.052, (s * 0.109, 0, head_z), iron, scale=(0.42, 1, 1))
    # shaft, grip, collar, butt spike
    cyl(0.016, 0.07, head_z - 0.03, dark)
    cyl(0.0205, 0.10, 0.36, leather)
    cyl(0.022, 0.355, 0.375, iron, bevel=0.003)
    cyl(0.022, 0.085, 0.105, iron, bevel=0.003)
    cyl(0.02, 0.05, 0.075, iron, bevel=0.003)
    cyl(0.0215, head_z + 0.0475, head_z + 0.06, dark, bevel=0.002)
    cone(0.018, 0.05, (0, 0, 0.05), (0, 0, -1), dark)
    return 0.45


def build_flail():
    handle = material("handle", (0.045, 0.04, 0.038), 0.3, 0.5, rust=(0.12, 0.08, 0.05))
    copper = material("copper", (0.48, 0.24, 0.11), 0.9, 0.42, rust=(0.2, 0.12, 0.07))
    ball = material("ball", (0.03, 0.03, 0.032), 0.7, 0.45, rust=(0.12, 0.07, 0.045))
    cyl(0.018, 0.03, 0.44, handle)
    sphere(0.026, (0, 0, 0.03), copper, scale=(1, 1, 0.8))
    for z in (0.07, 0.085, 0.10):
        torus(0.019, 0.0055, (0, 0, z), (0, 0, 0), copper)
    for z in (0.40, 0.415, 0.43):
        torus(0.019, 0.0055, (0, 0, z), (0, 0, 0), copper)
    sphere(0.024, (0, 0, 0.455), copper, scale=(1, 1, 0.7))
    links = []
    for i, z in enumerate((0.49, 0.525, 0.56)):
        rot = (math.pi / 2, 0, 0) if i % 2 == 0 else (math.pi / 2, 0, math.pi / 2)
        links.append(torus(0.016, 0.0055, (0, 0, z), rot, copper, scale=(1, 1.45, 1)))
    links[0].name = "link_mid"    # the link seen face-on in the profile view
    centre = Vector((0, 0, 0.655))
    sphere(0.072, centre, ball)
    n = 16
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - y * y)
        th = golden * i
        d = Vector((math.cos(th) * r, math.sin(th) * r, y))
        if d.z < -0.85:    # the chain enters at the bottom
            continue
        cone(0.016, 0.055, centre + d * 0.066, d, copper)
    return 0.40


def build_dagger():
    steel = material("steel", (0.46, 0.47, 0.5), 0.55, 0.4)
    polish = material("polish", (0.82, 0.83, 0.86), 0.6, 0.18)
    gold = material("gold", (0.75, 0.52, 0.18), 1.0, 0.3)
    grip = material("grip", (0.09, 0.055, 0.035), 0.0, 0.6, stripes=160.0)
    # blade: sections along z from the guard (z0) to the tip; the centreline bends toward +x. Section: the spine on +x
    # (3 mm thick), flat brushed faces to a ridge at 60 % of the width, then the polished edge bevel to the sharp edge
    # on the convex (-x) side
    z0, length, n = 0.122, 0.205, 40
    verts, faces, mats = [], [], []
    for i in range(n + 1):
        t = i / n
        z = z0 + t * length
        xc = 0.034 * t * t
        w = 0.030 * (1 - t ** 1.8) + 0.0015
        th = 0.0016 * (1 - t) + 0.0002
        xs, xe = xc + 0.45 * w, xc - 0.55 * w
        xr = xs + 0.6 * (xe - xs)
        verts += [(xs, th, z), (xr, th * 0.9, z), (xe, 0.0, z), (xr, -th * 0.9, z), (xs, -th, z)]
    for i in range(n):
        a, b = 5 * i, 5 * (i + 1)
        for k, m in zip(range(5), (0, 1, 1, 0, 0)):
            k2 = (k + 1) % 5
            faces.append((a + k, b + k, b + k2, a + k2))
            mats.append(m)
    faces += [(0, 4, 3, 2, 1), (5 * n, 5 * n + 1, 5 * n + 2, 5 * n + 3, 5 * n + 4)]
    mats += [0, 0]
    me = bpy.data.meshes.new("blade")
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new("blade", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(steel)
    ob.data.materials.append(polish)
    for poly, m in zip(ob.data.polygons, mats):
        poly.material_index = m
    # the guard with ball ends, the grip between gold rings, the pommel
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.004, 0, 0.114))
    g = bpy.context.object
    g.scale = (0.062, 0.012, 0.016)
    put(g, gold, smooth=False, bevel=0.003)
    for s in (-1, 1):
        sphere(0.0085, (0.004 + s * 0.031, 0, 0.114), gold)
    cyl(0.0105, 0.035, 0.106, grip)
    for z in (0.035, 0.104):
        torus(0.0105, 0.0028, (0, 0, z), (0, 0, 0), gold)
    sphere(0.0125, (0, 0, 0.028), gold, scale=(1, 1, 0.8))
    cone(0.009, 0.026, (0, 0, 0.022), (0, 0, -1), gold)
    return 0.165


def shoot(build, out, extra, ppm=PX_PER_M):
    sc = reset()
    mid = build()
    lights(sc)
    camera(sc, "profile", mid, ppm=ppm)
    render(sc, f"{out}/01_profile.png")
    bpy.data.objects.remove(sc.camera)
    camera(sc, "front", mid, ppm=ppm)
    render(sc, f"{out}/02_front.png")
    for name, view, cz, size in extra:
        bpy.data.objects.remove(sc.camera)
        cd = camera(sc, view, cz, w=1024, h=1024)
        cd.data.ortho_scale = size
        solo = name == "03_link"    # one link alone
        for o in sc.objects:
            if o.type == "MESH":
                o.hide_render = solo and o.name != "link_mid"
        render(sc, f"{out}/{name}.png")


if "hammer" in OUT:
    shoot(build_hammer, OUT["hammer"], [])
if "flail" in OUT:
    shoot(build_flail, OUT["flail"], [("03_link", "profile", 0.49, 0.07), ("04_ball", "profile", 0.655, 0.26)])
if "dagger" in OUT:
    shoot(build_dagger, OUT["dagger"], [], ppm=4096)
print("props done")
