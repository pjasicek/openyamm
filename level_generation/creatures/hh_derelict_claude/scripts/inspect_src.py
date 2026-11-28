import bpy, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *
for glb, keep in [('hes_custodian_lod0.glb', None), ('hes_drone.glb', ['HDR', 'HDR_Thrust']), ('hes_sentinel_lod0.glb', None)]:
    reset()
    arm = import_glb(os.path.join(HERE, 'source', glb), keep)
    print('==', glb, 'armature', arm.name if arm else None, 'actions', [a.name for a in bpy.data.actions])
    for o in bpy.data.objects:
        if o.type == 'MESH':
            mn, mx = world_bbox(o)
            print(' mesh', o.name, len(o.data.vertices), 'v', len(o.data.polygons), 'f', 'bbox', [round(v, 3) for v in mn], [round(v, 3) for v in mx],
                  'mats', [m.name for m in o.data.materials], 'vg', len(o.vertex_groups), 'parent', o.parent.name if o.parent else None)
    if arm:
        for b in arm.data.bones:
            h = arm.matrix_world @ b.head_local
            print('  bone', b.name, 'parent', b.parent.name if b.parent else None, 'head', [round(v, 3) for v in h])
