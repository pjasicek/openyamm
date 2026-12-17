"""Corrupted Elf base views without the helmet (coordinator 2026-12-11: match Maestro's heads; L1 paints the per-tier
head masters and tier C's cloak views on these). After rise_of_baa/scripts/l1_witch_head_render.py (lane L1): the
same camera rules, canvas and light, so masters can be projected back onto the mesh.

Imports one tier's review GLB (review/viewer/rob_corrupted_elf_<t>_candidate.glb: that tier's paint is its default
material), rest pose, applies the armature, then deletes:
  - the helmet: every loose part whose lowest point is at or above --drop-z (the dome, its two horns and the spike sit
    on the head, which is closed underneath: head_parts.py found no open edge above the neck on the head piece);
  - for the head and bust views also the quiver and its arrows (loose parts under 300 faces held by B_Spine2) and the
    props (every mesh but the body).
Modes:
  head  the witch's framing: cut 0.1 head lengths under the neck joint, 2.2 head lengths round the head axis, the
        head and hair filling 80 % of the canvas;
  bust  head and shoulders (for the hoods): cut 3 head lengths under the neck, 5 head lengths round the head axis;
  body  the whole figure (tier C's cloak), nothing cut but the helmet.
Views 01_front, 02_back, 03_left (his left side: he faces IMAGE LEFT), 04_right (faces IMAGE RIGHT), orthographic,
transparent, even light. cameras.json beside them (centre, ortho scale, directions, cut, dropped parts).

--front-cut k (default 1): in front of the head joint (along the front axis) the round cut reaches k x its radius
(1.3 keeps the nose tip, which 2.2 head lengths cut off: the dark "hole" on the nose of the first sets); written to
cameras.json as cut_front (proj_views.py uses it). --drop-z 9 keeps everything (the helmet is cut from the GLB since
cut_helmet.py; 1.48 also took the old hair's flat top). --cameras <cameras.json>: that set's camera locations and
ortho scale (a re-render to compare with masters painted on it), and its 00_three_quarter view when it has one.
--cut-k k scales the round cut's radius and --cut-z z sets its height (tier A's hair cap flares to the shoulders,
past the head framing's cut); both are written to cameras.json, so the projection cuts the same.

    run_creature_blender.sh --token T rob_corrupted_elf_claude/scripts/elf_head_render.py -- \
        <glb> <out dir> <head|bust|body> [--front -y] [--drop-z 1.48] [--res 1254] [--front-cut 1] [--cameras json]
        [--cut-k 1] [--cut-z z]
"""
import json
import math
import sys

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT, MODE = argv[0], argv[1], argv[2]
opt = dict(zip(argv[3::2], argv[4::2]))
FRONT = opt.get("--front", "-y")
DROP_Z = float(opt.get("--drop-z", 1.48))
RES = int(opt.get("--res", 1254 if MODE != "body" else 2048))
FRONT_CUT = float(opt.get("--front-cut", 1.0))
CAMS_FROM = opt.get("--cameras")
CUT_K = float(opt.get("--cut-k", 1.0))
CUT_Z = opt.get("--cut-z")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == "ARMATURE")
arm.data.pose_position = "REST"
if arm.animation_data:
    arm.animation_data.action = None
meshes = [o for o in sc.objects if o.type == "MESH"]
mesh = max(meshes, key=lambda o: len(o.data.vertices))
bpy.context.view_layer.update()

head = next(b for b in arm.data.bones if b.name.lower().endswith("head"))
neck = next(b for b in arm.data.bones if b.name.lower().endswith("neck"))
hp = arm.matrix_world @ head.head_local
np_ = arm.matrix_world @ neck.head_local
HL = hp.z - np_.z
print("bones head", tuple(hp), "neck", tuple(np_), "head length", HL)
cut = {"head": (np_.z - 0.1 * HL, 2.2 * HL), "bust": (np_.z - 3.0 * HL, 5.0 * HL), "body": (-1e9, 1e9)}[MODE]
cut = (float(CUT_Z) if CUT_Z else cut[0], cut[1] * CUT_K)

spine_vg = mesh.vertex_groups.get("B_Spine2")
spine_i = spine_vg.index if spine_vg else -1
for m in list(mesh.modifiers):
    if m.type == "ARMATURE":
        bpy.context.view_layer.objects.active = mesh
        bpy.ops.object.modifier_apply(modifier=m.name)
