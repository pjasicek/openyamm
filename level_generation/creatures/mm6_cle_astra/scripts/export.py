"""Export sampled actions and bind geometry. Embed the same PNGs used by the preview, without baking the ramps."""
import sys
from pathlib import Path
import bpy

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parents[2] / 'tools'))
from build_actor_lods import read_glb, write_glb

work = P / 'work'
bpy.ops.wm.open_mainfile(filepath=str(work / 'stage4.blend'))
scene = bpy.context.scene
body, = [o for o in scene.objects if o.type == 'MESH']
assert body.name == 'Cleric'
assert body.parent.animation_data.action is None and all(b.use_deform for b in body.parent.data.bones)
assert scene.render.fps == 30
# The editor runs at 30 fps. Sample the half-frame contacts without changing playback time.
scene.render.fps = 60
for action in bpy.data.actions:
    end = action.frame_range[1]
    for curve in action.layers[0].strips[0].channelbag(action.slots[0]).fcurves:
        for point in curve.keyframe_points:
            point.co.x *= 2
        curve.update()
    assert action.frame_range[1] == 2 * end
scene.frame_set(0)
body.parent.name='Cleric_Rig'
out = work / 'actions.glb'
bpy.ops.export_scene.gltf(
    filepath=str(out), export_format='GLB', export_yup=True, export_materials='PLACEHOLDER',
    export_animation_mode='ACTIONS', export_frame_range=False, export_force_sampling=True,
    export_optimize_animation_size=False, export_def_bones=True, export_rest_position_armature=True)
doc, data = read_glb(out)
assert len(doc['animations']) == 9
for clip in doc['animations']:
    if clip['name'] in ('Attack','Cast'):
        clip['extras']=dict(impact_s={'Attack':.5333,'Cast':.5500}[clip['name']])
data = bytearray(data)
doc.update(materials=[], images=[], textures=[])
def texture(stem):
    png = (P / 'textures' / (stem + '.png')).read_bytes()
    data.extend(bytes(-len(data) % 4))
    doc['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=len(png)))
    data.extend(png)
    index = len(doc['images'])
    doc['images'].append(dict(name=stem, mimeType='image/png', bufferView=len(doc['bufferViews']) - 1))
    doc['textures'].append(dict(source=index))
    return dict(index=index)

mesh, = doc['meshes']
assert len(mesh['primitives']) == 2
for i, prim in enumerate(mesh['primitives']):
    assert doc['accessors'][prim['indices']]['count'] == (7798, 4202)[i] * 3
    stem = ('cle', 'cle_head')[i]
    prim['material'] = i
    doc['materials'].append(dict(
        name=('cle_a', 'cle_head')[i],
        pbrMetallicRoughness=dict(baseColorTexture=texture(stem + '_basecolor'),
                                  metallicRoughnessTexture=texture(stem + '_orm'), metallicFactor=1, roughnessFactor=1),
        normalTexture=texture(stem + '_normal'),
        extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0)))
write_glb(work / 'paint.glb', doc, data)
