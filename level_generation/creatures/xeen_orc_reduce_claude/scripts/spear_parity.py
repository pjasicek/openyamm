"""Second opinion on a G6 spear hit: the spear axis samples (g6_contacts.py's grip_pose axis) tested against the whole
posed body (every Body face) by ray parity along 3 directions (majority) and the distance to the surface, per frame.
Usage: blender -b -P spear_parity.py -- <gate blend> <action> <f0> <f1>"""
import bpy, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=a[0]); act = bpy.data.actions[a[1]]
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']
G = json.load(open(os.path.join(HERE, 'work', 'grip_pose.json')))
rig.animation_data_create(); rig.animation_data.action = act
if len(act.slots):
    rig.animation_data.action_slot = act.slots[0]
T = np.linspace(-0.86, 0.99, 60)
for f in range(int(a[2]), int(a[3]) + 1):
    bpy.context.scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    P = [body.matrix_world @ v.co for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; ev.to_mesh_clear()
    tree = BVHTree.FromPolygons(P, F)
    hm = rig.matrix_world @ rig.pose.bones['B_R_Hand'].matrix
    c = hm @ Vector(G['handle_centre_hand_local']); ax = (hm.to_3x3() @ Vector(G['handle_axis_hand_local'])).normalized()
    inside = []; dmin = 9
    for t in T:
        p = c + ax * float(t); votes = 0
        for d in (Vector((0, 0, 1)), Vector((0.3, 0.9, 0.2)).normalized(), Vector((-0.8, 0.1, -0.5)).normalized()):
            n, o = 0, p.copy()
            while True:
                loc, nrm, idx, dist = tree.ray_cast(o, d)
                if loc is None:
                    break
                n += 1; o = loc + d * 1e-5
            votes += n % 2
        if votes >= 2:
            inside.append(round(float(t), 2))
        dmin = min(dmin, tree.find_nearest(p)[3])
    print('PARITY', os.path.basename(a[0]), a[1], f, 'inside samples', inside, 'closest mm', round(dmin * 1000, 1))
