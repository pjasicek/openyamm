"""Disposable AA proof for the house look and texture checks, with only Standing."""
from pathlib import Path
import bpy
p=Path(__file__).resolve().parents[1]
proof=p/'work/s3'
bpy.ops.wm.open_mainfile(filepath=str(p/'work/uv.blend'))
rig,=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
rig.animation_data_create()
rig.animation_data.action=bpy.data.actions['Standing']
rig.animation_data.action_slot=rig.animation_data.action.slots[0]
for part in ['body','head']:
    mat=bpy.data.materials[part]
    mat.use_nodes=True
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(proof/f'm372_aa_{part}.png'))
    shader=tree.nodes['Principled BSDF']
    shader.inputs['Roughness'].default_value=.85
    tree.links.new(tex.outputs[0],shader.inputs['Base Color'])
for a in list(bpy.data.actions):
    if a.name!='Standing':bpy.data.actions.remove(a)
bpy.ops.export_scene.gltf(filepath=str(proof/'standing.glb'),export_format='GLB',export_animations=True,
                          export_animation_mode='ACTIONS',export_frame_range=False,export_all_influences=False)
