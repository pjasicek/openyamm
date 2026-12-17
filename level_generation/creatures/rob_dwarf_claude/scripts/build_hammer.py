"""The Dwarf's warhammer (Maestro xm1031), built in Blender without Meshy from L1's profile masters
(references_hd/prop_hammer/01_profile.png and 02_front.png: 1024x2048, 2048 px per metre, butt tip at z 0, the
camera centred at x 0, z 0.45; dimensions as rise_of_baa/scripts/l1_props_blender.py build_hammer).

Low-poly parts (LOD0 under 600 triangles): square socket block, a boss on each flat side, two rounded faces (collar
ring, drum, domed end) along X, iron shaft, leather grip, three rings, butt spike. Texture: the two masters side by
side in one 1024x1024 image (profile left, front right); each face is projected from the view it faces (faces whose
normal runs along X, the hammer faces and their ends, from the front master; every other face from the profile).
Frame (the base axe mm7_m190_axe.glb on node Sword): shaft along +Z here (+Y in the GLB), the head's faces along
+-X as the axe's blades, the origin GRIP m above the butt tip (the axe's hand sits 0.113 m above its butt; the
leather grip runs 0.10-0.36 m, the fist at its lower part). LOD1-3 by collapse decimation.

Usage: python3 scripts/prop_atlas.py <prop dir> <atlas png>, then\n       tools/run_creature_blender.sh --token T <this> -- <prop_hammer dir> <raw glb> <atlas png>,\n       then python3 scripts/prop_lods.py <raw glb> <out glb>"""
import math
import sys

import bmesh
import bpy
from mathutils import Vector

REFS, OUT, ATLAS = [a for a in sys.argv[sys.argv.index('--') + 1:] if a != '--'][:3]
PX = 2048.0
CZ = 0.45                   # camera centre height in the masters
GRIP = 0.17                 # origin above the butt tip
HEAD_Z = 0.80

bpy.ops.wm.read_factory_settings(use_empty=True)


def cylinder(r, z0, z1, n, axis='Z', centre=(0.0, 0.0, 0.0), cap=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=z1 - z0,
                                        end_fill_type='NGON' if cap else 'NOTHING')
    o = bpy.context.object
    c = Vector(centre)
    if axis == 'Z':
        o.location = c + Vector((0, 0, (z0 + z1) / 2))
    elif axis == 'X':
        o.rotation_euler = (0, math.pi / 2, 0)
        o.location = c + Vector(((z0 + z1) / 2, 0, 0))
    else:
        o.rotation_euler = (math.pi / 2, 0, 0)
        o.location = c + Vector((0, (z0 + z1) / 2, 0))
    return o


def dome(r, x0, sign, n, depth):
    """a flattened hemisphere closing a drum at x0, bulging by depth along sign*X"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n, ring_count=6, radius=r)
    o = bpy.context.object
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x * sign < -1e-6], context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    o.scale = (depth / r, 1, 1)
    o.location = (x0, 0, HEAD_Z)
    return o


parts = []
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, HEAD_Z))
blk = bpy.context.object
blk.scale = (0.085, 0.075, 0.095)
parts.append(blk)
for s in (-1, 1):
    parts.append(cylinder(0.024, 0, 0.014, 8, 'Y', (0, s * 0.0375 + (0 if s > 0 else -0.014), HEAD_Z)))
for s in (-1, 1):
    parts.append(cylinder(0.058, 0, 0.012, 12, 'X', (s * 0.0425 + (0 if s > 0 else -0.012), 0, HEAD_Z)))
    parts.append(cylinder(0.052, 0, 0.055, 12, 'X', (s * 0.054 + (0 if s > 0 else -0.055), 0, HEAD_Z), cap=False))
    parts.append(dome(0.052, s * 0.109, s, 12, 0.022))
parts.append(cylinder(0.016, 0.07, HEAD_Z - 0.04, 8, cap=False))
parts.append(cylinder(0.0205, 0.10, 0.36, 8))
for z0, z1, r in ((0.355, 0.375, 0.022), (0.085, 0.105, 0.022), (0.05, 0.075, 0.02),
                  (HEAD_Z + 0.0475, HEAD_Z + 0.06, 0.0215)):
    parts.append(cylinder(r, z0, z1, 8))
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.018, radius2=0, depth=0.05, location=(0, 0, 0.025))
cone = bpy.context.object
cone.rotation_euler = (math.pi, 0, 0)
parts.append(cone)

bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.join()
ham = bpy.context.object
ham.name = 'Sword'
ham.data.name = 'Sword'
bm = bmesh.new()
bm.from_mesh(ham.data)
bmesh.ops.triangulate(bm, faces=bm.faces[:])
uv = bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
    along_x = abs(f.normal.x) > 0.7 and abs(f.calc_center_median().x) > 0.045
    for loop in f.loops:
        p = loop.vert.co
        if along_x:      # front master (camera on +X looking along -X): image x grows with -Y... as rendered
            ix = 512 + p.y * PX
            off = 0.5
        else:            # profile master (camera on -Y looking along +Y): image x grows with +X
            ix = 512 + p.x * PX
            off = 0.0
        iy = 1024 - (p.z - CZ) * PX
        loop[uv].uv = (off + ix / 1024 * 0.5, 1 - iy / 2048)
bm.to_mesh(ham.data)
bm.free()
for poly in ham.data.polygons:
    poly.use_smooth = True
ham.location = (0, 0, -GRIP)
bpy.ops.object.transform_apply(location=True)

mat = bpy.data.materials.new('Hammer_A')
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image = bpy.data.images.load(ATLAS)
mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Metallic'].default_value = 0.0
bsdf.inputs['Roughness'].default_value = 0.55
ham.data.materials.append(mat)

# LOD1-3: collapse decimation of copies (named Sword_LOD<N>); the export step links them as openyamm_lods
for level, ratio in ((1, 0.6), (2, 0.35), (3, 0.2)):
    c = ham.copy()
    c.data = ham.data.copy()
    c.name = c.data.name = f'Sword_LOD{level}'
    bpy.context.scene.collection.objects.link(c)
    mod = c.modifiers.new('dec', 'DECIMATE')
    mod.ratio = ratio
    bpy.context.view_layer.objects.active = c
    bpy.ops.object.modifier_apply(modifier='dec')
    c.location = (5 * level, 0, 0)     # apart in the scene; the export step drops these nodes
for o in bpy.context.scene.objects:
    print('MESH', o.name, len(o.data.polygons))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=True,
                          export_animations=False, export_materials='EXPORT')
print('WROTE', OUT)
