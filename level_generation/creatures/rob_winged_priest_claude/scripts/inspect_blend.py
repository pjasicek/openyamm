"""Print objects, actions (frame ranges, slots), materials and bone names of a blend. Args: <blend>"""
import bpy, sys
argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
for o in bpy.data.objects:
    print('OBJ', o.name, o.type, o.parent.name if o.parent else None, o.parent_bone,
          [m.name for m in o.data.materials] if o.type == 'MESH' else '',
          len(o.data.polygons) if o.type == 'MESH' else '',
          [md.type for md in o.modifiers])
for a in bpy.data.actions:
    print('ACT', a.name, tuple(a.frame_range), len(a.slots), a.users)
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print('BONES', [b.name for b in rig.data.bones])
print('ANIM', rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None)
print('NLA', [(t.name, [s.action.name for s in t.strips]) for t in rig.animation_data.nla_tracks] if rig.animation_data else None)
print('FPS', bpy.context.scene.render.fps)
