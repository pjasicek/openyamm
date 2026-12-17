"""Short-range AO (Cycles CPU, rest pose) on UVMap, 2048. Args: <uv tag> [reach]"""
import bpy, os, sys

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if a != '--']
TAG = argv[0]; REACH = float(argv[1]) if len(argv) > 1 else 0.03
bpy.ops.wm.open_mainfile(filepath=os.path.join(N, 'work', f'uv_{TAG}.blend'))
rig = bpy.data.objects['Spider_Rig']
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
body = bpy.data.objects['Spider']
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 96
if sc.world is None:
    sc.world = bpy.data.worlds.new('w')
sc.world.light_settings.distance = REACH
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
o = bpy.data.objects.new('Full', me); sc.collection.objects.link(o)
for x in list(bpy.data.objects):
    if x is not o:
        bpy.data.objects.remove(x)
img = bpy.data.images.new('ao', 2048, 2048, alpha=False)
mat = bpy.data.materials.new('bake'); mat.use_nodes = True
n = mat.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; mat.node_tree.nodes.active = n
o.data.materials.clear(); o.data.materials.append(mat)
o.data.uv_layers.active = o.data.uv_layers['UVMap']
o.select_set(True); bpy.context.view_layer.objects.active = o
sc.render.bake.margin = 8
bpy.ops.object.bake(type='AO')
out = os.path.join(N, 'textures', 'spider_ao.png')
os.makedirs(os.path.dirname(out), exist_ok=True)
img.filepath_raw = out; img.file_format = 'PNG'; img.save()
print('AO', out)
