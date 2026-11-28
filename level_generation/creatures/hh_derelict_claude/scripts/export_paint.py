"""Export unchanged Ancient actor clips and attachments with the grafts and their new PBR paint."""

from pathlib import Path
import sys
import bpy

p = Path(__file__).resolve().parents[1]
model, layout, name, rig_name = sys.argv[sys.argv.index('--') + 1 :]
work = p / 'work' / layout
maps = p / 'textures' / model
bpy.ops.wm.open_mainfile(filepath=str(work / 'rigged.blend'))
body, rig = bpy.data.objects[name], bpy.data.objects[rig_name]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rigged_paint import remove_isolated_graft_faces, set_uv

set_uv(body.data, work / 'layout.npz')
remove_isolated_graft_faces(body.data)
mat = bpy.data.materials.new('HH_Ancient')
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links
shader = nodes.get('Principled BSDF')


def texture(name, colour=False):
    node = nodes.new('ShaderNodeTexImage')
    node.image = bpy.data.images.load(str(maps / (name + '.png')))
    if not colour:
        node.image.colorspace_settings.name = 'Non-Color'
    return node.outputs['Color']


links.new(texture('base', True), shader.inputs['Base Color'])
separate = nodes.new('ShaderNodeSeparateColor')
links.new(texture('orm'), separate.inputs['Color'])
links.new(separate.outputs['Green'], shader.inputs['Roughness'])
links.new(separate.outputs['Blue'], shader.inputs['Metallic'])
normal = nodes.new('ShaderNodeNormalMap')
links.new(texture('normal'), normal.inputs['Color'])
links.new(normal.outputs['Normal'], shader.inputs['Normal'])
body.data.materials.clear()
body.data.materials.append(mat)
for face in body.data.polygons:
    face.material_index = 0
parts = [body, rig]
if model == 'drone':
    thrust = bpy.data.objects['HDR_Thrust']
    glow = bpy.data.materials.new('HH_DroneThrust')
    glow.use_nodes = True
    shader = glow.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (0.05, 0.36, 0.84, 1)
    shader.inputs['Emission Color'].default_value = (0.08, 0.52, 1, 1)
    shader.inputs['Emission Strength'].default_value = 1.2
    thrust.data.materials.clear()
    thrust.data.materials.append(glow)
    parts.append(thrust)
standing = next(a for a in bpy.data.actions if a.name.lower() == 'standing')
rig.animation_data.action = standing
if len(standing.slots):
    rig.animation_data.action_slot = standing.slots[0]
for obj in bpy.context.scene.objects:
    obj.select_set(obj in parts)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(
    filepath=str(work / 'lod0.glb'),
    use_selection=True,
    export_format='GLB',
    export_yup=True,
    export_animations=True,
    export_animation_mode='ACTIONS',
    export_force_sampling=True,
    export_frame_step=1,
    export_skins=True,
    export_all_influences=False,
    export_attributes=False,
    export_morph=False,
    export_image_format='AUTO',
    export_reset_pose_bones=True,
    export_anim_slide_to_zero=True,
    export_materials='EXPORT',
)
