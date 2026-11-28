"""Export a machine's rig and clips with its new paint. -- <model> <layout>
Materials: HM_<model>_Body (paint, region ramps), _Energy (paint + whole-material glow), _Dark (off state), _Hot
(cannon wind-up layers). The Bulwark's coupled cable mesh and Coupled_* clips are dropped (map 2's Bulwark walks).
Column/conduit gain an arc/link socket bone at their top."""
from pathlib import Path
import sys
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from machines import MODELS, PROJECT
from rigged_paint import set_uv

model, layout = sys.argv[sys.argv.index('--') + 1:][:2]
spec = MODELS[model]
work = PROJECT / 'work' / layout
maps = PROJECT / 'textures' / model
bpy.ops.wm.open_mainfile(filepath=str(work / 'rigged.blend'))
body, rig = bpy.data.objects[spec['mesh']], bpy.data.objects[spec['rig']]
for o in list(bpy.data.objects):
    if o not in (body, rig) and (o.type in ('MESH', 'EMPTY')):
        bpy.data.objects.remove(o, do_unlink=True)
for act in list(bpy.data.actions):
    if act.name.startswith('Coupled_'):
        bpy.data.actions.remove(act)
set_uv(body.data, work / 'layout.npz')

images = {}


def texture(nodes, name, colour=False):
    node = nodes.new('ShaderNodeTexImage')
    if name not in images:
        images[name] = bpy.data.images.load(str(maps / (name + '.png')))
        if not colour:
            images[name].colorspace_settings.name = 'Non-Color'
    node.image = images[name]
    return node.outputs['Color']


def material(kind):
    mat = bpy.data.materials.new(f'HM_{model}_{kind}')
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes.get('Principled BSDF')
    if kind in ('Body', 'Energy'):
        links.new(texture(nodes, 'base', True), shader.inputs['Base Color'])
        sep = nodes.new('ShaderNodeSeparateColor')
        links.new(texture(nodes, 'orm'), sep.inputs['Color'])
        links.new(sep.outputs['Green'], shader.inputs['Roughness'])
        links.new(sep.outputs['Blue'], shader.inputs['Metallic'])
        nm = nodes.new('ShaderNodeNormalMap')
        links.new(texture(nodes, 'normal'), nm.inputs['Color'])
        links.new(nm.outputs['Normal'], shader.inputs['Normal'])
    elif kind == 'Dark':
        shader.inputs['Base Color'].default_value = (0.025, 0.02, 0.03, 1)
        shader.inputs['Roughness'].default_value = 0.7
    else:
        shader.inputs['Base Color'].default_value = (0.3, 1.0, 0.1, 1)
    return mat


kinds = []
for slot in body.data.materials:
    n = slot.name
    kinds.append('Dark' if '_Dark' in n else 'Hot' if '_Hot' in n else 'Energy' if 'Energy' in n else 'Body')
order = [k for k in ('Body', 'Energy', 'Dark', 'Hot') if k in kinds]
remap = [order.index(k) for k in kinds]
old = np.zeros(len(body.data.polygons), np.int32)
body.data.polygons.foreach_get('material_index', old)
body.data.materials.clear()
for k in order:
    body.data.materials.append(material(k))
body.data.polygons.foreach_set('material_index', np.asarray(remap, np.int32)[old])
body.data.update()

socket = {'column': 'Socket_Arc', 'conduit': 'Socket_Link'}.get(model)
if socket:
    co = np.asarray([v.co[:] for v in body.data.vertices])
    world = np.asarray(body.matrix_world)
    co = co @ world[:3, :3].T + world[:3, 3]
    top = co[:, 2].max()
    near = co[co[:, 2] > top - 0.15]
    point = np.array([near[:, 0].mean(), near[:, 1].mean(), top + 0.05])
    bpy.context.view_layer.objects.active = rig
    for o in bpy.context.scene.objects:
        o.select_set(o == rig)
    bpy.ops.object.mode_set(mode='EDIT')
    inv = np.asarray(rig.matrix_world.inverted())
    local = inv[:3, :3] @ point + inv[:3, 3]
    eb = rig.data.edit_bones.new(socket)
    eb.head = local.tolist()
    eb.tail = (local + np.array([0, 0, 0.1])).tolist()
    eb.parent = rig.data.edit_bones['B_Root']
    eb.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')
    print('SOCKET', socket, np.round(point, 3))

standing = next(a for a in bpy.data.actions if a.name == 'Standing')
rig.animation_data.action = standing
if len(standing.slots):
    rig.animation_data.action_slot = standing.slots[0]
for o in bpy.context.scene.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(
    filepath=str(work / 'lod0.glb'), use_selection=True, export_format='GLB', export_yup=True,
    export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_step=1,
    export_skins=True, export_all_influences=False, export_attributes=False, export_morph=False,
    export_image_format='AUTO', export_reset_pose_bones=True, export_anim_slide_to_zero=True,
    export_materials='EXPORT')
print('EXPORTED', model, [a.name for a in bpy.data.actions], order)
