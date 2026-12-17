"""Thunder Bolt (object 13010, the Jarl's thrown war hammer) -> work/hammer_export.glb, installed as
engine/models/projectile_hammer.glb.

The Holy Hammer ground item (assets_source/engine/world_items/models/item_hammer3.glb, read only: a war hammer with a
round striking face and a curved beak, lying flat, haft along Blender Y with the head at +Y, the face at -X), re-posed
as a projectile:
- its vertices, split at every UV seam (about 440 islands for 3390 triangles), are welded into one closed surface;
- the haft's slight tilt (the item rests on its pommel and head) is straightened onto the flight axis;
- the head leads (-Y) with the face up and the beak down, so the end-over-end spin (axis: side) turns the head in its
  own plane;
- the origin is the balance point: the volume centroid with the head (above HEAD_START) counted at HEAD_DENSITY times
  the haft's density (a steel head on a banded haft);
- scaled so the flight extent is LENGTH world units (UNIT Blender units each).
The item's UV islands are too small to survive a collapse decimation (texels smear across seams, or cracks open when
the islands decimate apart), so the decimated copy (TRIANGLES) gets its own Smart UV layout and its three maps are
baked from the full item with Cycles, selected to active: base colour and metallic-roughness as the item's own
textures fed to emission, the normal map in tangent space (it keeps the item's normal detail and the shape the
decimation took off). Sizes: BAKE_SIZES.
Usage: blender --background --python build_hammer.py"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import projlib as pl  # noqa: E402

SOURCE = os.path.join(pl.REPO, 'assets_source', 'engine', 'world_items', 'models', 'item_hammer3.glb')
LENGTH = 125.0         # world units from pommel to head (the ground item lies 126.5 long)
UNIT = 0.01            # Blender units per world unit, as the other projectiles
TRIANGLES = 800
WELD = 1e-5            # source units (the item is 1.0 long)
HEAD_START = 0.285     # source Y where the head block starts (the haft runs through it)
HEAD_DENSITY = 3.0
BAKE_SIZES = {'base': 512, 'normal': 256, 'metal_rough': 256}
CAGE = 1.5 * UNIT      # bake rays start this far outside the decimated surface
REACH = 4.0 * UNIT


def weighted_centroid(bm):
    """Centroid of the closed surface's volume, the part above HEAD_START weighted by HEAD_DENSITY. Each side is
    integrated with tetrahedra from a point on the cut plane, so the open cut adds nothing (its tetrahedra are flat)."""
    cut = bm.copy()
    bmesh.ops.bisect_plane(cut, geom=cut.verts[:] + cut.edges[:] + cut.faces[:], plane_co=(0.0, HEAD_START, 0.0),
                           plane_no=(0.0, 1.0, 0.0))
    bmesh.ops.triangulate(cut, faces=cut.faces[:])
    origin = Vector((0.0, HEAD_START, 0.0))
    mass, moment = 0.0, Vector()
    parts = {}
    for face in cut.faces:
        a, b, c = (loop.vert.co - origin for loop in face.loops)
        volume = a.dot(b.cross(c)) / 6.0
        head = face.calc_center_median().y > HEAD_START
        weight = HEAD_DENSITY if head else 1.0
        mass += volume * weight
        moment += volume * weight * (origin + (a + b + c) / 4.0)
        parts[head] = parts.get(head, 0.0) + volume
    cut.free()
    print('VOLUME haft', round(parts.get(False, 0.0), 5), 'head', round(parts.get(True, 0.0), 5))
    return moment / mass


def section_centre(bm, low, high):
    points = [v.co for v in bm.verts if low <= v.co.y <= high]
    return Vector(((min(p.x for p in points) + max(p.x for p in points)) / 2.0,
                   (low + high) / 2.0,
                   (min(p.z for p in points) + max(p.z for p in points)) / 2.0))


def texture_nodes(material):
    """The glTF importer's image nodes by role: base (to the BSDF), normal (to a normal map node), metal_rough (to a
    channel split)."""
    roles = {}
    for node in material.node_tree.nodes:
        if node.type != 'TEX_IMAGE':
            continue
        targets = {link.to_node.type for output in node.outputs for link in output.links}
        if 'NORMAL_MAP' in targets:
            roles['normal'] = node
        elif targets & {'SEPARATE_COLOR', 'SEPRGB'}:
            roles['metal_rough'] = node
        else:
            roles['base'] = node
    return roles


def smooth(obj):
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    with bpy.context.temp_override(active_object=obj, selected_objects=[obj]):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40.0))


def bake(high, low, role, image):
    """Bake one map of the high item onto the low copy's UVs, into image."""
    low_tree = low.data.materials[0].node_tree
    target = low_tree.nodes.new('ShaderNodeTexImage')
    target.image = image
    low_tree.nodes.active = target
    high_material = high.data.materials[0]
    bsdf = next(n for n in high_material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    emission = None
    if role != 'normal':
        source = texture_nodes(high_material)[role]
        emission = high_material.node_tree.links.new(source.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = 1.0
    for obj in bpy.context.scene.objects:
        obj.select_set(obj in (high, low))
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(type='NORMAL' if role == 'normal' else 'EMIT', normal_space='TANGENT',
                        use_selected_to_active=True, cage_extrusion=CAGE, max_ray_distance=REACH, margin=4,
                        margin_type='EXTEND', use_clear=True)
    if emission is not None:
        high_material.node_tree.links.remove(emission)
        bsdf.inputs['Emission Strength'].default_value = 0.0
    low_tree.nodes.remove(target)


def main():
    pl.reset()
    bpy.ops.import_scene.gltf(filepath=SOURCE)
    high = next(o for o in bpy.context.scene.objects if o.type == 'MESH')
    high.data.transform(high.matrix_world)
    high.matrix_world = Matrix.Identity(4)
    high.name = 'HammerItem'
    high.data.materials[0].name = 'HammerItem'

    bm = bmesh.new()
    bm.from_mesh(high.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=WELD)
    print('WELDED verts', len(bm.verts), 'faces', len(bm.faces), 'open edges',
          sum(1 for e in bm.edges if not e.is_manifold))

    # The haft's axis: the pommel block's centre to the grip's (between the gold bands below the head).
    pommel = section_centre(bm, -0.5, -0.42)
    grip = section_centre(bm, 0.0, 0.2)
    axis = (grip - pommel).normalized()
    print('HAFT axis', [round(c, 4) for c in axis], 'tilt degrees',
          round(math.degrees(axis.angle(Vector((0.0, 1.0, 0.0)))), 2))
    bm.transform(axis.rotation_difference(Vector((0.0, 1.0, 0.0))).to_matrix().to_4x4())
    centre = weighted_centroid(bm)
    print('BALANCE', [round(c, 4) for c in centre])
    # Source X (face -X, beak +X) -> -Z (face up, beak down); source Y (head) -> -Y (flight); source Z -> -X.
    pose = Matrix(((0.0, 0.0, -1.0, 0.0), (0.0, -1.0, 0.0, 0.0), (-1.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0)))
    bm.transform(pose @ Matrix.Translation(-centre))
    extent = max(v.co.y for v in bm.verts) - min(v.co.y for v in bm.verts)
    bm.transform(Matrix.Scale(LENGTH * UNIT / extent, 4))
    bm.to_mesh(high.data)
    bm.free()
    if high.data.has_custom_normals:
        with bpy.context.temp_override(object=high, active_object=high):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    smooth(high)

    low = high.copy()
    low.data = high.data.copy()
    low.name = 'Hammer'
    bpy.context.scene.collection.objects.link(low)
    material = high.data.materials[0].copy()
    material.name = 'Hammer'
    low.data.materials[0] = material
    decimate = low.modifiers.new('Decimate', 'DECIMATE')
    decimate.ratio = min(1.0, TRIANGLES / max(len(low.data.polygons), 1))
    decimate.use_collapse_triangulate = True
    with bpy.context.temp_override(object=low, active_object=low):
        bpy.ops.object.modifier_apply(modifier=decimate.name)
    smooth(low)
    for obj in bpy.context.scene.objects:
        obj.select_set(obj == low)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60.0), island_margin=0.01, area_weight=0.0,
                             scale_to_bounds=True)
    bpy.ops.object.mode_set(mode='OBJECT')

    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 8
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 8
    nodes = texture_nodes(material)
    for role, size in BAKE_SIZES.items():
        old = nodes[role].image
        image = bpy.data.images.new(f'hammer_{role}', size, size, alpha=False)
        image.colorspace_settings.name = old.colorspace_settings.name
        print('BAKE', role, tuple(old.size), '->', size, old.colorspace_settings.name)
        bake(high, low, role, image)
        nodes[role].image = image

    bpy.data.objects.remove(high)
    ys = [v.co.y for v in low.data.vertices]
    xs = [v.co.x for v in low.data.vertices]
    zs = [v.co.z for v in low.data.vertices]
    print('BOUNDS x', round(min(xs) / UNIT, 1), round(max(xs) / UNIT, 1), 'y', round(min(ys) / UNIT, 1),
          round(max(ys) / UNIT, 1), 'z', round(min(zs) / UNIT, 1), round(max(zs) / UNIT, 1), 'LENGTH', LENGTH)
    pl.export(low, 'hammer', {'Hammer': {}})


main()
