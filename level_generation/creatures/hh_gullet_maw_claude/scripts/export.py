"""Export the textured, rigged model with every clip (30 fps) to work/<model>_raw.glb.

Args: <uv blend> <mesh> <rig> <model> <glow-on bone> <glow-off bone> <dead material>
The glowing piece (vertices fully on the glow-on bone: the Maw's throat cone, the Ganglion's knot) is duplicated into a
dark, non-emissive copy on the glow-off bone with its own material; the clips swap them by scale at death, so the
glow goes out (the engine has no per-clip emission control). Materials: <Model> (base colour 2K, normal and ORM 1K
from compose.py) and the dead copy's material (the same images; its darker factor is set after export)."""
import os
import sys

import bpy
import bmesh
from mathutils import Matrix

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]
blend, mesh_name, rig_name, model, glow_on, glow_off, dead_name = argv[:7]
T = os.path.join(HERE, 'textures')
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, blend))
mesh = bpy.data.objects[mesh_name]
rig = bpy.data.objects[rig_name]
me = mesh.data
images = {}


def material(name):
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

    nt.links.new(node(f'{model}_basecolor.png', 'sRGB').outputs['Color'], bsdf.inputs['Base Color'])
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(node(f'{model}_normal.png', 'Non-Color').outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(node(f'{model}_orm.png', 'Non-Color').outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    return mat


main_name = model.capitalize() if model != 'maw' else 'Maw'
me.materials.clear()
me.materials.append(material(main_name))
me.materials.append(material(dead_name))
for p in me.polygons:
    p.material_index = 0
# Duplicate the glow piece onto the glow-off bone.
gi_on = mesh.vertex_groups[glow_on].index
gi_off = mesh.vertex_groups[glow_off].index
on_verts = {v.index for v in me.vertices if any(g.group == gi_on and g.weight > 0.99 for g in v.groups)}
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
faces = [f for f in bm.faces if all(v.index in on_verts for v in f.verts)]
ret = bmesh.ops.duplicate(bm, geom=faces)
new_faces = [g for g in ret['geom'] if isinstance(g, bmesh.types.BMFace)]
for f in new_faces:
    f.material_index = 1
new_verts = [g for g in ret['geom'] if isinstance(g, bmesh.types.BMVert)]
# A small inward offset (0.6 %) so no LOD weld merges the copy with the live piece.
centre = rig.data.bones[glow_off].head_local
for v in new_verts:
    v.co = centre + (v.co - centre) * 0.994
bm.to_mesh(me)
me.update()
n_new = len(new_verts)
first_new = len(me.vertices) - n_new
for v in range(first_new, len(me.vertices)):
    mesh.vertex_groups[glow_on].remove([v])
    mesh.vertex_groups[glow_off].add([v], 1.0, 'REPLACE')
print('OUT glow piece', len(faces), 'faces duplicated;', len(me.polygons), 'faces total', flush=True)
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
out = os.path.join(HERE, 'work', f'{model}_raw.glb')
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_image_format='AUTO',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', f'{model}_export.blend'))
print('OUT exported', out, flush=True)
