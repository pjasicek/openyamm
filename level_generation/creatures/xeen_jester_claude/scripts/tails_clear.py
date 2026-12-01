"""Jacket tails clearance (polish pass 2026-12-01): in Running and Hit the thigh came 5.1 / 4.3 cm out behind the
rigid back tails, because B_PanelBack only follows thigh EXTENSION in the pelvis frame and the leaning run never
extends a thigh behind it. On the final skinned body, per frame of each listed action: the depth of thigh/hip skin
behind the tails (panel_poke.py's ray test, -Y from the skin vertex onto the tail faces, 20 cm); if over TOL the tails
bone swings further back (about its own lateral axis, the panel_bones.py sense) in 2 degree steps up to MAXDEG until
clear. The added angles are dilated by 2 frames and smoothed (Gaussian, sigma 1.5 frames, cyclic for loops) and keyed
on B_PanelBack. Env TOL (m, default 0.004), MAXDEG (default 40). Args: -- <in blend> <out blend> <Action>[:loop] ..."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
src, out, items = a[0], a[1], a[2:]
TOL = float(os.environ.get('TOL', '0.004')); MAXDEG = float(os.environ.get('MAXDEG', '40'))
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data; sc = bpy.context.scene
gv = np.zeros(len(me.vertices), np.int32); me.attributes['garment'].data.foreach_get('value', gv)
pc = np.zeros(len(me.vertices), np.int32); me.attributes['piece'].data.foreach_get('value', pc)
gi = {g.name: g.index for g in body.vertex_groups}
thw = np.array([sum(e.weight for e in v.groups if e.group in (gi['B_L_Thigh'], gi['B_R_Thigh'], gi['B_L_Calf'], gi['B_R_Calf']))
                for v in me.vertices])
rest = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
skin = np.where((gv == 0) & (pc == 1) & (thw > 0.3) & (rest[:, 2] > 0.45) & (rest[:, 2] < 1.0))[0]
tail_faces = [tuple(p.vertices) for p in me.polygons if all(gv[j] == 7 for j in p.vertices)]
LAT = (rig.data.bones['B_PanelBack'].matrix_local.inverted().to_3x3() @ Vector((1, 0, 0))).normalized()


def set_act(x):
    rig.animation_data_create(); rig.animation_data.action = x
    if x is not None and len(x.slots): rig.animation_data.action_slot = x.slots[0]


def depth():
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh()
    P = [body.matrix_world @ v.co for v in m.vertices]; ev.to_mesh_clear()
    t = BVHTree.FromPolygons(P, tail_faces); worst = 0.0
    for i in skin:
        hit = t.ray_cast(P[i], Vector((0, -1, 0)), 0.2)
        if hit[0] is not None:
            worst = max(worst, hit[3])
    return worst


for item in items:
    an, loop = item.split(':')[0], item.endswith(':loop')
    act = bpy.data.actions[an]; f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    base, add, d0s = [], [], []
    for f in range(f0, f1 + 1):
        set_act(act); sc.frame_set(f)
        snap = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}
        set_act(None)
        for pb in rig.pose.bones: pb.matrix_basis = snap[pb.name]
        bpy.context.view_layer.update()
        pb = rig.pose.bones['B_PanelBack']; pb.rotation_mode = 'QUATERNION'; q0 = pb.rotation_quaternion.copy()
        d0 = depth(); extra = 0.0
        while d0 > TOL and extra < MAXDEG:
            extra += 2.0
            pb.rotation_quaternion = q0 @ Quaternion(LAT, math.radians(extra)); bpy.context.view_layer.update()
            if depth() <= TOL:
                break
        base.append(q0); add.append(extra); d0s.append(d0)
    x = np.array(add); n = len(x)
    xd = np.array([x[[(i + k) % n if loop else min(max(i + k, 0), n - 1) for k in range(-2, 3)]].max() for i in range(n)])
    gk = np.exp(-0.5 * (np.arange(-4, 5) / 1.5) ** 2); gk /= gk.sum()
    idx = lambda i: (i % n) if loop else min(max(i, 0), n - 1)
    xs = np.array([sum(gk[k] * xd[idx(i + k - 4)] for k in range(9)) for i in range(n)])
    xs = np.maximum(xs, x)                       # never below the measured need
    set_act(act)
    for i, f in enumerate(range(f0, f1 + 1)):
        pb = rig.pose.bones['B_PanelBack']; pb.rotation_quaternion = base[i] @ Quaternion(LAT, math.radians(float(xs[i])))
        pb.keyframe_insert('rotation_quaternion', frame=f)
    set_act(None)
    print(f'TAILS {an}: depth before max {max(d0s) * 100:.1f} cm over {sum(d > TOL for d in d0s)} frames; '
          f'added swing max {xs.max():.0f} deg, unresolved {sum(1 for d, e in zip(d0s, add) if d > TOL and e >= MAXDEG)}')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
