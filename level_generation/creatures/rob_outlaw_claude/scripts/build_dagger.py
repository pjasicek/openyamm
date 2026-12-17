"""The Outlaw's dagger (Maestro xm1208), built in Blender without Meshy from L1's profile masters
(references_hd/prop_dagger/01_profile.png and 02_front.png: 1024x2048, 4096 px per metre, pommel tip at z 0, the
camera centred at x 0, z 0.165; dimensions as rise_of_baa/scripts/l1_props_blender.py build_dagger, low-poly here).

Parts: the curved blade (sections along z, the centreline bending toward +x, spine on +x, a ridge at 60 % of the
width, the edge on the convex -x side), the gold guard bar with two ball ends, the grip, two gold rings, the pommel
ball and its cone. Texture: the two masters side by side in one 1024x1024 image (scripts/prop_atlas.py: profile left,
front right); each face is projected from the view it faces (normal mostly along X: the front master, the rest: the
profile). Frame here: Blender z up along the dagger, pommel tip at 0 (glTF: +Y up); fit_dagger.py places it on the
hand joints afterwards. LOD1-3 by collapse decimation.

Usage: tools/run_creature_blender.sh --token T <this> -- <atlas png> <raw glb>"""
import math
import sys

import bmesh
import bpy
from mathutils import Vector

ATLAS, OUT = [a for a in sys.argv[sys.argv.index('--') + 1:] if a != '--'][:2]
PX = 4096.0
CZ = 0.165

bpy.ops.wm.read_factory_settings(use_empty=True)
parts = []


def add(o):
    parts.append(o)
    return o


# blade (as L1's, 16 sections instead of 40)
z0, length, n = 0.122, 0.205, 16
verts, faces = [], []
for i in range(n + 1):
    t = i / n
    z = z0 + t * length
    xc = 0.034 * t * t
    w = 0.030 * (1 - t ** 1.8) + 0.0015
    th = 0.0016 * (1 - t) + 0.0002
    xs, xe = xc + 0.45 * w, xc - 0.55 * w
    xr = xs + 0.6 * (xe - xs)
    verts += [(xs, th, z), (xr, th * 0.9, z), (xe, 0.0, z), (xr, -th * 0.9, z), (xs, -th, z)]
for i in range(n):
    a, b = 5 * i, 5 * (i + 1)
    for k in range(5):
        k2 = (k + 1) % 5
        faces.append((a + k, a + k2, b + k2, b + k))
faces += [(0, 1, 2, 3, 4), (5 * n + 4, 5 * n + 3, 5 * n + 2, 5 * n + 1, 5 * n)]
me = bpy.data.meshes.new('blade')
me.from_pydata(verts, [], faces)
me.update()
blade = bpy.data.objects.new('blade', me)
bpy.context.scene.collection.objects.link(blade)
add(blade)

bpy.ops.mesh.primitive_cube_add(size=1, location=(0.004, 0, 0.114))
g = bpy.context.object
g.scale = (0.062, 0.012, 0.016)
add(g)
for s in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5, radius=0.0085, location=(0.004 + s * 0.031, 0, 0.114))
    add(bpy.context.object)
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.0105, depth=0.071, location=(0, 0, 0.0705))
add(bpy.context.object)
for z in (0.035, 0.104):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0105, minor_radius=0.0028, major_segments=8, minor_segments=4,
                                     location=(0, 0, z))
    add(bpy.context.object)
bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5, radius=0.0125, location=(0, 0, 0.028))
o = bpy.context.object
o.scale = (1, 1, 0.8)
add(o)
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.009, radius2=0, depth=0.026, location=(0, 0, 0.022 - 0.013))
o = bpy.context.object
o.rotation_euler = (math.pi, 0, 0)
add(o)

bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.join()
dag = bpy.context.object
dag.name = dag.data.name = 'Dagger'
bm = bmesh.new()
bm.from_mesh(dag.data)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bmesh.ops.triangulate(bm, faces=bm.faces[:])
uv = bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
    along_x = abs(f.normal.x) > 0.75
    for loop in f.loops:
        p = loop.vert.co
        if along_x:          # front master (camera on +X looking along -X): image x grows with +Y
            ix, off = 512 + p.y * PX, 0.5
        else:                # profile master (camera on -Y looking along +Y): image x grows with +X
            ix, off = 512 + p.x * PX, 0.0
        iy = 1024 - (p.z - CZ) * PX
        loop[uv].uv = (off + min(max(ix, 0.5), 1023.5) / 1024 * 0.5, 1 - min(max(iy, 0.5), 2047.5) / 2048)
bm.to_mesh(dag.data)
bm.free()
for poly in dag.data.polygons:
    poly.use_smooth = abs(poly.normal.y) < 0.95          # the blade flats stay flat

mat = bpy.data.materials.new('Dagger_A')
mat.use_nodes = True
bsdf = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image = bpy.data.images.load(ATLAS)
mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Metallic'].default_value = 0.0
bsdf.inputs['Roughness'].default_value = 0.45
dag.data.materials.append(mat)

for level, ratio in ((1, 0.6), (2, 0.35), (3, 0.2)):
    c = dag.copy()
    c.data = dag.data.copy()
    c.name = c.data.name = f'Dagger_LOD{level}'
    bpy.context.scene.collection.objects.link(c)
    mod = c.modifiers.new('dec', 'DECIMATE')
    mod.ratio = ratio
    bpy.context.view_layer.objects.active = c
    bpy.ops.object.modifier_apply(modifier='dec')
    c.location = (5 * level, 0, 0)
for o in bpy.context.scene.objects:
    print('MESH', o.name, len(o.data.polygons))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=True,
                          export_animations=False, export_materials='EXPORT')
print('WROTE', OUT)
