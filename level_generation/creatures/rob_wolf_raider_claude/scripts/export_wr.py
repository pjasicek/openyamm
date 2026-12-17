"""Wolf Raider textured export with all actions (after rob_horned_demon_claude export_hd.py): materials WolfRaider_A
(body set, UVMap) and WolfRaiderHead_A (head set: HeadUV copied into UVMap on head faces). The floor is already at
model z = 0 (clips' lowest points 0.000), so no lift. The scimitar stays a separate prop GLB on the 'Sword' socket.
Args: <blend> <out glb>"""
import os
import sys

import bpy
import numpy as np

IN, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=IN)
TX = os.path.join(os.path.dirname(os.path.dirname(bpy.data.filepath)), 'textures')
body = bpy.data.objects['Body']
rig = body.parent
me = body.data
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o is not body:
        bpy.data.objects.remove(o)
nf = len(me.polygons)
hd = np.zeros(nf, np.int32)
me.attributes['head'].data.foreach_get('value', hd)
huv, buv = me.uv_layers['HeadUV'].data, me.uv_layers['UVMap'].data
for p in me.polygons:
    if hd[p.index]:
        for li in p.loop_indices:
            buv[li].uv = huv[li].uv
me.uv_layers.active = me.uv_layers['UVMap']
for n in [u.name for u in me.uv_layers if u.name != 'UVMap']:
    me.uv_layers.remove(me.uv_layers[n])


def material(name, base, normal, mr):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

    def tex(fname, cs):
        img = bpy.data.images.load(os.path.join(TX, fname), check_existing=True)
        img.colorspace_settings.name = cs
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = img
        return n
    nt.links.new(tex(base, 'sRGB').outputs['Color'], bsdf.inputs['Base Color'])
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(tex(normal, 'Non-Color').outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(tex(mr, 'Non-Color').outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    return mat


me.materials.clear()
me.materials.append(material('WolfRaider_A', 'wr_basecolor.png', 'wr_normal.png', 'wr_metal_rough_1k.png'))
me.materials.append(material('WolfRaiderHead_A', 'wr_head_basecolor.png', 'wr_head_normal.png',
                             'wr_head_metal_rough_1k.png'))
me.polygons.foreach_set('material_index', hd.tolist())
for a in [a.name for a in me.attributes if a.name in ('head', 'group', 'piece', 'graft_hand')]:
    me.attributes.remove(me.attributes[a])
bpy.context.view_layer.objects.active = body
for o in bpy.data.objects:
    o.select_set(o == body)
bpy.ops.object.shade_smooth()
body.name = 'WolfRaider'
me.name = 'WolfRaider'
if rig.animation_data:
    rig.animation_data.action = bpy.data.actions['Standing']
bpy.context.scene.frame_set(0)
for o in bpy.data.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_image_format='AUTO',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
print('EXPORTED', OUT, nf, 'faces; head', int(hd.sum()))
