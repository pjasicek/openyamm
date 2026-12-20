"""The ruined arch over the shrine road, a walkable decoration: two stone pillars on a low threshold slab, the west one
whole under what is left of the lintel, the east one broken, and the fallen piece of the lintel beside it. Its own
collision mesh (the objects named collision_*) lets the party walk through the opening and up onto the slab, while
the pillars and the fallen stone stop it (devdocs/modding/TEXTURES_AND_PROPS.md, "Walkable decorations").

Modelled from nothing in Blender, headless, in the stones of the House of the Blood Moon: the game's MM7 dungeon wall
`twb2` and floor slab `tfb05` (their x4 masters in assets_source/worlds/mm7/textures_x4/).

    blender --background --factory-startup --python-exit-code 1 --python make_arch.py -- <out.glb>

Install it with tools/install_model.py --mod <mod> <out.glb> --decoration: the cook takes the collision_* objects out
of the drawn model and writes their polygons into the model's collision mesh.

Blender units are game units, Z up. Before the decoration's facing turns it, the opening runs north-south (along Y)
between the pillars at -x and +x, so a road running north-south passes through it.
"""
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy


def core_root():
    """The OpenYAMM checkout, as glb.core_root() finds it (Blender's Python lacks Pillow, which glb.py needs)."""
    example = Path(__file__).resolve().parents[1]
    candidates = [Path(os.environ['OPENYAMM'])] if os.environ.get('OPENYAMM') else []
    for candidate in candidates + [example.parents[2], example.parent / 'openyamm']:
        if (candidate / 'tools' / 'install_model.py').is_file():
            return candidate.resolve()
    raise SystemExit('cannot find the OpenYAMM checkout: set OPENYAMM=<core>')


TEXTURES = core_root() / 'assets_source' / 'worlds' / 'mm7' / 'textures_x4'
# Texel density as the game's own walls: a 128 x 256 texture over 128 x 256 units (the x4 master is 512 x 1024).
WALL_TILE = (128.0, 256.0)
# The slab's top as the dungeon's floors (`scale: 2` in studio/house/rooms.yml): 256 units a tile.
FLOOR_TILE = (256.0, 256.0)

# The pieces, in game units: [x_low, x_high], [y_low, y_high], [z_low, z_high].
SLAB = ((-416, 416), (-224, 224), (0, 24))
WEST_PILLAR = ((-336, -200), (-88, 88), (0, 480))
EAST_PILLAR = ((200, 336), (-88, 88), (0, 344))
# The broken east pillar's last stone, set back and askew on its top.
EAST_STUMP = ((216, 312), (-72, 40), (344, 408))
# What is left of the lintel: from the west pillar out over half the opening.
LINTEL = ((-360, 72), (-104, 104), (480, 576))
# The fallen piece: on the ground east of the east pillar, turned 24 degrees.
FALLEN = ((-150, 150), (-56, 56), (0, 96))
FALLEN_AT, FALLEN_TURN = (520, -150), math.radians(24)


def material(name, texture=None):
    """A textured material, or without texture a plain one (the collision meshes: never drawn, but check_winding.py
    reads every primitive's material)."""
    result = bpy.data.materials.new(name)
    if texture is None:
        return result
    result.use_nodes = True
    nodes = result.node_tree.nodes
    shader = next(node for node in nodes if node.type == 'BSDF_PRINCIPLED')
    image = nodes.new('ShaderNodeTexImage')
    image.image = bpy.data.images.load(str(TEXTURES / texture))
    result.node_tree.links.new(image.outputs['Color'], shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value = 0.92
    return result


def corners(box, turn=0.0, at=(0.0, 0.0)):
    """A box's eight corners, turned about its middle by `turn` and moved to `at`."""
    (x0, x1), (y0, y1), (z0, z1) = box
    cos, sin = math.cos(turn), math.sin(turn)
    points = []
    for z in (z0, z1):
        for y in (y0, y1):
            for x in (x0, x1):
                points.append((at[0] + x * cos - y * sin, at[1] + x * sin + y * cos, z))
    return points


def add_box(bm, box, turn=0.0, at=(0.0, 0.0), material_index=0):
    vertices = [bm.verts.new(point) for point in corners(box, turn, at)]
    for indices in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        face = bm.faces.new([vertices[index] for index in indices])
        face.material_index = material_index


def box_uvs(mesh, floor_material=None):
    """Each face mapped by its dominant axis, so the texture keeps its size on every face; the slab's top (material
    `floor_material`) in floor tiles."""
    layer = mesh.uv_layers.new(name='UVMap')
    for polygon in mesh.polygons:
        normal = polygon.normal
        axis = max(range(3), key=lambda index: abs(normal[index]))
        floor = floor_material is not None and polygon.material_index == floor_material
        for loop_index in polygon.loop_indices:
            point = mesh.vertices[mesh.loops[loop_index].vertex_index].co
            if axis == 2:
                tile = FLOOR_TILE if floor else (WALL_TILE[0], WALL_TILE[0])
                u, v = point.x / tile[0], point.y / tile[1]
            elif axis == 0:
                u, v = point.y / WALL_TILE[0], point.z / WALL_TILE[1]
            else:
                u, v = point.x / WALL_TILE[0], point.z / WALL_TILE[1]
            layer.data[loop_index].uv = (u, v)


def mesh_object(name, build, materials=(), floor_material=None):
    bm = bmesh.new()
    build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for entry in materials:
        mesh.materials.append(entry)
    if materials and materials[0].use_nodes:
        box_uvs(mesh, floor_material)
    result = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(result)
    return result


def drawn(bm):
    """The stones: the slab's top in the floor slab (material 1), everything else in the dungeon's wall stone."""
    vertices = [bm.verts.new(point) for point in corners(SLAB)]
    for indices, index in (((0, 2, 3, 1), 0), ((4, 5, 7, 6), 1), ((0, 1, 5, 4), 0), ((2, 6, 7, 3), 0),
                           ((0, 4, 6, 2), 0), ((1, 3, 7, 5), 0)):
        bm.faces.new([vertices[corner] for corner in indices]).material_index = index
    for box in (WEST_PILLAR, EAST_PILLAR, EAST_STUMP, LINTEL):
        add_box(bm, box)
    add_box(bm, FALLEN, FALLEN_TURN, FALLEN_AT)


def collision(bm):
    """Closed boxes with their normals out. The slab reaches 24 under the ground, so its sides are walls the party
    steps up (24 high) and its top a floor; the pillars and the fallen stone stop the party; the lintel and the stump
    stand over what the pillars already block."""
    add_box(bm, ((SLAB[0][0], SLAB[0][1]), SLAB[1], (-24, SLAB[2][1])))
    for box in (WEST_PILLAR, EAST_PILLAR):
        add_box(bm, (box[0], box[1], (-24, box[2][1])))
    add_box(bm, (FALLEN[0], FALLEN[1], (-24, FALLEN[2][1])), FALLEN_TURN, FALLEN_AT)


def main():
    output = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    stone = material('bloodmoon_isle_arch_stone', 'twb2.png')
    slab = material('bloodmoon_isle_arch_slab', 'tfb05.png')
    mesh_object('ruined_arch', drawn, (stone, slab), floor_material=1)
    mesh_object('collision_ruined_arch', collision, (material('collision'),))
    bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', export_apply=True, export_yup=True,
                              export_materials='EXPORT', export_image_format='AUTO')
    print('wrote', output)


main()
