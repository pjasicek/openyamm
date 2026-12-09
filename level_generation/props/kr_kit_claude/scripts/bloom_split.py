"""kr_orchid_bank's export stage, split for its `sway` clip (lane W's Pale Lady script plays it, looping, before she
strikes): the painted mesh of work/<prop>/uv.blend is cut by height at the tile bed's top (props.json `bloom_cut_frac`
of the model's height) into the bed (the binding's model) and the blooms (a part that rocks about the middle of the
bed's top). Faces in a thin band round the cut go to both, so the rocking never opens a gap. Each part gets the
finished maps and its own LODs; exported to work/<prop>/<prop>_raw.glb and work/<prop>/<prop>_bloom_raw.glb in the
same asset space. The pivot (glTF) goes to work/<prop>/pivot.json for add_sway.py.
Usage: blender -b --factory-startup --python bloom_split.py -- <prop>"""
import json
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
name = sys.argv[sys.argv.index('--') + 1:][0]
entry = json.load(open(os.path.join(PROJECT, 'props.json')))[name]
work = os.path.join(PROJECT, 'work', name)
bpy.ops.wm.open_mainfile(filepath=os.path.join(work, 'uv.blend'))
obj = bpy.data.objects['LOD0']
scene = bpy.context.scene
for o in list(scene.objects):
    if o != obj:
        bpy.data.objects.remove(o, do_unlink=True)
obj.data.materials.clear()
zs = [v.co.z for v in obj.data.vertices]
height = max(zs) - min(zs)
cut = entry.get('bloom_cut_frac', 0.2) * height
band = 0.025 * height

maps = os.path.join(work, 'maps')
mat = bpy.data.materials.new(name)
mat.use_nodes = True
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')


def image_node(file, colour):
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = bpy.data.images.load(os.path.join(maps, file))
    node.image.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
    return node


nt.links.new(image_node('basecolor.png', True).outputs['Color'], bsdf.inputs['Base Color'])
sep = nt.nodes.new('ShaderNodeSeparateColor')
nt.links.new(image_node('mr.png', False).outputs['Color'], sep.inputs['Color'])
nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
nmap = nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(image_node('normal.png', False).outputs['Color'], nmap.inputs['Color'])
nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
obj.data.materials.append(mat)

bloom_me = obj.data.copy()
for me, keep in ((obj.data, lambda z: z < cut + band), (bloom_me, lambda z: z > cut - band)):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median().z)], context='FACES')
    bm.to_mesh(me)
    bm.free()
bloom = bpy.data.objects.new(name + '_bloom', bloom_me)
scene.collection.objects.link(bloom)
obj.name = name
print('SPLIT bed', len(obj.data.polygons), 'bloom', len(bloom.data.polygons), 'cut', round(cut, 3), 'of', round(height, 3))
json.dump({'pivot_gltf': [0.0, cut, 0.0], 'height': height}, open(os.path.join(work, 'pivot.json'), 'w'), indent=1)


def select_only(o):
    for x in scene.objects:
        x.select_set(x == o)
    bpy.context.view_layer.objects.active = o


for part, raw in ((obj, f'{name}_raw.glb'), (bloom, f'{name}_bloom_raw.glb')):
    group = [part]
    for level, ratio in enumerate(entry.get('lod_ratios', [0.5, 0.25, 0.12]), start=1):
        lod = part.copy()
        lod.data = part.data.copy()
        lod.name = f'{part.name}_LOD{level}'
        scene.collection.objects.link(lod)
        mod = lod.modifiers.new('dec', 'DECIMATE')
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
        select_only(lod)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        group.append(lod)
    for o in scene.objects:
        o.select_set(o in group)
    bpy.context.view_layer.objects.active = part
    bpy.ops.export_scene.gltf(filepath=os.path.join(work, raw), use_selection=True, export_format='GLB',
                              export_yup=True, export_animations=False, export_attributes=False, export_extras=True,
                              export_image_format='AUTO')
    print('EXPORTED', raw, [len(o.data.polygons) for o in group])
