"""The Brute and Raider Goblins' flail (Maestro xm1073/xm1074), built in Blender without Meshy from L1's masters
(references_hd/prop_flail/: 01_profile and 02_front 1024x2048 at 2048 px per metre, butt at z 0, camera centred at
x 0, z 0.40; dimensions as rise_of_baa/scripts/l1_props_blender.py build_flail).

Two exports, both in the hand's frame (origin GRIP m above the butt, the handle along +Z here = +Y in the GLB, as the
base sword on node Sword):
- <handle glb>: the rigid handle (shaft, pommel, two copper bands below the grip and three under the cap, the cap the chain hangs from) as node Sword
  with Sword_LOD1-3 (collapse decimation); prop_lods.py turns it into the attachment layout. UVs: projected from the
  profile and front masters (work/prop/flail_atlas.png, prop_atlas.py), as the dwarf's hammer.
- <chain glb>: Link1, Link2, Link3 (alternating copper links) and Ball (iron ball with copper spikes), plus Ball_LOD
  (fewer segments, for the far LODs), each its own object at its rest place (the chain straight up from the cap);
  flail_graft.py skins them to new joints under Sword. UVs into work/prop/flail_chain_tex.png (flail_tex.py): the
  ball spherical into the left half, links and spikes onto a small copper patch of the right half.

Usage: tools/run_creature_blender.sh --token T <this> -- <prop dir> <handle glb> <chain glb> <atlas png> <chain png>"""
import math
import sys

import bmesh
import bpy
from mathutils import Vector

REFS, OUT_HANDLE, OUT_CHAIN, ATLAS, CHAIN_TEX = [a for a in sys.argv[sys.argv.index('--') + 1:] if a != '--'][:5]
PX = 2048.0
CZ = 0.40                   # camera centre height in the masters
GRIP = 0.15                 # origin above the butt (the base sword's pommel sits 0.137 below its origin)
CAP_Z = 0.455
LINKS = (0.49, 0.525, 0.56)
BALL_Z = 0.655
BALL_R = 0.072

bpy.ops.wm.read_factory_settings(use_empty=True)


def cylinder(r, z0, z1, n, cap=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=z1 - z0,
                                        end_fill_type='NGON' if cap else 'NOTHING')
    o = bpy.context.object
    o.location = (0, 0, (z0 + z1) / 2)
    return o


def sphere(r, z, seg, rings, zscale=1.0, centre=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r)
    o = bpy.context.object
    o.scale = (1, 1, zscale)
    o.location = centre if centre is not None else (0, 0, z)
    return o


def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.object
    o.name = o.data.name = name
    return o


def material(name, image):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(image)
    mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Metallic'].default_value = 0.0
    bsdf.inputs['Roughness'].default_value = 0.5
    return mat


def triangulate_uv(o, uv_of):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for loop in f.loops:
            loop[uv].uv = uv_of(f, loop.vert.co)
    bm.to_mesh(o.data)
    bm.free()
    for poly in o.data.polygons:
        poly.use_smooth = True


# ---- handle ---------------------------------------------------------------------------------------------------
# the grip (0.08-0.20 here, the base sword's -0.07..0.05 about the origin) is bare shaft of the base sword's radius
# (1.3 cm), so the fist closes round it as round the sword; the bands sit below and above the hand
parts = [cylinder(0.0135, 0.03, 0.44, 10, cap=False),
         sphere(0.026, 0.03, 10, 6, 0.8),
         sphere(0.024, CAP_Z, 10, 6, 0.7)]
for z in (0.05, 0.064, 0.40, 0.415, 0.43):
    parts.append(cylinder(0.02, z - 0.0055, z + 0.0055, 10))
handle = join(parts, 'Sword')


def handle_uv(f, p):
    if abs(f.normal.x) > 0.7:      # front master (camera on +X): image x from -Y... as the hammer
        ix, off = 512 + p.y * PX, 0.5
    else:                          # profile master (camera on -Y): image x from +X
        ix, off = 512 + p.x * PX, 0.0
    iy = 1024 - (p.z - CZ) * PX
    return (off + ix / 1024 * 0.5, 1 - iy / 2048)


