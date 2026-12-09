"""bpy helpers for lane P's decoration models (route B set pieces, boxes, first-version rows).

Conventions (P.md section 5): map units, origin at the bottom centre, the front toward Blender -Y (glTF +Z), Z up.
A decoration binding scales the model so that its height (glTF y extent) equals the binding's `height`, and places
the model's origin at the placement: geometry may float above the origin (the crown) and keeps its gap.
"""
import math
import os

import bpy
import bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, '..'))
EXPORT = os.path.join(PROJECT, 'export')
TEXTURES = os.path.join(PROJECT, 'textures')
# Lane T's finished pictures (kore/art/), read in place, never copied or changed.
KORE_ART = os.path.abspath(os.path.join(PROJECT, '..', '..', 'projects', 'web_world2', 'kore', 'art'))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def image(path):
    img = bpy.data.images.load(path, check_existing=True)
    return img


def material(name, color=(0.8, 0.8, 0.8, 1.0), base=None, emit=None, emit_color=None, emit_strength=1.0,
             roughness=0.8, metallic=0.0, blend=False, double=False, extras=None, alpha_from_base=False, tint=None):
    """`tint` (r, g, b): with a `base` picture, a multiply node between the picture and the shader, which the glTF
    exporter writes as the material's baseColorFactor (the picture itself is never changed)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if base:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = image(base)
        if tint:
            mix = nt.nodes.new('ShaderNodeMix')
            mix.data_type = 'RGBA'
            mix.blend_type = 'MULTIPLY'
            mix.inputs['Factor'].default_value = 1.0
            nt.links.new(tex.outputs['Color'], mix.inputs['A'])
            mix.inputs['B'].default_value = (*tint, 1.0)
            nt.links.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
        else:
            nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        if alpha_from_base:
            nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    if emit:
        etex = nt.nodes.new('ShaderNodeTexImage')
        etex.image = image(emit)
        nt.links.new(etex.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    elif emit_color:
        bsdf.inputs['Emission Color'].default_value = emit_color
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    if blend:
        try:
            m.surface_render_method = 'BLENDED'
        except (AttributeError, TypeError):
            m.blend_method = 'BLEND'
    m.use_backface_culling = not double
    for key, value in (extras or {}).items():
        m[key] = value
    return m


def mesh_object(name, verts, faces, uvs=None, mats=None, face_mats=None, smooth=False):
    """A mesh from lists; uvs: per face, a list of (u, v) per corner."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uvs is not None:
        layer = me.uv_layers.new(name='UVMap')
        k = 0
        for poly, fuv in zip(me.polygons, uvs):
            for i, li in enumerate(poly.loop_indices):
                layer.data[li].uv = fuv[i]
            k += 1
    for m in mats or []:
        me.materials.append(m)
    if face_mats:
        for poly, mi in zip(me.polygons, face_mats):
            poly.material_index = mi
    for poly in me.polygons:
        poly.use_smooth = smooth
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def box_object(name, x0, y0, z0, x1, y1, z1, mat, uv_scale=None):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    uv = [[(0, 0), (1, 0), (1, 1), (0, 1)]] * 6
    return mesh_object(name, v, f, uv, [mat])


def prism_object(name, sides, radius, z0, z1, mat, rot=None, caps=(True, True), uv_rep=1.0, open_mesh=False,
                 ry=None):
    rot = math.pi / sides if rot is None else rot
    ry = radius if ry is None else ry
    v, f, uv = [], [], []
    for z in (z0, z1):
        for i in range(sides):
            a = rot + 2 * math.pi * i / sides
            v.append((radius * math.cos(a), ry * math.sin(a), z))
    for i in range(sides):
        j = (i + 1) % sides
        f.append((i, j, sides + j, sides + i))
        uv.append([(i / sides * uv_rep, 0), ((i + 1) / sides * uv_rep, 0), ((i + 1) / sides * uv_rep, 1),
                   (i / sides * uv_rep, 1)])
    if caps[0] and not open_mesh:
        f.append(tuple(reversed(range(sides))))
        uv.append([(0.5 + 0.5 * math.cos(rot + 2 * math.pi * i / sides), 0.5 + 0.5 * math.sin(rot + 2 * math.pi * i / sides))
                   for i in reversed(range(sides))])
    if caps[1] and not open_mesh:
        f.append(tuple(sides + i for i in range(sides)))
        uv.append([(0.5 + 0.5 * math.cos(rot + 2 * math.pi * i / sides), 0.5 + 0.5 * math.sin(rot + 2 * math.pi * i / sides))
                   for i in range(sides)])
    return mesh_object(name, v, f, uv, [mat])


def triangulate_all():
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='SHORT_EDGE', ngon_method='BEAUTY')
        bm.to_mesh(ob.data)
        bm.free()


def tri_count():
    n = 0
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH':
            n += sum(len(p.vertices) - 2 for p in ob.data.polygons)
    return n


def export(name, out_dir=None):
    triangulate_all()
    out_dir = out_dir or EXPORT
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_apply=True,
                              export_yup=True, export_extras=True, export_animations=False)
    lo = [min(v.co[i] for ob in bpy.context.scene.objects if ob.type == 'MESH' for v in ob.data.vertices)
          for i in range(3)]
    hi = [max(v.co[i] for ob in bpy.context.scene.objects if ob.type == 'MESH' for v in ob.data.vertices)
          for i in range(3)]
    print(f'EXPORTED {path}: triangles {tri_count()}, x {lo[0]:.0f}..{hi[0]:.0f}, y {lo[1]:.0f}..{hi[1]:.0f}, '
          f'z {lo[2]:.0f}..{hi[2]:.0f}')
    return path
