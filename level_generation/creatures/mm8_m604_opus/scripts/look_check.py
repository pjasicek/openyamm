"""Close-ups of a humanoid GLB looking at the camera the way the game turns heads (neck and head share the turn).

    blender -b --factory-startup -P look_check.py -- <model.glb> <out.png> [--neck B_Neck --head B_Head] [--clip Standing]
        [--turns 60,0;-60,0;35,0;-35,0;60,-20;-60,-20;60,20;-60,20] [--size 560] [--variant NAME]

The camera stands where the head looks, as the party does, so folds at the jaw, throat and nape show at conversation
distance. The rotation matches game/fx/ActorModelAim.h.
"""
import argparse
import math
import os
import sys
import tempfile

import bpy
from mathutils import Matrix, Quaternion, Vector

parser = argparse.ArgumentParser()
parser.add_argument("model")
parser.add_argument("out")
parser.add_argument("--neck", default="B_Neck")
parser.add_argument("--head", default="B_Head")
parser.add_argument("--clip", default="Standing")
parser.add_argument("--turns", default="0,0;60,0;-60,0;35,0;-35,0;60,-20;-60,-20;60,20;-60,20;0,30;0,-30;45,-30")
parser.add_argument("--size", type=int, default=560)
parser.add_argument("--cols", type=int, default=4)
parser.add_argument("--variant")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(args.model))
scene = bpy.context.scene
rig = next(o for o in scene.objects if o.type == "ARMATURE")
for obj in scene.objects:
    if obj.type == "MESH":
        name = (obj.name + " " + obj.data.name).lower()
        obj.hide_render = any(k in name for k in ("lod1", "lod2", "lod3", "shadow", "caster"))      # own copy: LOD0 stays visible, the shared script hides every "lod" mesh
print("TESTED MESHES", [o.name for o in scene.objects if o.type == "MESH" and not o.hide_render]); assert any(o.type == "MESH" and not o.hide_render for o in scene.objects), "nothing to test"
action = next(a for a in bpy.data.actions if a.name.split("_")[0] == args.clip or a.name == args.clip)
rig.animation_data_create()
for track in rig.animation_data.nla_tracks:
    track.mute = True
rig.animation_data.action = action
if getattr(action, "slots", None):
    rig.animation_data.action_slot = action.slots[0]
scene.frame_set(int(action.frame_range[0]))
bpy.context.view_layer.update()
# Keep the sampled pose but drop the action: rendering would evaluate it again and undo the turn.
rig.animation_data_clear()
bpy.context.view_layer.update()
bones = [rig.pose.bones[args.neck], rig.pose.bones[args.head]]
rest = [bone.matrix_basis.copy() for bone in bones]
# The models face -Y in Blender after the glTF import.
forward = Vector((0, -1, 0))
side = Vector((0, 0, 1)).cross(forward)

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.threads_mode = "FIXED"
scene.render.threads = 6
scene.render.resolution_x = scene.render.resolution_y = args.size
scene.view_settings.view_transform = "Standard"
scene.world = bpy.data.worlds.new("World")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.35, .4, .5, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = .7
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sun.data.energy = 2.6
sun.data.angle = .05
scene.collection.objects.link(sun)
camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
camera.data.angle = math.radians(24)
scene.collection.objects.link(camera)
scene.camera = camera

paths = []
folder = tempfile.mkdtemp()
for index, pair in enumerate(args.turns.split(";")):
    yaw, pitch = (math.radians(float(value)) for value in pair.split(","))
    for bone, basis in zip(bones, rest):
        bone.matrix_basis = basis
    bpy.context.view_layer.update()
    turn = Quaternion((0, 0, 1), yaw) @ Quaternion(side, -pitch)
    axis, angle = turn.to_axis_angle()
    share = Matrix.Rotation(angle / 2, 4, axis)
    for bone in bones:
        world = rig.matrix_world @ bone.matrix
        origin = Matrix.Translation(world.translation)
        bone.matrix = rig.matrix_world.inverted() @ origin @ share @ origin.inverted() @ world
        bpy.context.view_layer.update()
    target = (rig.matrix_world @ bones[1].matrix).translation + Vector((0, 0, .05))
    look = Quaternion((0, 0, 1), yaw) @ forward
    camera.location = target + look * 1.15 + Vector((0, 0, .02))
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    key = Quaternion((0, 0, 1), math.radians(40)) @ look
    sun.rotation_euler = (-(key + Vector((0, 0, .9)))).to_track_quat("-Z", "Y").to_euler()
    path = os.path.join(folder, f"{index:02d}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    paths.append(path)

import numpy
rows = (len(paths) + args.cols - 1) // args.cols
sheet = numpy.zeros((rows * args.size, args.cols * args.size, 4), dtype=numpy.float32)
sheet[..., 3] = 1
for index, path in enumerate(paths):
    image = bpy.data.images.load(path)
    pixels = numpy.empty(len(image.pixels), dtype=numpy.float32)
    image.pixels.foreach_get(pixels)
    row = rows - 1 - index // args.cols
    col = index % args.cols
    sheet[row * args.size:(row + 1) * args.size, col * args.size:(col + 1) * args.size] = \
        pixels.reshape(args.size, args.size, 4)
    os.remove(path)
os.rmdir(folder)
result = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0])
result.pixels.foreach_set(sheet.ravel())
result.filepath_raw = os.path.abspath(args.out)
result.file_format = "PNG"
result.save()
print("sheet", args.out, "turns (yaw,pitch) left to right:", args.turns)