triangulate_uv(handle, handle_uv)
handle.location = (0, 0, -GRIP)
bpy.ops.object.select_all(action='DESELECT')
handle.select_set(True)
bpy.context.view_layer.objects.active = handle
bpy.ops.object.transform_apply(location=True)
handle.data.materials.append(material('Flail_Handle', ATLAS))
for level, ratio in ((1, 0.6), (2, 0.35), (3, 0.2)):
    c = handle.copy()
    c.data = handle.data.copy()
    c.name = c.data.name = f'Sword_LOD{level}'
    bpy.context.scene.collection.objects.link(c)
    mod = c.modifiers.new('dec', 'DECIMATE')
    mod.ratio = ratio
    bpy.context.view_layer.objects.active = c
    bpy.ops.object.modifier_apply(modifier='dec')
    c.location = (5 * level, 0, 0)
for o in bpy.context.scene.objects:
    print('HANDLE MESH', o.name, len(o.data.polygons))
bpy.ops.export_scene.gltf(filepath=OUT_HANDLE, export_format='GLB', export_yup=True, export_apply=True,
                          export_animations=False, export_materials='EXPORT')
print('WROTE', OUT_HANDLE)

# ---- chain and ball -------------------------------------------------------------------------------------------
for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o)
chain_mat = material('Flail_Chain', CHAIN_TEX)


def copper_uv(f, p):
    """a small copper patch (right half, away from the patch's dark corner and highlight), varied a little"""
    return (0.70 + 0.15 * ((p.x * 37 + p.z * 11) % 1.0), 0.25 + 0.3 * ((p.y * 23 + p.z * 7) % 1.0))


for i, z in enumerate(LINKS):
    bpy.ops.mesh.primitive_torus_add(major_segments=6, minor_segments=4, major_radius=0.016, minor_radius=0.0055)
    o = bpy.context.object
    o.scale = (1, 1.45, 1)
    o.rotation_euler = (math.pi / 2, 0, 0 if i % 2 == 0 else math.pi / 2)
    o.location = (0, 0, z - GRIP)
    o = join([o], f'Link{i + 1}')
    triangulate_uv(o, copper_uv)
    o.data.materials.append(chain_mat)


def build_ball(name, seg, rings, n_spikes, spike_sides):
    centre = Vector((0, 0, BALL_Z - GRIP))
    objs = [sphere(BALL_R, 0, seg, rings, centre=centre)]
    golden = math.pi * (3 - math.sqrt(5))
    cones = []
    for i in range(16):
        y = 1 - 2 * (i + 0.5) / 16
        r = math.sqrt(1 - y * y)
        th = golden * i
        d = Vector((math.cos(th) * r, math.sin(th) * r, y))
        if d.z < -0.85:          # the chain enters at the bottom
            continue
        cones.append(d)
    step = max(len(cones) // n_spikes, 1)
    for d in cones[::step][:n_spikes]:
        bpy.ops.mesh.primitive_cone_add(vertices=spike_sides, radius1=0.016, radius2=0, depth=0.055)
        c = bpy.context.object
        c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        c.location = centre + d * (0.066 + 0.0275)
        objs.append(c)
    o = join(objs, name)

    def uv(f, p):
        q = Vector(p) - centre
        if (f.calc_center_median() - centre).length > BALL_R * 1.08:          # a spike's face
            return copper_uv(f, p)
        u = (math.atan2(q.y, q.x) / (2 * math.pi)) % 1.0
        v = math.acos(max(-1.0, min(1.0, q.z / max(q.length, 1e-9)))) / math.pi
        return (0.02 + 0.46 * u, 0.02 + 0.96 * v)
    triangulate_uv(o, uv)
    o.data.materials.append(chain_mat)
    return o


build_ball('Ball', 12, 7, 14, 5)
b = build_ball('Ball_LOD', 8, 5, 8, 4)
for o in bpy.context.scene.objects:
    print('CHAIN MESH', o.name, len(o.data.polygons))
bpy.ops.export_scene.gltf(filepath=OUT_CHAIN, export_format='GLB', export_yup=True, export_apply=True,
                          export_animations=False, export_materials='EXPORT')
print('WROTE', OUT_CHAIN)
