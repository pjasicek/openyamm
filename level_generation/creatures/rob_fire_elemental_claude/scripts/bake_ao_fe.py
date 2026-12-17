"""Short-range AO of the body (mesh frame, Meshy's A-pose) on its UVs, Cycles CPU, plus a static GLB of the body for
gutter_fill.py. Usage: run_creature_blender.sh ... bake_ao_fe.py -- <blend> <out ao png> <out body glb>
[reach in mesh units, default 0.02 (about 4 cm on the 2.19 m figure)] [size 2048]"""
import bpy, sys

args = sys.argv[sys.argv.index('--') + 1:]
blend, out, glb = args[:3]
reach = float(args[3]) if len(args) > 3 else 0.02
size = int(args[4]) if len(args) > 4 else 2048
bpy.ops.wm.open_mainfile(filepath=blend)
mesh = bpy.data.objects['Body']
for o in bpy.data.objects:
    o.select_set(o == mesh)
bpy.context.view_layer.objects.active = mesh
dup = mesh.copy(); dup.data = mesh.data.copy(); dup.modifiers.clear(); dup.parent = None
dup.matrix_world = mesh.matrix_world; dup.data.materials.clear()
bpy.context.scene.collection.objects.link(dup)
for o in bpy.data.objects:
    o.select_set(o == dup)
bpy.context.view_layer.objects.active = dup
bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_format='GLB', export_yup=True, export_skins=False,
                          export_animations=False, export_materials='NONE', export_attributes=False)
bpy.data.objects.remove(dup)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 96
if sc.world is None:
    sc.world = bpy.data.worlds.new('w')
sc.world.light_settings.distance = reach
img = bpy.data.images.new('ao', size, size, alpha=False, float_buffer=False)
mat = bpy.data.materials.new('bake'); mat.use_nodes = True
node = mat.node_tree.nodes.new('ShaderNodeTexImage'); node.image = img; mat.node_tree.nodes.active = node
mesh.modifiers.clear()
mesh.data.materials.clear(); mesh.data.materials.append(mat)
for o in bpy.data.objects:
    o.select_set(o == mesh)
bpy.context.view_layer.objects.active = mesh
sc.render.bake.margin = 8
bpy.ops.object.bake(type='AO')
img.filepath_raw = out; img.file_format = 'PNG'; img.save()
print('AO baked', out, 'reach', reach)
