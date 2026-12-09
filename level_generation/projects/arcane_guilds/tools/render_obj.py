"""Renders a guild OBJ (review_model.py) from four street-height views and one from above, textured with nearest
filtering like the game's distant look, on a plain ground.

blender --background --factory-startup --python render_obj.py -- <model.obj> <out folder>
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
obj_path, out = Path(args[0]), Path(args[1])
out.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=str(obj_path), forward_axis="Y", up_axis="Z")
objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for obj in objects:
    for slot in obj.material_slots:
        material = slot.material
        material.use_backface_culling = False
        if not material.use_nodes:
            continue
        for node in material.node_tree.nodes:
            if node.type == "TEX_IMAGE":
                node.interpolation = "Linear"
        bsdf = next((n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            bsdf.inputs["Roughness"].default_value = 0.9
            for key in ("Specular IOR Level", "Specular"):
                if key in bsdf.inputs:
                    bsdf.inputs[key].default_value = 0.1

points = [o.matrix_world @ v.co for o in objects for v in o.data.vertices]
low = Vector([min(p[i] for p in points) for i in range(3)])
high = Vector([max(p[i] for p in points) for i in range(3)])
centre = (low + high) / 2
size = (high - low).length

ground = bpy.data.meshes.new("ground")
r = size * 3
ground.from_pydata([(centre.x - r, centre.y - r, 0), (centre.x + r, centre.y - r, 0), (centre.x + r, centre.y + r, 0),
                    (centre.x - r, centre.y + r, 0)], [], [(0, 1, 2, 3)])
ground_object = bpy.data.objects.new("ground", ground)
ground_material = bpy.data.materials.new("ground")
ground_material.use_nodes = True
ground_material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.22, 0.16, 1)
ground.materials.append(ground_material)
bpy.context.scene.collection.objects.link(ground_object)

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(45), 0, math.radians(-35))
bpy.context.scene.collection.objects.link(sun)
world = bpy.data.worlds.new("world")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.45, 0.55, 0.75, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
scene = bpy.context.scene
scene.world = world
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else engines[0]
scene.render.resolution_x, scene.render.resolution_y = 1280, 800
scene.view_settings.view_transform = "Standard"

camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
camera.data.lens = 28
camera.data.clip_end = size * 20
bpy.context.scene.collection.objects.link(camera)
scene.camera = camera
views = {"front": (0, -1, 0.12), "front_left": (-0.7, -0.7, 0.2), "back_right": (0.7, 0.7, 0.2),
         "side": (1, 0, 0.12), "above": (0.35, -0.6, 0.9)}
for name, (dx, dy, dz) in views.items():
    direction = Vector((dx, dy, dz)).normalized()
    camera.location = centre + direction * size * 1.15 + Vector((0, 0, 0))
    camera.location.z = max(camera.location.z, 170)
    target = centre.copy()
    target.z = max(low.z + (high.z - low.z) * 0.4, 0)
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)
print("RENDERED", out)
