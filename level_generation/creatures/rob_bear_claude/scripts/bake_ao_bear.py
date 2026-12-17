"""AO bake (claude_shared/bake_creature_ao.py settings: Cycles CPU, short reach) of the bear in its rest pose on the
locked UVs, and the UV triangles (per face corner) for the compose's coverage mask. Neither the blend nor the UVs are
changed (the blend is not saved).

    bake_ao_bear.py -- <uv.blend> <out ao.png> <out uv.npz> [reach m] [size]
"""
import bpy
import sys

import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
src, out, npz = argv[0], argv[1], argv[2]
reach = float(argv[3]) if len(argv) > 3 else 0.05
size = int(argv[4]) if len(argv) > 4 else 2048
bpy.ops.wm.open_mainfile(filepath=src)
mesh = bpy.data.objects['Bear']
rig = bpy.data.objects['Bear_Rig']
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
me = mesh.data
uv = me.uv_layers['UVMap'].data
tri = np.array([[uv[li].uv[:] for li in p.loop_indices] for p in me.polygons], np.float32)
co = np.array([v.co[:] for v in me.vertices], np.float32)
fv = np.array([p.vertices[:] for p in me.polygons], np.int32)
np.savez_compressed(npz, uv=tri, co=co, tri=fv)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 96
if sc.world is None:
    sc.world = bpy.data.worlds.new('w')
sc.world.light_settings.distance = reach
img = bpy.data.images.new('ao', size, size, alpha=False, float_buffer=False)
mat = bpy.data.materials.new('bake')
mat.use_nodes = True
node = mat.node_tree.nodes.new('ShaderNodeTexImage')
node.image = img
mat.node_tree.nodes.active = node
me.materials.clear()
me.materials.append(mat)
for o in bpy.data.objects:
    o.select_set(o == mesh)
bpy.context.view_layer.objects.active = mesh
sc.render.bake.margin = 8
bpy.ops.object.bake(type='AO')
img.filepath_raw = out
img.file_format = 'PNG'
img.save()
print('AO', out, reach, size, 'UV', npz, tri.shape)
