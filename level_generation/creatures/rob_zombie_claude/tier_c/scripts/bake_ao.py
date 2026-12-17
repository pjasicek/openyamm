"""Cycles AO bake of a static upload GLB onto its own UVs (the locked layout), for the gentle grade and the ORM.
Args after --: <in glb> <out png> [size 2048] [samples 64] [distance 0.03... default 0.25 m]"""
import sys

import bpy

a = sys.argv[sys.argv.index('--') + 1:]
src, out = a[0], a[1]
size = int(a[2]) if len(a) > 2 else 2048
samples = int(a[3]) if len(a) > 3 else 64
dist = float(a[4]) if len(a) > 4 else 0.25
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = samples
sc.cycles.device = 'CPU'
sc.world = bpy.data.worlds.new('w')
sc.world.light_settings.distance = dist
img = bpy.data.images.new('ao', size, size, alpha=False)
meshes = [o for o in sc.objects if o.type == 'MESH']
for o in meshes:
    m = bpy.data.materials.new('ao_' + o.name)
    m.use_nodes = True
    n = m.node_tree.nodes.new('ShaderNodeTexImage')
    n.image = img
    m.node_tree.nodes.active = n
    o.data.materials.clear()
    o.data.materials.append(m)
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.bake(type='AO', margin=4, use_clear=True)
img.filepath_raw = out
img.file_format = 'PNG'
img.save()
print('AO_BAKED', out, size, samples)
