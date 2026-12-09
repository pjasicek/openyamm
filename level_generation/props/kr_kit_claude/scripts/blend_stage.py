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
repeat = entry.get('repeat_up')
if repeat and stage == 'export':
    # Wave 2 (Kore's cable anchor): the long cable is painted as one short piece (so the paint-overs and the paint see
    # the anchor large); its faces between z0 and z1 (map units) are copied `copies` times upward, sharing its UVs.
    import bmesh
    lo_z, hi_z = repeat['z0'] / 80.0, repeat['z1'] / 80.0
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    r_max = repeat.get('r_max', 1e9) / 80.0
    piece = [f for f in bm.faces if all(lo_z - 1e-4 <= v.co.z <= hi_z + 1e-4 and
                                        (v.co.x ** 2 + v.co.y ** 2) ** 0.5 <= r_max + 1e-4 for v in f.verts)]
    for k in range(1, repeat['copies'] + 1):
        made = bmesh.ops.duplicate(bm, geom=piece)
        verts = [g for g in made['geom'] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=verts, vec=(0.0, 0.0, (hi_z - lo_z) * k))
    bm.to_mesh(obj.data)
    bm.free()
    print('REPEAT_UP faces', len(piece), 'copies', repeat['copies'], 'top', round(max(v.co.z for v in obj.data.vertices) * 80, 1))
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
flame_spec = entry.get('flame')
if flame_spec:
    # An engine flame card (as map 1's fire bowl): props.json flame {texture, base, tip, width} in model heights.
    sys.path.insert(0, os.path.join(PROJECT, '../../decorations/mm6_dungeons_3d/fire/scripts'))
    import fire_lib
    height = obj.dimensions.z * fire_lib.dl.UNITS_PER_METRE
    flame = fire_lib.flame_material('HHFlame', flame_spec['texture'])
    fire_lib.flame_card('Flame', flame, flame_spec['texture'], flame_spec['base'] * height, flame_spec['tip'] * height,
                        flame_spec['width'] * height)
smoke_spec = entry.get('smoke')
if smoke_spec:
    # A rising steam/smoke billboard card (as map 1's chimney): props.json smoke {width, base, tip} in model heights.
    sys.path.insert(0, os.path.join(PROJECT, '../../decorations/mm6_dungeons_3d/torches/scripts'))
    import tlib
    tlib.pl._images.clear()   # a batch run (batch.py) reloads the scene: drop images cached from an earlier prop
    smoke = tlib.pl.pbr_material('HHSmoke', 'logfire_smoke', alpha=True,
                                 extras={'openyamm_billboard': True, 'openyamm_flipbook': [8, 4, 10],
                                         'openyamm_specular': 0.0})
    height = obj.dimensions.z
    width, base, tip = smoke_spec['width'], smoke_spec['base'], smoke_spec['tip']
    tlib.card('Smoke', smoke, -width * height / 2, width * height / 2, base * height, tip * height)
