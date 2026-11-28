"""The Crown Shield as static decoration models (DECISIONS H-85): a translucent red energy dome over the caldera and
the matching curtains for V-O's pass walls. Not BModels: a glTF BLEND material, emissive red hex cells
(art/textures/crown_shield/hh_shield.png, seamless, graded alpha), a slow crawl by `openyamm_uv_scroll`, no
backface culling so the far side shows through the near side.

Writes, under out/deco/ (install with tools/install_model.py ... --world hesper --root output/hesper_hive/root):
- hh_crown_shield.glb: the dome, base radius 12,800 (25 cells), 7,000 high, origin the base's centre on z = 0 (place
  at the caldera's middle at the rim's foot height; a uniform scale fits it to V-O's rim).
- hh_crown_curtain_s.glb (2,560 x 1,600) and hh_crown_curtain_w.glb (3,072 x 1,600): upright sheets, origin the
  bottom middle, the sheet in the model's x/z plane (turn it along V-O's wall line).

Opacity: the picture's alpha (0.16-0.95) times 0.22, so cell interiors are about 0.04-0.06 and the hex lines and
nodes about 0.2; emission 0.7: a faint red veil with bright nodes through which Hornholt and the ship read (l01, l08,
s1). At 0.38 and 1.6 (round 1) it washed near geometry orange (V-O round 3). Hex cells about 640 units across on the dome.
"""
import math
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'deco')
REPO = os.path.abspath(os.path.join(HERE, *['..'] * 7))
PIC = os.path.join(REPO, 'level_generation/projects/hesper_hive/art/textures/crown_shield/hh_shield.png')

RB, HD = 12800.0, 7000.0
RS = (RB * RB + HD * HD) / (2 * HD)
ZC = HD - RS
REPEAT = 1280.0       # world units per picture repeat (7 hexes across a repeat: cells ~180 wide in the picture)
ALPHA = 0.22
SCROLL = [0.012, 0.006]   # texture repeats per second: a slow crawl


def shield_picture():
    """hh_shield.png with its alpha scaled by ALPHA (the exporter keeps an image's alpha, not a node multiply)."""
    src = bpy.data.images.load(PIC)
    w, h = src.size
    px = list(src.pixels)
    for i in range(3, len(px), 4):
        px[i] *= ALPHA
    img = bpy.data.images.new('hh_crown_shield', w, h, alpha=True)
    img.pixels = px
    path = os.path.join(OUT, 'hh_crown_shield_tex.png')
    os.makedirs(OUT, exist_ok=True)
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    bpy.data.images.remove(src)
    return path


def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = False
    try:
        m.surface_render_method = 'BLENDED'
    except AttributeError:
        m.blend_method = 'BLEND'
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    img = bpy.data.images.load(shield_picture())
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = 0.7
    bsdf.inputs['Roughness'].default_value = 0.9
    m['openyamm_uv_scroll'] = SCROLL
    m['openyamm_specular'] = 0.0
    return m


def dome_mesh():
    # Rings by height; each band keeps one repeat count round both its edges (cells taper inside a band and the
    # pattern steps at the band lines, read as energy courses).
    zs = [0.0, 1200.0, 2400.0, 3500.0, 4500.0, 5400.0, 6150.0, 6700.0, HD]
    radius = [math.sqrt(max(RS * RS - (z - ZC) ** 2, 0.0)) for z in zs]
    sides = 96
    verts, faces, uvs = [], [], []
    arc = [0.0]
    for k in range(1, len(zs)):
        arc.append(arc[-1] + math.hypot(zs[k] - zs[k - 1], radius[k] - radius[k - 1]))
    for k in range(len(zs) - 1):
        r_mid = (radius[k] + radius[k + 1]) / 2
        reps = max(4, round(2 * math.pi * r_mid / REPEAT))
        top = k == len(zs) - 2
        base = len(verts)
        for i in range(sides + 1):
            a = 2 * math.pi * i / sides
            for kk in (k, k + 1):
                r = radius[kk]
                verts.append((r * math.cos(a), r * math.sin(a), zs[kk]))
                uvs.append((reps * i / sides, arc[kk] / REPEAT))
        for i in range(sides):
            a0, b0 = base + 2 * i, base + 2 * i + 1
            a1, b1 = base + 2 * (i + 1), base + 2 * (i + 1) + 1
            faces.append((a0, a1, b1) if top else (a0, a1, b1, b0))
    return verts, faces, uvs


def sheet_mesh(w, h):
    verts = [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)]
    uvs = [(-w / 2 / REPEAT * 2, 0), (w / 2 / REPEAT * 2, 0), (w / 2 / REPEAT * 2, h / REPEAT * 2),
           (-w / 2 / REPEAT * 2, h / REPEAT * 2)]
    return verts, [(0, 1, 2, 3)], uvs


def build(name, mesh_data, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    verts, faces, uvs = mesh_data
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            layer.data[li].uv = uvs[me.loops[li].vertex_index]
    me.materials.append(material('hh_crown_shield'))
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=False, export_extras=True,
                              export_apply=True)
    print('wrote', out, len(faces), 'faces')


def main():
    build('hh_crown_shield', dome_mesh(), os.path.join(OUT, 'hh_crown_shield.glb'))
    build('hh_crown_curtain_s', sheet_mesh(2560.0, 1600.0), os.path.join(OUT, 'hh_crown_curtain_s.glb'))
    build('hh_crown_curtain_w', sheet_mesh(3072.0, 1600.0), os.path.join(OUT, 'hh_crown_curtain_w.glb'))


main()