mesh.parent = None
mesh.matrix_world = mesh.matrix_world.copy()
mw = mesh.matrix_world
me = mesh.data
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
dl = bm.verts.layers.deform.verify()
# loose parts
seen, parts = set(), []
for f in bm.faces:
    if f.index in seen:
        continue
    stack, part = [f], []
    seen.add(f.index)
    while stack:
        x = stack.pop()
        part.append(x)
        for e in x.edges:
            for y in e.link_faces:
                if y.index not in seen:
                    seen.add(y.index)
                    stack.append(y)
    parts.append(part)
drop, dropped = [], []
# another tier's cloth parts (hood, cloak) resolve to Elf_Hidden in a tier's viewer GLB: never render them
hidden = {i for i, s in enumerate(mesh.material_slots) if s.material and s.material.name.startswith('Elf_Hidden')}
if hidden:
    hf = [f for f in bm.faces if f.material_index in hidden]
    dropped.append(('hidden material', len(hf), 0.0))
    seen.update(f.index for f in hf)
    drop += hf
# the tier's own cloth parts (Elf_* materials) are never taken for helmet or quiver pieces
cloth = {i for i, s in enumerate(mesh.material_slots) if s.material and s.material.name.startswith('Elf_')}
parts = [[f for f in part if f.material_index not in cloth] for part in parts]
parts = [p for p in parts if p]
for part in parts:
    vs = {v for f in part for v in f.verts}
    zmin = min((mw @ v.co).z for v in vs)
    spine = sum(v[dl].get(spine_i, 0.0) for v in vs) / len(vs) if spine_i >= 0 else 0.0
    if zmin >= DROP_Z:
        drop += part
        dropped.append(("helmet", len(part), round(zmin, 3)))
    elif MODE != "body" and spine > 0.5 and len(part) < 300:
        drop += part
        dropped.append(("quiver", len(part), round(zmin, 3)))
print("dropping", dropped)
bmesh.ops.delete(bm, geom=drop, context="FACES")
cz, rad = cut
axes0 = {"+x": Vector((1, 0, 0)), "-x": Vector((-1, 0, 0)), "+y": Vector((0, 1, 0)), "-y": Vector((0, -1, 0))}


def cut_away(p):
    r = math.hypot(p.x - hp.x, p.y - hp.y)
    ahead = (p - hp).dot(axes0[FRONT]) > 0
    return p.z < cz or r > (rad * FRONT_CUT if ahead else rad)


bmesh.ops.delete(bm, geom=[v for v in bm.verts if cut_away(mw @ v.co)], context="VERTS")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(me)
bm.free()
bpy.data.objects.remove(arm)
for o in list(sc.objects):
    if o.type == "MESH" and o is not mesh and MODE != "body":
        bpy.data.objects.remove(o)
for o in list(sc.objects):
    if o.type not in ("MESH",):
        bpy.data.objects.remove(o)

objs = [o for o in sc.objects if o.type == "MESH"]
pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centre = (lo + hi) / 2
ext = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z)
ortho = ext / (0.8 if MODE != "body" else 0.9)

sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [
    e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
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
side = fwd.cross(up)
views = {"01_front": fwd, "02_back": -fwd, "03_left": -side, "04_right": side}
if CAMS_FROM and "00_three_quarter" in json.load(open(CAMS_FROM))["cameras"]:
    views = {"00_three_quarter": -Vector(json.load(open(CAMS_FROM))["cameras"]["00_three_quarter"]["view_dir"]),
             **views}
cams = {}
for name, d in views.items():
    cd = bpy.data.cameras.new(name)
    cd.type = "ORTHO"
    cd.ortho_scale = ortho
    co = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(co)
    co.location = centre + d * 3.0
    if CAMS_FROM:
        given = json.load(open(CAMS_FROM))["cameras"][name]
        co.location = Vector(given["location"])
        cd.ortho_scale = given["ortho_scale"]
    co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    sc.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
    cams[name] = {"location": list(co.location), "view_dir": list(-d), "ortho_scale": cd.ortho_scale}
json.dump({"glb": GLB, "pose": "rest", "mode": MODE, "cut_z": cz, "cut_radius": rad, "cut_front": rad * FRONT_CUT,
           "front_axis_vec": list(axes0[FRONT]), "centre": list(centre),
           "resolution": RES, "front_axis": FRONT, "dropped": dropped, "cameras": cams},
          open(f"{OUT}/cameras.json", "w"), indent=1)
print("elf render done", MODE, ortho, cz)