chains_spec = entry.get('chains')
if chains_spec:
    # Kore's hanging basket: three bronze chains from the basket's rim to a ring at `top` (map units over the bottom),
    # links of four bars each, alternating a quarter turn; plain bronze, no texture (props.json `chains`).
    import bmesh
    import math
    import numpy as np
    from mathutils import Matrix, Vector
    per_unit = 1.0 / 80.0
    top = chains_spec['top'] * per_unit
    co = np.array([v.co[:] for v in obj.data.vertices])
    h = co[:, 2].max()
    band = co[np.abs(co[:, 2] - chains_spec['rim_z_frac'] * h) < 0.05 * h]
    rim_r = float(np.percentile(np.hypot(band[:, 0], band[:, 1]), 80)) * 0.9
    rim_z = chains_spec['rim_z_frac'] * h
    bronze = bpy.data.materials.new('kr_chain_bronze')
    bronze.use_nodes = True
    cb = next(n for n in bronze.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    cb.inputs['Base Color'].default_value = (0.16, 0.30, 0.23, 1.0)
    cb.inputs['Roughness'].default_value = 0.5
    cb.inputs['Metallic'].default_value = 0.6
    bm = bmesh.new()
    link_len, link_w, bar = 18 * per_unit, 9 * per_unit, 2.2 * per_unit

    def bar_between(a, b, r):
        d = (b - a).normalized()
        u = d.orthogonal().normalized()
        w = d.cross(u).normalized()
        ring = []
        for end in (a, b):
            ring.append([bm.verts.new(end + (u * math.cos(k * math.pi / 2 + math.pi / 4) +
                                              w * math.sin(k * math.pi / 2 + math.pi / 4)) * r) for k in range(4)])
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((ring[0][k], ring[0][j], ring[1][j], ring[1][k]))
        bm.faces.new(ring[0][::-1])
        bm.faces.new(ring[1])

    apex = Vector((0, 0, top - 14 * per_unit))
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 2
        start = Vector((rim_r * math.cos(a), rim_r * math.sin(a), rim_z))
        span = apex - start
        n = max(2, round(span.length / link_len))
        d = span.normalized()
        side = d.orthogonal().normalized()
        for i in range(n):
            p0 = start + span * (i / n)
            p1 = start + span * ((i + 1) / n)
            s = side if i % 2 == 0 else d.cross(side).normalized()
            c0, c1 = p0 + s * link_w / 2, p0 - s * link_w / 2
            e0, e1 = p1 + s * link_w / 2, p1 - s * link_w / 2
            bar_between(c0, e0, bar)
            bar_between(c1, e1, bar)
    # The ring at the top.
    for k in range(8):
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        r = 12 * per_unit
        bar_between(Vector((r * math.cos(a0), 0, top - r + r * math.sin(a0))),
                    Vector((r * math.cos(a1), 0, top - r + r * math.sin(a1))), bar * 1.3)
    me = bpy.data.meshes.new('Chains')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bronze)
    chain_obj = bpy.data.objects.new('Chains', me)
    scene.collection.objects.link(chain_obj)
    print('CHAINS rim r', round(rim_r, 3), 'z', round(rim_z, 3), 'top', round(top, 3), 'tris',
          sum(len(f.vertices) - 2 for f in me.polygons))
rods_file = entry.get('rods_file')
if rods_file:
    # Thin bronze rods (Kore's handcar fence) from the build script's rods.json (build units, Blender axes): plain
    # bronze, no texture, scaled as prep_uv scaled the geometry (to `height` / 80 m).
    import bmesh
    import math
    from mathutils import Vector
    spec = json.load(open(os.path.join(PROJECT, rods_file)))
    k = entry['height'] / 80.0 / spec['height']
    bronze = bpy.data.materials.new('kr_rod_bronze')
    bronze.use_nodes = True
    rb = next(n for n in bronze.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    rb.inputs['Base Color'].default_value = (0.16, 0.30, 0.23, 1.0)
    rb.inputs['Roughness'].default_value = 0.5
    rb.inputs['Metallic'].default_value = 0.6
    bm = bmesh.new()
    for p0, p1, r in spec['rods']:
        a, b = Vector(p0) * k, Vector(p1) * k
        d = (b - a).normalized()
        u = d.orthogonal().normalized()
        w = d.cross(u).normalized()
        ring = [[bm.verts.new(e + (u * math.cos(j * math.pi / 3) + w * math.sin(j * math.pi / 3)) * r * k)
                 for j in range(6)] for e in (a, b)]
        for j in range(6):
            n = (j + 1) % 6
            bm.faces.new((ring[0][j], ring[0][n], ring[1][n], ring[1][j]))
        bm.faces.new(ring[0][::-1])
        bm.faces.new(ring[1])
    me = bpy.data.meshes.new('Rods')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bronze)
    scene.collection.objects.link(bpy.data.objects.new('Rods', me))
    print('RODS', len(spec['rods']), 'tris', sum(len(f.vertices) - 2 for f in me.polygons))
for o in scene.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(work, f'{name}_raw.glb'), use_selection=True, export_format='GLB',
                          export_yup=True, export_animations=False, export_attributes=False, export_extras=True,
                          export_image_format='AUTO')
print('EXPORTED', name, 'LOD0', len(obj.data.polygons))
