"""Blender stages after the Meshy paint (the UV layout of work/<prop>/uv.blend is never changed here).

  bake:   AO 2048 on LOD0 (Cycles, 64 samples, distance 0.25 x the prop's height, a ground plane under it)
          -> work/<prop>/ao.png
  export: LOD0 + LOD1..3 (collapse decimation of LOD0 at 0.5 / 0.25 / 0.12, UVs kept), one material with the finished
          maps of work/<prop>/maps/ (base colour, normal, metallic-roughness, emissive when present), exported to
          work/<prop>/<prop>_raw.glb (static; tools/link_static_model_lods.py makes the LOD chain).
Usage: blender -b --factory-startup --python blend_stage.py -- <prop> bake|export"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
args = sys.argv[sys.argv.index('--') + 1:]
name, stage = args[0], args[1]
entry = json.load(open(os.path.join(PROJECT, 'props.json')))[name]
work = os.path.join(PROJECT, 'work', name)
bpy.ops.wm.open_mainfile(filepath=os.path.join(work, 'uv.blend'))
obj = bpy.data.objects['LOD0']
scene = bpy.context.scene
for o in list(scene.objects):
    if o != obj:
        bpy.data.objects.remove(o, do_unlink=True)
obj.data.materials.clear()


def select_only(o):
    for x in scene.objects:
        x.select_set(x == o)
    bpy.context.view_layer.objects.active = o


if stage == 'bake':
    height = max(v.co.z for v in obj.data.vertices)
    bpy.ops.mesh.primitive_plane_add(size=max(obj.dimensions) * 4 + 1, location=(0, 0, -0.002))
    mat = bpy.data.materials.new('bake')
    mat.use_nodes = True
    image = bpy.data.images.new('ao', 2048, 2048)
    node = mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = image
    mat.node_tree.nodes.active = node
    obj.data.materials.append(mat)
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 64
    scene.world = bpy.data.worlds.new('W') if not scene.world else scene.world
    scene.world.light_settings.distance = max(0.25 * height, 0.3)
    scene.render.bake.margin = 4
    select_only(obj)
    bpy.ops.object.bake(type='AO')
    image.filepath_raw = os.path.join(work, 'ao.png')
    image.file_format = 'PNG'
    image.save()
    print('BAKED', image.filepath_raw)
    sys.exit(0)

maps = os.path.join(work, 'maps')
mat = bpy.data.materials.new(name)
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes['Principled BSDF']


def image_node(file, colour):
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = bpy.data.images.load(os.path.join(maps, file))
    node.image.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
    return node


base = image_node('basecolor.png', True)
nt.links.new(base.outputs['Color'], bsdf.inputs['Base Color'])
mr = image_node('mr.png', False)
sep = nt.nodes.new('ShaderNodeSeparateColor')
nt.links.new(mr.outputs['Color'], sep.inputs['Color'])
nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
normal = image_node('normal.png', False)
nmap = nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(normal.outputs['Color'], nmap.inputs['Color'])
nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
if entry.get('glow'):
    emissive = image_node('emissive.png', True)
    nt.links.new(emissive.outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = 1.0
obj.data.materials.append(mat)
for level, ratio in enumerate(entry.get('lod_ratios', [0.5, 0.25, 0.12]), start=1):
    lod = obj.copy()
    lod.data = obj.data.copy()
    lod.name = f'LOD0_LOD{level}'
    scene.collection.objects.link(lod)
    mod = lod.modifiers.new('dec', 'DECIMATE')
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    select_only(lod)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    print('LOD', level, len(lod.data.polygons))
obj.name = name
for o in scene.objects:
    if o.name.startswith('LOD0_LOD'):
        o.name = name + o.name[4:]
if name in ('hh_crucible_chimney', 'hh_horn_fire_bowl'):
    sys.path.insert(0, os.path.join(PROJECT, '../../decorations/mm6_dungeons_3d/fire/scripts'))
    import fire_lib
    height = obj.dimensions.z * fire_lib.dl.UNITS_PER_METRE
    if name == 'hh_crucible_chimney':
        texture, base, tip, width = 'flame03', 0.91, 1.12, 0.34
    else:
        texture, base, tip, width = 'flame02', 0.51, 1.05, 0.66
    flame = fire_lib.flame_material('HHFlame', texture)
    fire_lib.flame_card('Flame', flame, texture, base * height, tip * height, width * height)
if name in ('hh_crucible_chimney', 'hh_crashed_pod'):
    sys.path.insert(0, os.path.join(PROJECT, '../../decorations/mm6_dungeons_3d/torches/scripts'))
    import tlib
    smoke = tlib.pl.pbr_material('HHSmoke', 'logfire_smoke', alpha=True,
                                 extras={'openyamm_billboard': True, 'openyamm_flipbook': [8, 4, 10],
                                         'openyamm_specular': 0.0})
    height = obj.dimensions.z
    width, base, tip = (0.38, 0.95, 1.50) if name == 'hh_crucible_chimney' else (0.50, 0.61, 1.35)
    tlib.card('Smoke', smoke, -width * height / 2, width * height / 2, base * height, tip * height)
if name == 'hh_web_gate':
    # Lane PG: the lightning vortex card in the ring's opening (scripts/web_gate_vortex*.py).
    sys.path.insert(0, HERE)
    import web_gate_vortex_blend
    web_gate_vortex_blend.add(obj, os.path.join(work, 'vortex_atlas.png'))
for o in scene.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(work, f'{name}_raw.glb'), use_selection=True, export_format='GLB',
                          export_yup=True, export_animations=False, export_attributes=False, export_extras=True,
                          export_image_format='AUTO')
print('EXPORTED', name, 'LOD0', len(obj.data.polygons))
