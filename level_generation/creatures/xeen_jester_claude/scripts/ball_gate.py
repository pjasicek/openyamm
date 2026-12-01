"""Ball gate: per clip and frame, the nearest posed-body surface to each juggling ball's centre (Ball_R/G/B bones,
radius 4.5 cm). A ball in a palm sits about 1-2 cm off the skin (clearance = distance - radius); anything below -1 cm
means the ball passes into the body or cap. Death/Dead balls against the floor: lowest centre >= radius.
Args: -- <rig blend> <Action> ..."""
import bpy, sys, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; sc = bpy.context.scene
R = 0.045
for name in a[1:]:
    act = bpy.data.actions[name]; rig.animation_data_create(); rig.animation_data.action = act
    if len(act.slots):
        rig.animation_data.action_slot = act.slots[0]
    worst = (9.0, None, None); zmin = 9.0
    for f in range(int(act.frame_range[0]), int(act.frame_range[1]) + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
        tree = BVHTree.FromPolygons([body.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        ev.to_mesh_clear()
        for bn in ('Ball_R', 'Ball_G', 'Ball_B'):
            c = (rig.matrix_world @ rig.pose.bones[bn].matrix).translation
            hit = tree.find_nearest(c)
            d = (hit[3] if hit[0] is not None else 9.0) - R
            if hit[0] is not None and hit[3] < 0.15 and (c - hit[0]).dot(hit[1]) < 0:
                d = -(hit[3] + R)                                     # centre behind the surface: inside
            if d < worst[0]:
                worst = (d, f, bn)
            zmin = min(zmin, c.z)
    print(f'BALLGATE {name}: closest clearance {worst[0] * 100:.1f} cm (frame {worst[1]}, {worst[2]}), lowest centre {zmin * 100:.1f} cm')
