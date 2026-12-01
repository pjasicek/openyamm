"""Pre-paint UV gate input: work/uv_v1.blend's Body as a static GLB with two materials (body set, head set), each
primitive's UVs rescaled to its own square and a grey 1K image on each, for claude_shared/texture_quality.py.
Writes texturing/uv_gate.glb. Args: none"""
import bpy, os
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'uv_v1.blend'))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']
if rig.animation_data:
    rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
me = body.data
hs = np.zeros(len(me.polygons), np.int32); me.attributes['headset'].data.foreach_get('value', hs)
uvd = me.uv_layers['UVMap'].data
for p in me.polygons:
    du = 0.5 if hs[p.index] else 0.0
    for li in p.loop_indices:
        u, v = uvd[li].uv; uvd[li].uv = ((u - du) * 2, v * 2)
me.materials.clear()
for n in ('GateBody', 'GateHead'):
    img = bpy.data.images.new(n, 1024, 1024); img.generated_color = (0.5, 0.5, 0.5 if n == 'GateBody' else 0.6, 1)
    img.filepath_raw = os.path.join(HERE, 'texturing', f'{n}_1k.png'); img.file_format = 'PNG'; img.save()
    m = bpy.data.materials.new(n); m.use_nodes = True
    t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img.filepath_raw)
    m.node_tree.links.new(t.outputs['Color'], next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
    me.materials.append(m)
me.polygons.foreach_set('material_index', hs.tolist())
body.modifiers.clear(); body.parent = None
for o in bpy.data.objects:
    o.select_set(o == body)
bpy.context.view_layer.objects.active = body
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'texturing', 'uv_gate.glb'), use_selection=True, export_format='GLB',
                          export_skins=False, export_animations=False)
print('UVGATE exported')
