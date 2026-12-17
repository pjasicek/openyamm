"""Lane L1, 2026-12-11 (plate woman N head_v8): CLAY variant of l1_witch_head_render.py (workbench, studio light, one grey
colour) for reading the face geometry (nose tip, lips, chin) in the same head cameras. Original docstring follows:
the witch model's head as the base head views (the outline the
head masters are painted on, as the other families' base head views).

Imports rob_witch_lod0.glb, puts the armature in its rest pose, deletes everything below a cut plane under the neck
(body, pauldrons, straps; the hair is cut there too), and renders the head and hair orthographically in four
directions at one scale: 01_front, 02_back, 03_left (her left side, she faces IMAGE LEFT), 04_right (faces IMAGE
RIGHT), 1254 x 1254, transparent, the current paint under even light. The cameras go to cameras.json (centre, ortho
scale, view directions) so the masters can be projected back onto the mesh.

    blender -b --factory-startup -P l1_witch_head_render.py -- <glb> <out dir> <front axis: +x|-x|+y|-y> [probe]
"""
import json
import math
import sys

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT, FRONT = argv[0], argv[1], argv[2]
PROBE = len(argv) > 3
RES = 256 if PROBE else 1254

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == "ARMATURE")
arm.data.pose_position = "REST"
if arm.animation_data:
    arm.animation_data.action = None
mesh = next(o for o in sc.objects if o.type == "MESH")
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()

head = next(b for b in arm.data.bones if b.name.lower().endswith("head"))
neck = next(b for b in arm.data.bones if b.name.lower().endswith("neck"))
head_z = (arm.matrix_world @ head.head_local).z
neck_z = (arm.matrix_world @ neck.head_local).z
hx, hy = (arm.matrix_world @ head.head_local).x, (arm.matrix_world @ head.head_local).y
print("bones head", tuple(arm.matrix_world @ head.head_local), "neck", tuple(arm.matrix_world @ neck.head_local))
HL = head_z - neck_z
cut_z = neck_z - 0.1 * HL
RADIUS = 2.2 * HL

# apply the armature (rest) so the mesh is in world space, then cut below the plane
for m in list(mesh.modifiers):
    if m.type == "ARMATURE":
        bpy.context.view_layer.objects.active = mesh
        bpy.ops.object.modifier_apply(modifier=m.name)
mesh.parent = None
mesh.matrix_world = mesh.matrix_world.copy()
bm = bmesh.new()
bm.from_mesh(mesh.data)
mw = mesh.matrix_world
bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mw @ v.co).z < cut_z
                             or math.hypot((mw @ v.co).x - hx, (mw @ v.co).y - hy) > RADIUS], context="VERTS")
bm.to_mesh(mesh.data)
bm.free()
bpy.data.objects.remove(arm)
for o in list(sc.objects):
    if o.type == "MESH" and o is not mesh:
        bpy.data.objects.remove(o)

pts = [mw @ v.co for v in mesh.data.vertices]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centre = (lo + hi) / 2
ext = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z)
ortho = ext / 0.8

sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "SINGLE"
sc.display.shading.single_color = (0.8, 0.8, 0.8)
sc.display.shading.show_cavity = True
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (1, 1, 1, 1)
bg.inputs[1].default_value = 1.0

axes = {"+x": Vector((1, 0, 0)), "-x": Vector((-1, 0, 0)), "+y": Vector((0, 1, 0)), "-y": Vector((0, -1, 0))}
fwd = axes[FRONT]
up = Vector((0, 0, 1))
side = fwd.cross(up)          # her left when she faces fwd? fwd x up points to her right-hand side: check below
views = {"01_front": fwd, "02_back": -fwd, "03_left": -side, "04_right": side}
if PROBE:
    views = {f"probe_{k}": v for k, v in axes.items()}
cams = {}
for name, d in views.items():
    cd = bpy.data.cameras.new(name)
    cd.type = "ORTHO"
    cd.ortho_scale = ortho
    co = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(co)
    co.location = centre + d * 3.0
    co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    sc.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
    cams[name] = {"location": list(co.location), "view_dir": list(-d), "ortho_scale": ortho}
json.dump({"glb": GLB, "pose": "rest", "cut_z": cut_z, "centre": list(centre), "resolution": RES,
           "front_axis": FRONT, "cameras": cams}, open(f"{OUT}/cameras.json", "w"), indent=1)
print("witch head render done", ortho, cut_z)
