"""The Ward Heart crystal: a faceted ruby with a hot core below its centre and dark garnet at its crown.
The single emissive ramp varies with height and facet, and the material pulses. Origin at its lowest point.
LOD0 from a 14 x 10 sphere, LOD1 10 x 7, LOD2 7 x 5. Writes work/hh_ward_heart/hh_ward_heart_raw.glb; the caller links
the LODs (tools/link_static_model_lods.py) into export/hh_ward_heart.glb.
Usage: blender -b --factory-startup --python build_heart.py"""
import math
import os
import random

import bmesh
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
work = os.path.join(PROJECT, 'work', 'hh_ward_heart')
os.makedirs(work, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
curve = []
for k in range(720):
    t = 2 * math.pi * k / 720
    x = 16 * math.sin(t) ** 3
    z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
    curve.append((math.atan2(x, z - 2.0), math.hypot(x, z - 2.0)))
curve.sort()


def radius(angle):
    best = min(curve, key=lambda c: abs((c[0] - angle + math.pi) % (2 * math.pi) - math.pi))
    return best[1] / 16.0


mat = bpy.data.materials.new('hh_ward_heart')
mat.use_backface_culling = True
mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
attr = mat.node_tree.nodes.new('ShaderNodeVertexColor')
mix = mat.node_tree.nodes.new('ShaderNodeMix')
mix.data_type = 'RGBA'
mix.blend_type = 'MULTIPLY'
mix.inputs['Factor'].default_value = 1.0
mix.inputs[6].default_value = (0.38, 0.012, 0.035, 1)
mat.node_tree.links.new(attr.outputs['Color'], mix.inputs[7])
mat.node_tree.links.new(mix.outputs[2], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.16
facet, z = np.meshgrid(np.linspace(0.25, 1, 32), np.linspace(0, 1, 128))
heat = facet * np.exp(-((z - 0.23) / 0.29) ** 2)
pixels = np.stack((0.018 + 0.96 * heat, 0.001 + 0.17 * heat ** 4, 0.005 + 0.01 * heat,
                   np.ones_like(heat)), axis=-1).astype(np.float32)
image = bpy.data.images.new('heart_core', width=32, height=128)
image.pixels.foreach_set(pixels.ravel())
image.filepath_raw = os.path.join(work, 'heart_core.png')
image.file_format = 'PNG'
image.save()
emission = mat.node_tree.nodes.new('ShaderNodeTexImage')
emission.image = image
mat.node_tree.links.new(emission.outputs['Color'], bsdf.inputs['Emission Color'])
bsdf.inputs['Emission Strength'].default_value = 1.2
mat['openyamm_pulse'] = [0.35, 1.6]
rng = random.Random(7)
objects = []
for level, (seg, ring) in enumerate([(14, 10), (10, 7), (7, 5)]):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        a = math.atan2(x, z)
        r = radius(a)
        jitter = 1.0 + rng.uniform(-0.05, 0.05) if level == 0 else 1.0
        v.co = (x * r * jitter, y * 0.5 * jitter * (0.6 + 0.4 * r), z * r * jitter)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f'heart{level}')
    bm.to_mesh(me)
    bm.free()
    colour = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
    uv = me.uv_layers.new(name='Core')
    bottom = min(v.co.z for v in me.vertices)
    span = max(v.co.z for v in me.vertices) - bottom
    for poly in me.polygons:
        facet = rng.uniform(0.04, 0.96)
        tone = 0.18 + 0.72 * facet + 0.25 * max(poly.normal.z, 0)
        for li in poly.loop_indices:
            z = me.vertices[me.loops[li].vertex_index].co.z
            uv.data[li].uv = (facet, 0.01 + 0.98 * (z - bottom) / span)
            colour.data[li].color = (min(tone, 1), min(tone * 0.9, 1), min(tone * 0.9, 1), 1)
        poly.use_smooth = False
    me.materials.append(mat)
    obj = bpy.data.objects.new('hh_ward_heart' + (f'_LOD{level}' if level else ''), me)
    bpy.context.scene.collection.objects.link(obj)
    objects.append(obj)
low = min(v.co.z for v in objects[0].data.vertices)
height = max(v.co.z for v in objects[0].data.vertices) - low
for obj in objects:
    for v in obj.data.vertices:
        v.co.z -= low
        v.co *= 1.6 / height
for obj in objects:
    obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(work, 'hh_ward_heart_raw.glb'), use_selection=True,
                          export_format='GLB', export_yup=True, export_extras=True, export_animations=False)
print('HEART', [len(o.data.polygons) for o in objects])
