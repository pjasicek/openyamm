"""Lane L1, 2026-12-11 (coordinator item 21, L4's brief rob_succubus_claude/references_hd/head/BRIEF.md): the
Succubus model's head as the base head views, rendered EXACTLY like the witch's (item 18): the same four cameras,
canvas, centre, ortho scale and cut plane, read from the witch's cameras.json (the two meshes share every head vertex).

Imports the GLB, rest pose, applies the armature, deletes the faces of the named materials (the horns, which keep
their own texture and are not repainted, and the staff), then every vertex below the cut z or farther than 2.2 head
lengths from the head axis (the witch's rule: T-pose arms), and renders the four views. Writes cameras.json beside
them (the witch's cameras, this GLB, the dropped materials).

    blender -b --factory-startup -P l1_succubus_head_render.py -- <glb> <out dir> <cameras.json> <material> ...
"""
import json
import math
import sys

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT, CAMS, DROP = argv[0], argv[1], argv[2], argv[3:]
ref = json.load(open(CAMS))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == "ARMATURE")
arm.data.pose_position = "REST"
if arm.animation_data:
    arm.animation_data.action = None
mesh = next(o for o in sc.objects if o.type == "MESH")
bpy.context.view_layer.update()

head = next(b for b in arm.data.bones if b.name.lower().endswith("head"))
neck = next(b for b in arm.data.bones if b.name.lower().endswith("neck"))
hp = arm.matrix_world @ head.head_local
HL = hp.z - (arm.matrix_world @ neck.head_local).z
RADIUS = 2.2 * HL
cut_z = ref["cut_z"]

for m in list(mesh.modifiers):
    if m.type == "ARMATURE":
        bpy.context.view_layer.objects.active = mesh
        bpy.ops.object.modifier_apply(modifier=m.name)
mesh.parent = None
mesh.matrix_world = mesh.matrix_world.copy()
mw = mesh.matrix_world
drop_idx = {i for i, s in enumerate(mesh.material_slots) if s.material and s.material.name in DROP}
print("dropping material slots", sorted(drop_idx), [s.material.name for s in mesh.material_slots])
bm = bmesh.new()
bm.from_mesh(mesh.data)
faces = [f for f in bm.faces if f.material_index in drop_idx]
print("faces of dropped materials", len(faces))
bmesh.ops.delete(bm, geom=faces, context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mw @ v.co).z < cut_z
                             or math.hypot((mw @ v.co).x - hp.x, (mw @ v.co).y - hp.y) > RADIUS], context="VERTS")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(mesh.data)
bm.free()
bpy.data.objects.remove(arm)
for o in list(sc.objects):
    if o.type == "MESH" and o is not mesh:
        bpy.data.objects.remove(o)

res = ref["resolution"]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [
    e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = res
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (1, 1, 1, 1)
bg.inputs[1].default_value = 1.0

for name, c in ref["cameras"].items():
    cd = bpy.data.cameras.new(name)
    cd.type = "ORTHO"
    cd.ortho_scale = c["ortho_scale"]
    co = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(co)
    co.location = Vector(c["location"])
    co.rotation_euler = Vector(c["view_dir"]).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    sc.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
out = dict(ref)
out.update({"glb": GLB, "dropped_materials": DROP, "cameras_from": CAMS})
json.dump(out, open(f"{OUT}/cameras.json", "w"), indent=1)
print("succubus head render done", cut_z, RADIUS)
