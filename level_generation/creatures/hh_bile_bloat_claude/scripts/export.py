"""Export the textured, rigged Bile Bloat with every clip (30 fps) to work/bloat_raw.glb.

Args: none (reads work/bloat_uv.blend and textures/bloat_{basecolor,normal,orm}.png from compose.py).
One material `Bloat`, double-sided: after the burst the husk is an open, flattened bowl whose inside must draw
(the living sac is closed, so nothing else shows its back faces)."""
import os

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(HERE, 'textures')
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'bloat_uv.blend'))
mesh = bpy.data.objects['Bloat']
rig = bpy.data.objects['Bloat_Rig']
mat = bpy.data.materials.new('Bloat')
mat.use_nodes = True
mat.use_backface_culling = False
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')


def node(file, cs):
    img = bpy.data.images.load(os.path.join(T, file))
    img.colorspace_settings.name = cs
    n = nt.nodes.new('ShaderNodeTexImage')
    n.image = img
    return n


nt.links.new(node('bloat_basecolor.png', 'sRGB').outputs['Color'], bsdf.inputs['Base Color'])
nmap = nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(node('bloat_normal.png', 'Non-Color').outputs['Color'], nmap.inputs['Color'])
nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
sep = nt.nodes.new('ShaderNodeSeparateColor')
nt.links.new(node('bloat_orm.png', 'Non-Color').outputs['Color'], sep.inputs['Color'])
nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
mesh.data.materials.clear()
mesh.data.materials.append(mat)

# uv_atlas.unwrap welds coincident vertices, which re-joins the burst seams of bloat_build.py (744 triangles spanned
# two groups). Split them again by the face attribute `grp` (0 husk + tentacles, k >= 1 shard k, -1 loose plates)
# and give every shard vertex its shard bone alone; husk vertices drop any shard weight.
import bmesh
me = mesh.data
bm = bmesh.new()
bm.from_mesh(me)
gl = bm.faces.layers.int.get('grp')
assert gl is not None, 'face attribute grp missing'
cut = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0][gl] != e.link_faces[1][gl]]
cut += [e for e in bm.edges if len(e.link_faces) > 2]
bmesh.ops.split_edges(bm, edges=cut)
# A vertex still shared by faces of two groups (a cut ending inside a fan) is split per group fan.
bm.verts.ensure_lookup_table()
for v in list(bm.verts):
    groups = {f[gl] for f in v.link_faces}
    if len(groups) > 1:
        bmesh.ops.split_edges(bm, edges=[e for e in v.link_edges
                                          if len({f[gl] for f in e.link_faces}) > 1 or len(e.link_faces) < 2],
                              verts=[v], use_verts=True)
bm.verts.ensure_lookup_table()
vgrp = {}
mixed = 0
for f in bm.faces:
    for v in f.verts:
        if vgrp.setdefault(v.index, f[gl]) != f[gl]:
            mixed += 1
bm.to_mesh(me)
bm.free()
me.update()
shard_vg = {int(g.name.split('_')[1]): g for g in mesh.vertex_groups if g.name.startswith('Shard_')}
shard_idx = {g.index for g in shard_vg.values()}
husk = mesh.vertex_groups['Husk']
for v in me.vertices:
    g = vgrp.get(v.index, 0)
    if g >= 1:
        for el in list(v.groups):
            mesh.vertex_groups[el.group].remove([v.index])
        shard_vg[g].add([v.index], 1.0, 'REPLACE')
    elif g == 0:
        for el in list(v.groups):
            if el.group in shard_idx:
                mesh.vertex_groups[el.group].remove([v.index])
        if sum(el.weight for el in v.groups) < 1e-4:
            husk.add([v.index], 1.0, 'REPLACE')
print('OUT burst seams re-split:', len(cut), 'edges; vertices still mixed', mixed, '; verts', len(me.vertices), flush=True)
for name in ('orig', 'grp'):
    a = mesh.data.attributes.get(name)
    if a:
        mesh.data.attributes.remove(a)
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
out = os.path.join(HERE, 'work', 'bloat_raw.glb')
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_image_format='AUTO',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'bloat_export.blend'))
print('OUT exported', out, len(mesh.data.polygons), 'faces', flush=True)
