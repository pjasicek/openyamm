"""Build a group of freshly broken basalt blocks for Cinder's molten banks. Run in background Blender."""
import math
from pathlib import Path

import bpy


KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
WORK = KIT / 'work/hh_hot_scoria'
WORK.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
stone = bpy.data.materials.new('Cinder fractured basalt')
stone.use_nodes = True
tree = stone.node_tree
bsdf = tree.nodes['Principled BSDF']
photos = REPO / 'assets_source/engine/terrain_materials/slag_crust/download'


def texture(name, linear):
    node = tree.nodes.new('ShaderNodeTexImage')
    node.image = bpy.data.images.load(str(photos / name))
    if linear:
        node.image.colorspace_settings.name = 'Non-Color'
    node.image.scale(1024, 1024)
    node.image.pack()
    return node.outputs['Color']


tree.links.new(texture('dark_rock_diff_2k.png', False), bsdf.inputs['Base Color'])
normal = tree.nodes.new('ShaderNodeNormalMap')
normal.inputs['Strength'].default_value = 0.75
tree.links.new(texture('dark_rock_nor_gl_2k.png', True), normal.inputs['Color'])
tree.links.new(normal.outputs['Normal'], bsdf.inputs['Normal'])
arm = tree.nodes.new('ShaderNodeSeparateColor')
tree.links.new(texture('dark_rock_arm_2k.png', True), arm.inputs['Color'])
tree.links.new(arm.outputs['Green'], bsdf.inputs['Roughness'])
bsdf.inputs['Metallic'].default_value = 0.0

# Centre, half-width, half-depth, height, rotation. One large tilted plate and its three broken-off fragments.
blocks = [(-0.24, 0.16, 1.08, 0.60, 0.93, -0.36), (0.56, -0.31, 0.76, 0.51, 0.56, 0.38),
          (0.85, 0.48, 0.39, 0.40, 0.43, -0.14), (-0.83, -0.59, 0.43, 0.32, 0.32, 0.19)]
for lod, (sides, strata) in enumerate([(16, [0, .16, .50, .76, 1]), (12, [0, .2, .65, 1]),
                                         (9, [0, .5, 1]), (6, [0, .5, 1])]):
    vertices, faces = [], []
    for part, (cx, cy, sx, sy, height, yaw) in enumerate(blocks):
        start = len(vertices)
        for depth in strata:
            for j in range(sides):
                a = 2 * math.pi * j / sides
                # Longer, flat fracture faces with chipped ends, following the same outline at each LOD.
                q = 1 + .094*math.cos(3*a + part) + .065*math.sin(5*a + 2*part)
                radial = (.78 + .24*math.sin(math.pi*depth) - .19*depth) * q
                xx = math.copysign(abs(math.cos(a))**.73, math.cos(a)) * sx * radial
                yy = math.copysign(abs(math.sin(a))**.73, math.sin(a)) * sy * radial
                z = height*depth * (1 + .20*xx/sx - .12*yy/sy + .045*math.cos(3*a+part))
                vertices.append((cx + xx*math.cos(yaw) - yy*math.sin(yaw) - .13*depth,
                                 cy + xx*math.sin(yaw) + yy*math.cos(yaw) + .08*depth, z))
        faces.append(tuple(start+j for j in reversed(range(sides))))
        for k in range(len(strata)-1):
            for j in range(sides):
                a = start + k*sides + j
                b = start + k*sides + (j+1) % sides
                faces.append((a, b, b+sides, a+sides))
        faces.append(tuple(start+(len(strata)-1)*sides+j for j in range(sides)))

    name = 'hh_hot_scoria' + (f'_LOD{lod}' if lod else '')
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(stone)
    mesh.update()
    uv = mesh.uv_layers.new(name='Rock strata')
    for face in mesh.polygons:
        n = face.normal
        top = abs(n.z) > max(abs(n.x), abs(n.y))
        for li in face.loop_indices:
            x, y, z = vertices[mesh.loops[li].vertex_index]
            u, v = (x, y) if top else (y, z) if abs(n.x) > abs(n.y) else (x, z)
            uv.data[li].uv = (u/1.35, v/1.35)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)

bpy.ops.export_scene.gltf(filepath=str(WORK / 'basalt.glb'), export_format='GLB', export_yup=True,
                          export_extras=True, export_animations=False)
