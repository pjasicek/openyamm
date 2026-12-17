"""The Dwarf Raider's mace (Maestro xm1032, coordinator 2026-12-11): a Blender variant of the Brute's warhammer
(build_hammer.py) without Meshy and without new masters: the same haft, rings, butt spike and grip origin (the hammer's
frame, the base axe's node Sword), with a flanged and spiked ball head and the leather wrap carried up the haft.

Head at HEAD_Z: an iron ball, six radial flanges (outer edges chamfered), six spikes between them on the equator and one on top, a collar ring
under it. Texture: the hammer's atlas (work/prop/hammer_atlas.png): the haft, rings and butt are projected as on the
hammer; the wrap above the hammer's grip repeats the grip's leather band (0.10-0.36 m); every head face takes the iron
of the hammer's domed face in the front master (a spherical projection about the ball's centre onto that disc).

Usage: tools/run_creature_blender.sh --token T <this> -- <prop_hammer dir> <raw glb> <hammer atlas png>,
       then python3 scripts/prop_lods.py <raw glb> <out glb>"""
import math
import sys

import bmesh
import bpy
from mathutils import Vector

REFS, OUT, ATLAS = [a for a in sys.argv[sys.argv.index('--') + 1:] if a != '--'][:3]
PX = 2048.0
CZ = 0.45                   # camera centre height in the masters
GRIP = 0.17                 # origin above the butt tip
HEAD_Z = 0.78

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
head = []
BALL_R = 0.058
bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=BALL_R, location=(0, 0, HEAD_Z))
head.append(bpy.context.object)
for k in range(6):
    a = k * math.pi / 3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(a) * 0.058, math.sin(a) * 0.058, HEAD_Z))
    f = bpy.context.object
    f.scale = (0.056, 0.012, 0.11)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bm = bmesh.new()      # chamfer the flange's outer face edges (+14 triangles a flange)
    bm.from_mesh(f.data)
    outer = [e for e in bm.edges if all(v.co.x > 0.02 for v in e.verts)]
    bmesh.ops.bevel(bm, geom=outer, offset=0.007, segments=1, affect='EDGES')
    bm.to_mesh(f.data)
    bm.free()
    f.rotation_euler = (0, 0, a)
    head.append(f)
for k in range(6):
    a = (k + 0.5) * math.pi / 3
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.013, radius2=0, depth=0.045,
                                    location=(math.cos(a) * (BALL_R + 0.016), math.sin(a) * (BALL_R + 0.016), HEAD_Z))
    c = bpy.context.object
    c.rotation_euler = (0, math.pi / 2, a)
    head.append(c)
bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.014, radius2=0, depth=0.05, location=(0, 0, HEAD_Z + BALL_R + 0.018))
head.append(bpy.context.object)
head.append(cylinder(0.024, HEAD_Z - BALL_R - 0.018, HEAD_Z - BALL_R + 0.004, 10))
parts.extend(head)
parts.append(cylinder(0.016, 0.07, HEAD_Z - 0.04, 8, cap=False))
parts.append(cylinder(0.0205, 0.10, 0.36, 8))
parts.append(cylinder(0.0195, 0.375, HEAD_Z - BALL_R - 0.018, 8, cap=False))   # the wrap up the haft
for z0, z1, r in ((0.355, 0.375, 0.022), (0.085, 0.105, 0.022), (0.05, 0.075, 0.02),
                  (HEAD_Z - BALL_R - 0.03, HEAD_Z - BALL_R - 0.018, 0.0215)):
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
centre = Vector((0, 0, HEAD_Z))
for f in bm.faces:
    c = f.calc_center_median()
    in_head = c.z > HEAD_Z - BALL_R - 0.02
    along_x = False
    for loop in f.loops:
        p = loop.vert.co
        if in_head:      # the hammer's domed iron face, front master disc at atlas (768, 150), radius about 50 px
            d = (p - centre)
            d = d / max(d.length, 1e-6)
            ax, ay = 768 + d.y * 48, 150 - d.z * 48
            loop[uv].uv = (ax / 1024, 1 - ay / 1024)
            continue
        z = p.z
        if 0.375 < z < HEAD_Z - BALL_R - 0.02 and (p.x * p.x + p.y * p.y) > 0.0175 ** 2:
            z = 0.11 + (z - 0.375) % 0.24          # the wrap above the grip: the grip's leather band again
        ix = 512 + p.x * PX
        iy = 1024 - (z - CZ) * PX
        loop[uv].uv = (ix / 1024 * 0.5, 1 - iy / 2048)
bm.to_mesh(ham.data)
bm.free()
for poly in ham.data.polygons:
    poly.use_smooth = True
ham.location = (0, 0, -GRIP)
bpy.ops.object.transform_apply(location=True)

mat = bpy.data.materials.new('Mace_A')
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
