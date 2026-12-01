"""Tangent-space normal map (1K, glTF +y up) from textures/beholderbat_height.png (compose.py: cap striations,
membrane wrinkles, bone rings, raised veins) through a Bump node, Cycles NORMAL bake on work/anim_base.blend at rest.
The blend is not saved. Writes textures/beholderbat_normal_1k.png."""
import bpy, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(HERE, 'textures')
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'anim_base.blend'))
rig = bpy.data.objects['Bat_Rig']
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
mesh = bpy.data.objects['Bat']
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
mat = bpy.data.materials.new('bake'); mat.use_nodes = True; nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
hi = bpy.data.images.load(os.path.join(T, 'beholderbat_height.png')); hi.colorspace_settings.name = 'Non-Color'
hn = nt.nodes.new('ShaderNodeTexImage'); hn.image = hi; hn.interpolation = 'Cubic'
bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 1.0
bump.inputs['Distance'].default_value = 0.0012
nt.links.new(hn.outputs['Color'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
out = bpy.data.images.new('nrm', 1024, 1024, alpha=False, float_buffer=False); out.colorspace_settings.name = 'Non-Color'
on = nt.nodes.new('ShaderNodeTexImage'); on.image = out; nt.nodes.active = on
mesh.data.materials.clear(); mesh.data.materials.append(mat)
for o in bpy.data.objects:
    o.select_set(o == mesh)
bpy.context.view_layer.objects.active = mesh
sc.render.bake.margin = 8; sc.render.bake.use_selected_to_active = False
sc.render.bake.normal_space = 'TANGENT'
bpy.ops.object.bake(type='NORMAL')
out.filepath_raw = os.path.join(T, 'beholderbat_normal_1k.png'); out.file_format = 'PNG'; out.save()
print('NORMAL baked')
