"""Builds the content_walkable fixture's two decoration models in Blender, headless: a gatehouse with an arch and a
small wooden bridge, each with its collision mesh in nodes named collision_* (devdocs/modding/TEXTURES_AND_PROPS.md,
"Walkable decorations").

    tools/heavy.sh 16 blender --background --factory-startup --python-exit-code 1 \
        --python tests/scenarios/mods/fixtures/content_walkable/source/build_models.py -- <output folder>

writes <output folder>/fc_gatehouse.glb and fc_bridge.glb. Install each into the mod (the cook moves the collision
nodes into the model's collision mesh):

    python3 tools/install_model.py --mod tests/scenarios/mods/fixtures/content_walkable/fc_walkable \
        <output folder>/fc_gatehouse.glb --decoration

Blender units are game units (Z up). Textures are the game's own MM7 x4 masters (assets_source).
"""
import sys
from pathlib import Path

import bmesh
import bpy

ROOT = Path(__file__).resolve().parents[6]
TEXTURES = ROOT / "assets_source/worlds/mm7/textures_x4"
# The texture repeats every TILE_U units across and TILE_V units up (512 x 1024 masters).
TILE_U = 256.0
TILE_V = 512.0


def material(name, texture=None):
    """A textured material, or without texture a plain one (the collision meshes: never drawn, but check_winding.py
    reads every primitive's material)."""
    result = bpy.data.materials.new(name)
    if texture is None:
        return result
    result.use_nodes = True
    nodes = result.node_tree.nodes
    shader = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    image = nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(TEXTURES / texture))
    result.node_tree.links.new(image.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.9
    return result


def box_uvs(mesh):
    """Each face mapped by its dominant axis, so the texture keeps its size on every face."""
    layer = mesh.uv_layers.new(name="UVMap")
    for polygon in mesh.polygons:
        normal = polygon.normal
        axis = max(range(3), key=lambda index: abs(normal[index]))
        for loop_index in polygon.loop_indices:
            point = mesh.vertices[mesh.loops[loop_index].vertex_index].co
            if axis == 2:
                u, v = point.x / TILE_U, point.y / TILE_U
            elif axis == 0:
                u, v = point.y / TILE_U, point.z / TILE_V
            else:
                u, v = point.x / TILE_U, point.z / TILE_V
            layer.data[loop_index].uv = (u, v)


def add_box(bm, low, high):
    vertices = [bm.verts.new((x, y, z)) for z in (low[2], high[2]) for y in (low[1], high[1]) for x in (low[0], high[0])]
    for indices in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        bm.faces.new([vertices[index] for index in indices])


def add_prism(bm, profile, x_low, x_high):
    """A solid with this (y, z) profile (counter-clockwise seen from +X) between x_low and x_high."""
    left = [bm.verts.new((x_low, y, z)) for y, z in profile]
    right = [bm.verts.new((x_high, y, z)) for y, z in profile]
    bm.faces.new(list(reversed(left)))
    bm.faces.new(right)
    count = len(profile)
    for index in range(count):
        following = (index + 1) % count
        bm.faces.new([left[index], left[following], right[following], right[index]])


def mesh_object(name, build, materials=None):
    bm = bmesh.new()
    build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if materials:
        mesh.materials.append(materials)
        if materials.use_nodes:
            box_uvs(mesh)
    result = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(result)
    return result


def export(path):
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_apply=True, export_yup=True,
                              export_materials="EXPORT", export_image_format="AUTO")


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def gatehouse(output):
    """Two towers 350 wide and 600 high either side of an arch 300 wide and 420 high, 200 deep, with merlons on
    top (drawn only: nobody stands up there)."""
    clear()
    stone = material("fc_gatehouse_stone", "wall.png")

    def towers(bm):
        add_box(bm, (-500, -100, 0), (-150, 100, 600))
        add_box(bm, (150, -100, 0), (500, 100, 600))
        add_box(bm, (-150, -100, 420), (150, 100, 600))

    def drawn(bm):
        towers(bm)
        for x in range(-480, 480, 120):
            add_box(bm, (x, -100, 600), (x + 60, 100, 660))

    mesh_object("gatehouse", drawn, stone)
    mesh_object("collision_gatehouse", towers, material("collision"))
    export(output / "fc_gatehouse.glb")


def bridge(output):
    """A deck 320 wide and 600 long, 100 above the ground, with ramps 300 long at both ends and a rail 100 high on
    each side of the deck."""
    clear()
    wood = material("fc_bridge_wood", "hwr1wall.png")
    deck = [(-600, 0), (-300, 100), (300, 100), (600, 0)]

    def drawn(bm):
        add_prism(bm, [(-600, 0)] + deck[1:3] + [(600, 0)], -160, 160)
        for side in (-1, 1):
            for y in range(-300, 301, 150):
                add_box(bm, (side * 152 - 8, y - 8, 100), (side * 152 + 8, y + 8, 200))
            add_box(bm, (side * 152 - 8, -300, 184), (side * 152 + 8, 300, 200))

    def collision(bm):
        # Closed under the ground (z -20), so the deck is a solid and its sides are walls.
        add_prism(bm, [(-600, -20), (600, -20), (600, 0), (300, 100), (-300, 100), (-600, 0)][::-1], -160, 160)
        for side in (-1, 1):
            add_box(bm, (side * 152 - 8, -300, 100), (side * 152 + 8, 300, 200))

    mesh_object("bridge", drawn, wood)
    mesh_object("collision_bridge", collision, material("collision"))
    export(output / "fc_bridge.glb")


def main():
    output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    output.mkdir(parents=True, exist_ok=True)
    gatehouse(output)
    bridge(output)
    print("written:", output / "fc_gatehouse.glb", output / "fc_bridge.glb")


main()
