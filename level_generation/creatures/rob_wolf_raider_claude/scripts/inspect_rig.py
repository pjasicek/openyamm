"""Read-only look at the MM9 wolf source rig (mm9_wolf_claude/work/mm9_wolf_rig.blend): bones (parent, head, tail),
actions (name, frame range), MM9 mesh vertex counts per dominant bone and their z ranges. Args: <rig blend>"""
import bpy, sys
import numpy as np
argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
arm = bpy.data.objects['MM9_Rig']
print('SCENE fps', bpy.context.scene.render.fps, bpy.context.scene.render.fps_base, 'objects',
      [(o.name, o.type) for o in bpy.data.objects])
print('ARMWORLD', [list(r) for r in arm.matrix_world])
for b in arm.data.bones:
    print('BONE', b.name, 'parent', b.parent.name if b.parent else None, 'head', [round(x, 3) for x in b.head_local],
          'tail', [round(x, 3) for x in b.tail_local])
for a in bpy.data.actions:
    print('ACTION', a.name, [round(x, 2) for x in a.frame_range])
lab = {}
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    for v in o.data.vertices:
        g = max(v.groups, key=lambda g: g.weight)
        p = o.matrix_world @ v.co
        lab.setdefault(o.vertex_groups[g.group].name, []).append(tuple(p))
allp = np.array([p for v in lab.values() for p in v])
print('MM9MESH n', len(allp), 'min', allp.min(0).round(3), 'max', allp.max(0).round(3))
for k in sorted(lab):
    P = np.array(lab[k])
    print('LAB', k, len(P), 'c', P.mean(0).round(3), 'min', P.min(0).round(3), 'max', P.max(0).round(3))
