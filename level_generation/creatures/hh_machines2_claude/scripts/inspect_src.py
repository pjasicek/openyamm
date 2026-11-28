"""Print objects, bones, actions, materials of a source blend. -- <blend>"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
print('FILE', a[0])
for o in bpy.data.objects:
    if o.type == 'MESH':
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        print(' MESH', o.name, 'tris', tris, 'mats', [m.name for m in o.data.materials], 'parent', o.parent and o.parent.name,
              'groups', len(o.vertex_groups), 'attrs', [x.name for x in o.data.attributes if not x.name.startswith('.')][:12],
              'uv', [u.name for u in o.data.uv_layers])
    elif o.type == 'ARMATURE':
        print(' ARM', o.name, [b.name for b in o.data.bones])
    else:
        print(' OBJ', o.type, o.name, 'parent', o.parent and o.parent.name)
for act in bpy.data.actions:
    print(' ACTION', act.name, act.frame_range[:], 'fps', bpy.context.scene.render.fps)
