"""Objects of a GLB with world bounds (evaluated meshes, rest pose) and armature matrices.
Usage: run_creature_blender.sh ... glb_bounds.py -- <glb>"""
import bpy, sys
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index('--') + 1])
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        if o.animation_data:
            o.animation_data.action = None
        for b in o.pose.bones:
            b.matrix_basis.identity()
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    print('OBJ', o.name, o.type, 'parent', o.parent.name if o.parent else None, 'scale', tuple(round(x, 4) for x in o.matrix_world.to_scale()))
    if o.type == 'MESH':
        ev = o.evaluated_get(deps); me = ev.to_mesh()
        c = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices]); ev.to_mesh_clear()
        print('   bounds', c.min(0).round(4), c.max(0).round(4), len(c))
