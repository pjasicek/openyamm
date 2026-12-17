"""T2R goatee split review renders (headless Blender, workbench): the djinn's LOD0 in its rest pose, tier A without the
goatee (the chin cap visible) and tiers B/C with it, five views each (front, three-quarter, profile, chin close-up from
below, game distance). Goatee and cap faces are found by their centroids (scripts/t2r_chin_sheet.py prep). Tiles go to
<out dir>/<row>_<view>.png; scripts/t2r_chin_sheet.py compose makes the sheet.

    blender -b --factory-startup -P t2r_chin_render.py -- <glb> <faces json> <out dir>
"""
import json
import math
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, FACES, OUT = argv[0], argv[1], argv[2]
F = json.load(open(FACES))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == "ARMATURE")
arm.data.pose_position = "REST"
if arm.animation_data:
    arm.animation_data.action = None
meshes = [o for o in sc.objects if o.type == "MESH"]
print("meshes", [o.name for o in meshes], "materials", [m.name for m in bpy.data.materials])
body = meshes[0]
bpy.context.view_layer.objects.active = body
for m in list(body.modifiers):
    if m.type == "ARMATURE":
        bpy.ops.object.modifier_apply(modifier=m.name)
mw = body.matrix_world.copy()
body.parent = None
body.matrix_world = mw
bpy.data.objects.remove(arm)
for o in meshes[1:]:
    bpy.data.objects.remove(o)

# face classes by centroid
me = body.data
kd = KDTree(len(me.polygons))
for p in me.polygons:
    kd.insert(mw @ p.center, p.index)
kd.balance()


def find(cents):
    out, worst = [], 0.0
    for c in cents:
        co, idx, d = kd.find(Vector(c))
        out.append(idx)
        worst = max(worst, d)
    return out, worst


goatee, wg = find(F["goatee"])
cap, wc = find(F["cap"])
print("goatee faces", len(set(goatee)), "worst match", wg, "cap faces", len(set(cap)), "worst match", wc)
assert len(set(goatee)) == len(F["goatee"]) and len(set(cap)) == len(F["cap"]) and max(wg, wc) < 1e-4

orig_mats = [s.material for s in body.material_slots]
genie = {n: bpy.data.materials.get(n) for n in ("Genie_A", "Genie_B", "Genie_C")}
print("variant materials", {k: bool(v) for k, v in genie.items()})


def flat(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    return m


def lin(c):
    return tuple(x ** 2.2 for x in c)


clay = flat("t2r_clay", (0.62, 0.6, 0.57))
dark = flat("t2r_goatee_clay", (0.16, 0.15, 0.14))
red = flat("t2r_cap_red", (0.9, 0.02, 0.02))
skin = flat("t2r_skin_flat", lin(F["skin_srgb"]))
slots = {}
for m in (clay, dark, red, skin) + tuple(v for v in genie.values() if v):
    if m.name not in [s.material.name for s in body.material_slots if s.material]:
        body.data.materials.append(m)
for i, s in enumerate(body.material_slots):
    slots[s.material.name] = i
gset, cset = set(goatee), set(cap)


def assign(head, beard, chin):
    for p in me.polygons:
        p.material_index = slots[chin if p.index in cset else beard if p.index in gset else head]


# copy without the goatee (tier A)
noG = body.copy()
noG.data = body.data.copy()
sc.collection.objects.link(noG)
bm = bmesh.new()
bm.from_mesh(noG.data)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in goatee], context="FACES_ONLY")
bm.to_mesh(noG.data)
bm.free()

sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.show_cavity = False
sc.display.shading.show_specular_highlight = False
sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"

chin = Vector(F["chin_centre"])
headc = Vector(F["head_centre"])
fwd = Vector((0, -1, 0))                      # glTF +z (the face's front) is Blender -y


def direction(yaw, pitch):
    a, b = math.radians(yaw), math.radians(pitch)
    return Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))


VIEWS = {
    "front": (headc + Vector((0, 0, -0.05)), direction(0, 0), 0.40, 380),
    "quarter": (headc + Vector((0, 0, -0.05)), direction(40, 5), 0.40, 380),
    "profile": (headc + Vector((0, 0, -0.05)), direction(90, 0), 0.40, 380),
    "close": (chin, direction(30, -30), 0.15, 380),
    "game": (headc + Vector((0, 0, -0.7)), direction(30, 8), 380 / 117.0, 380),
}
cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam


def shoot(row, obj):
    for o in (body, noG):
        o.hide_render = o is not obj
    for view, (centre, d, scale, res) in VIEWS.items():
        cam_data.ortho_scale = scale
        cam.location = centre + d * 4.0
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x = sc.render.resolution_y = res
        sc.render.filepath = f"{OUT}/{row}_{view}.png"
        bpy.ops.render.render(write_still=True)


A = genie["Genie_A"].name if genie["Genie_A"] else orig_mats[0].name
# rows; the copy noG carries the same material indices for its remaining faces, re-assigned after each assign()


def assign_both(head, beard, chin_m):
    assign(head, beard, chin_m)
    # noG: same faces minus the goatee; its faces keep body's order without the deleted ones
    keep = [p.index for p in me.polygons if p.index not in gset]
    for k, pi in enumerate(keep):
        noG.data.polygons[k].material_index = me.polygons[pi].material_index


sc.display.shading.color_type = "MATERIAL"
assign_both("t2r_clay", "t2r_goatee_clay", "t2r_clay")
shoot("a_clay", noG)
sc.display.shading.color_type = "TEXTURE"
assign_both(A, A, "t2r_skin_flat")
shoot("a_tex", noG)
sc.display.shading.color_type = "MATERIAL"
assign_both("t2r_clay", "t2r_goatee_clay", "t2r_cap_red")
shoot("bc_clay", body)
sc.display.shading.color_type = "TEXTURE"
for row, name in (("b_tex", "Genie_B"), ("c_tex", "Genie_C")):
    if genie[name]:
        assign_both(name, name, name)
        shoot(row, body)
    else:
        print("missing variant material", name)
print("chin renders done")
