"""Head-fix lane (rob_fix_elfhead, 2026-12-12): close-up renders of the elf head from a tier's GLB (a viewer GLB, whose
default material is that tier's paint), rest pose, armature applied. For diagnosis (clay) and review (textured).

Options:
  --hide p1,p2      drop faces whose material name starts with any prefix (Elf_Hidden is always dropped)
  --keep-only p1,.. keep only faces whose material name starts with a prefix
  --clay            every material replaced by a light grey diffuse one (shape and shading only)
  --views v1,v2     of front, q (three-quarter, his right side), ql (three-quarter, his left), left, right, back
  --res n           square resolution (default 1024)
  --span s          ortho scale in metres (default 0.30)
  --light lit|flat  lit: a key sun from upper front-left plus a soft world (default); flat: white world only
  --centre x,y,z    view centre (Blender coordinates); default the head bone plus 6 cm up

    run_creature_blender.sh --token T rob_corrupted_elf_claude/scripts/hf_head_render.py <glb> <out dir> [options]
"""
import math
import sys

import bpy
import bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = argv[0], argv[1]
rest = argv[2:]
flags = {"--clay"}
opt, i = {}, 0
while i < len(rest):
    if rest[i] in flags:
        opt[rest[i]] = True
        i += 1
    else:
        opt[rest[i]] = rest[i + 1]
        i += 2
HIDE = [p for p in opt.get("--hide", "").split(",") if p] + ["Elf_Hidden"]
KEEP = [p for p in opt.get("--keep-only", "").split(",") if p]
VIEWS = opt.get("--views", "front,q,left,back").split(",")
RES = int(opt.get("--res", 1024))
SPAN = float(opt.get("--span", 0.30))
LIGHT = opt.get("--light", "lit")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == "ARMATURE")
arm.data.pose_position = "REST"
if arm.animation_data:
    arm.animation_data.action = None
bpy.context.view_layer.update()
head = next(b for b in arm.data.bones if b.name.lower().endswith("head"))
hp = arm.matrix_world @ head.head_local
for o in [o for o in sc.objects if o.type == "MESH"]:
    for m in list(o.modifiers):
        if m.type == "ARMATURE":
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=m.name)
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw
    names = [s.material.name if s.material else "" for s in o.material_slots]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    drop = []
    for f in bm.faces:
        n = names[f.material_index] if f.material_index < len(names) else ""
        if any(n.startswith(p) for p in HIDE) or (KEEP and not any(n.startswith(p) for p in KEEP)):
            drop.append(f)
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
bpy.data.objects.remove(arm)
if opt.get("--clay"):
    clay = bpy.data.materials.new("clay")
    clay.use_nodes = True
    b = clay.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.62, 0.6, 0.58, 1)
    b.inputs["Roughness"].default_value = 0.7
    for o in sc.objects:
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(clay)

engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
sc.render.film_transparent = False
sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
if LIGHT == "flat":
    bg.inputs[0].default_value = (1, 1, 1, 1)
    bg.inputs[1].default_value = 1.0
else:
    bg.inputs[0].default_value = (0.42, 0.43, 0.46, 1)
    bg.inputs[1].default_value = 1.0
    sun = bpy.data.lights.new("key", "SUN")
    sun.energy = 2.6
    so = bpy.data.objects.new("key", sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (Vector((-0.45, -0.8, 0.55)) * -1).to_track_quat("-Z", "Y").to_euler()

centre = Vector([float(v) for v in opt["--centre"].split(",")]) if "--centre" in opt else hp + Vector((0, 0, 0.06))
dirs = {"front": Vector((0, -1, 0)), "back": Vector((0, 1, 0)), "left": Vector((1, 0, 0)),
        "right": Vector((-1, 0, 0)),
        "q": Vector((-math.sin(math.radians(40)), -math.cos(math.radians(40)), 0)),
        "ql": Vector((math.sin(math.radians(40)), -math.cos(math.radians(40)), 0))}
for name in VIEWS:
    d = dirs[name]
    cd = bpy.data.cameras.new(name)
    cd.type = "ORTHO"
    cd.ortho_scale = SPAN
    co = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(co)
    co.location = centre + d * 2.0
    co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    sc.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
print("hf render done", GLB, OUT, VIEWS, tuple(hp))
