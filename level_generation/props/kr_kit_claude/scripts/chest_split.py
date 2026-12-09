"""Route BP chests (Kore's canister): the export stage of blend_stage.py, split into the body and its lid part.

The painted mesh of work/<prop>/uv.blend (one object, closed) is split by work/<prop>/chest.json (written by the
build script: a lid face lies above the seam and inside the lid's half length, as fractions of the model's height);
each part gets the finished maps of work/<prop>/maps/ and its own LODs (props.json `lod_ratios`), and is exported to
work/<prop>/<prop>_raw.glb and work/<prop>/<prop>_lid_raw.glb in the same asset space (the binding's `parts`). The
hinge (asset X through the lid's rear bottom edge, glTF coordinates) goes to work/<prop>/hinge.json for
chest_hinge.py.
Usage: blender -b --factory-startup --python chest_split.py -- <prop> [<paint prop> (maps from work/<paint prop>)]"""
import json
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
args = sys.argv[sys.argv.index('--') + 1:]
name = args[0]
entry = json.load(open(os.path.join(PROJECT, 'props.json')))[name]
work = os.path.join(PROJECT, 'work', name)
chest = json.load(open(os.path.join(work, 'chest.json')))
bpy.ops.wm.open_mainfile(filepath=os.path.join(work, 'uv.blend'))
obj = bpy.data.objects['LOD0']
scene = bpy.context.scene
for o in list(scene.objects):
    if o != obj:
        bpy.data.objects.remove(o, do_unlink=True)
obj.data.materials.clear()
height = max(v.co.z for v in obj.data.vertices) - min(v.co.z for v in obj.data.vertices)
seam, half = chest['seam_frac'] * height, chest['lid_half_frac'] * height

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
if entry.get('glow') and os.path.exists(os.path.join(maps, 'emissive.png')):
    nt.links.new(image_node('emissive.png', True).outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = 1.0
obj.data.materials.append(mat)

# Split: the lid's faces into their own object.
bm = bmesh.new()
bm.from_mesh(obj.data)
lid_faces = [f for f in bm.faces if f.calc_center_median().z > seam and abs(f.calc_center_median().x) < half]
lid_set = set(lid_faces)
lid_bm = bm.copy()
bmesh.ops.delete(lid_bm, geom=[f for f in lid_bm.faces if not (f.calc_center_median().z > seam and
                                                                abs(f.calc_center_median().x) < half)],
                 context='FACES')
bmesh.ops.delete(bm, geom=list(lid_set), context='FACES')
bm.to_mesh(obj.data)
bm.free()
lid_me = obj.data.copy()
lid_bm.to_mesh(lid_me)
lid_bm.free()
lid = bpy.data.objects.new(name + '_lid', lid_me)
scene.collection.objects.link(lid)
obj.name = name
print('SPLIT body', len(obj.data.polygons), 'lid', len(lid.data.polygons))

# The hinge: the lid's rear bottom edge (Blender +y is the back), as glTF (x, y up, z front = -Blender y).
low = [v.co for v in lid.data.vertices if v.co.z < seam + 0.02 * height]
back_y = max(c.y for c in low)
bottom = min(v.co.z for v in lid.data.vertices)
hinge = {'pivot_gltf': [0.0, bottom, -back_y], 'height': height}
json.dump(hinge, open(os.path.join(work, 'hinge.json'), 'w'), indent=1)
print('HINGE', hinge)


def select_only(o):
    for x in scene.objects:
        x.select_set(x == o)
    bpy.context.view_layer.objects.active = o


def lods(base):
    made = [base]
    for level, ratio in enumerate(entry.get('lod_ratios', [0.5, 0.25, 0.12]), start=1):
        lod = base.copy()
        lod.data = base.data.copy()
        lod.name = f'{base.name}_LOD{level}'
        scene.collection.objects.link(lod)
        mod = lod.modifiers.new('dec', 'DECIMATE')
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
        select_only(lod)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        print('LOD', base.name, level, len(lod.data.polygons))
        made.append(lod)
    return made


for part, raw in ((obj, f'{name}_raw.glb'), (lid, f'{name}_lid_raw.glb')):
    group = lods(part)
    for o in scene.objects:
        o.select_set(o in group)
    bpy.context.view_layer.objects.active = part
    bpy.ops.export_scene.gltf(filepath=os.path.join(work, raw), use_selection=True, export_format='GLB',
                              export_yup=True, export_animations=False, export_attributes=False, export_extras=True,
                              export_image_format='AUTO')
    print('EXPORTED', raw, len(part.data.polygons))
