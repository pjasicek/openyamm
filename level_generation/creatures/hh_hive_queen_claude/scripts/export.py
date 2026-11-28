"""Export the textured, rigged Queen with every clip (30 fps) to work/queen_raw.glb.

Args: <anim blend>. Materials: QueenBody (textures/queen_*: 2048 x 1536 colour), QueenHead (queen_head_*: 2048 x 512),
QueenLimb (limb_*, shared by the eight limbs), SacDead (the body's images; darker factor set after export). The body's
and head's UVs are rescaled from their shared square (body v 0..0.75, head v 0.75..1) to their own images.
The egg sac (vertices fully on the Sac bone) is copied into a dark non-emissive shell 1.2 % outside it on the SacDead
bone, which the clips keep at scale ~0 and grow in at death, so the sac's glow goes out (no per-clip emission)."""
import json
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]
T = os.path.join(HERE, 'textures')
HEAD_SHARE = 0.25
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, argv[0]))
mesh = bpy.data.objects['Queen']
rig = bpy.data.objects['Queen_Rig']
me = mesh.data
info = json.load(open(os.path.join(HERE, 'work', 'queen_rig.json')))
images = {}


def material(name, stem):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

    def node(file, cs):
        if file not in images:
            images[file] = bpy.data.images.load(os.path.join(T, file))
            images[file].colorspace_settings.name = cs
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = images[file]
        return n

    nt.links.new(node(f'{stem}_basecolor.png', 'sRGB').outputs['Color'], bsdf.inputs['Base Color'])
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(node(f'{stem}_normal.png', 'Non-Color').outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(node(f'{stem}_orm.png', 'Non-Color').outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    return mat


old = [p.material_index for p in me.polygons]
me.materials.clear()
for name, stem in (('QueenBody', 'queen'), ('QueenHead', 'queen_head'), ('QueenLimb', 'limb'), ('SacDead', 'queen')):
    me.materials.append(material(name, stem))
uvl = me.uv_layers['UVMap'].data
for p, m in zip(me.polygons, old):
    p.material_index = m
    for li in p.loop_indices:
        u, v = uvl[li].uv
        if m == 0:
            uvl[li].uv = (u, v / (1 - HEAD_SHARE))
        elif m == 1:
            uvl[li].uv = (u, (v - (1 - HEAD_SHARE)) / HEAD_SHARE)
# the dark death shell over the sac
gi = mesh.vertex_groups['Sac'].index
sac_v = {v.index for v in me.vertices if any(g.group == gi and g.weight > 0.99 for g in v.groups)}
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
faces = [f for f in bm.faces if f.material_index == 0 and all(v.index in sac_v for v in f.verts)]
ret = bmesh.ops.duplicate(bm, geom=faces)
new_faces = [g for g in ret['geom'] if isinstance(g, bmesh.types.BMFace)]
for f in new_faces:
    f.material_index = 3
new_verts = [g for g in ret['geom'] if isinstance(g, bmesh.types.BMVert)]
c = Vector(info['sac_centre'])
for v in new_verts:
    v.co = c + (v.co - c) * 1.012
bm.to_mesh(me)
me.update()
first = len(me.vertices) - len(new_verts)
for v in range(first, len(me.vertices)):
    mesh.vertex_groups['Sac'].remove([v])
    mesh.vertex_groups['SacDead'].add([v], 1.0, 'REPLACE')
print('OUT sac shell', len(faces), 'faces;', len(me.polygons), 'faces total', flush=True)
rig.animation_data_create()
rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
rig.animation_data.action = bpy.data.actions['Standing']
bpy.context.scene.frame_set(0)
bpy.context.scene.render.fps = 30
for o in bpy.data.objects:
    o.select_set(o in (mesh, rig))
bpy.context.view_layer.objects.active = rig
out = os.path.join(HERE, 'work', 'queen_raw.glb')
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_image_format='AUTO',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'queen_export.blend'))
print('OUT exported', out, flush=True)
