"""Export a composed rigid Kore body (lane C), inside Blender, from its layout's rigged.blend:

    import rigid_export; rigid_export.main(project, layout, mesh, rig, painted, flat, out)

`painted`: the material name that takes textures/base.png, orm.png and normal.png. `flat`: {material name: (rgb,
emission strength)} for untextured materials (an eye lens: base colour and emissive the same colour). The layout's
NLA tracks (the clips, muted for the layout and bake steps) are unmuted and exported as animations by track name,
every frame sampled. Writes `out` (usually work/<layout>/lod0.glb).
"""
from pathlib import Path

import bpy


def _texture(nodes, path, colour):
    node = nodes.new('ShaderNodeTexImage')
    node.image = bpy.data.images.load(str(path))
    if not colour:
        node.image.colorspace_settings.name = 'Non-Color'
    return node.outputs['Color']


def _painted(name, maps):
    mat = bpy.data.materials.new(name)
    try:
        mat.use_nodes = True
    except (AttributeError, TypeError):
        pass
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    links.new(_texture(nodes, maps / 'base.png', True), shader.inputs['Base Color'])
    separate = nodes.new('ShaderNodeSeparateColor')
    links.new(_texture(nodes, maps / 'orm.png', False), separate.inputs['Color'])
    links.new(separate.outputs['Green'], shader.inputs['Roughness'])
    links.new(separate.outputs['Blue'], shader.inputs['Metallic'])
    normal_map = nodes.new('ShaderNodeNormalMap')
    links.new(_texture(nodes, maps / 'normal.png', False), normal_map.inputs['Color'])
    links.new(normal_map.outputs['Normal'], shader.inputs['Normal'])
    return mat


def _flat(name, rgb, emission):
    mat = bpy.data.materials.new(name)
    try:
        mat.use_nodes = True
    except (AttributeError, TypeError):
        pass
    shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Roughness'].default_value = 0.3
    if emission > 0:
        shader.inputs['Emission Color'].default_value = (*rgb, 1)
        shader.inputs['Emission Strength'].default_value = emission
    return mat


def main(project, layout, mesh, rig, painted, flat, out):
    project = Path(project)
    bpy.ops.wm.open_mainfile(filepath=str(project / 'work' / layout / 'rigged.blend'))
    body, armature = bpy.data.objects[mesh], bpy.data.objects[rig]
    for obj in list(bpy.data.objects):
        if obj.type == 'MESH' and obj not in (body,):
            bpy.data.objects.remove(obj, do_unlink=True)
    maps = project / 'textures'
    for index, slot in enumerate(list(body.data.materials)):
        name = slot.name
        slot.name = name + '_old'          # frees the name for the new material, which the GLB must carry
        if name == painted:
            mat = _painted(name, maps)
        elif name in flat:
            mat = _flat(name, *flat[name])
        else:
            raise ValueError(f'material {name} is neither painted nor flat')
        body.data.materials[index] = mat
    if armature.animation_data:
        armature.animation_data.action = None
        for track in armature.animation_data.nla_tracks:
            track.mute = False
    for pb in armature.pose.bones:
        pb.matrix_basis.identity()
    for obj in bpy.context.scene.objects:
        obj.select_set(obj in (body, armature) or obj.parent == armature)
    bpy.context.view_layer.objects.active = armature
    bpy.ops.export_scene.gltf(filepath=str(out), use_selection=True, export_format='GLB', export_yup=True,
                              export_skins=True, export_animations=True, export_extras=True,
                              export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_frame_step=1,
                              export_all_influences=False, export_morph=False, export_reset_pose_bones=True,
                              export_materials='EXPORT', export_image_format='AUTO')
    print('EXPORTED', out, [slot.name for slot in body.data.materials])
