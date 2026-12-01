"""Pelvis and foot travel per action: pelvis world x/y at frames, each foot's y while low (z < 4 cm). Args: -- <blend> act..."""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0])); rig = bpy.data.objects['Rig']; sc = bpy.context.scene
for an in a[1:]:
    act = bpy.data.actions[an]; rig.animation_data_create(); rig.animation_data.action = act
    if len(act.slots): rig.animation_data.action_slot = act.slots[0]
    f0, f1 = (int(x) for x in act.frame_range); P = []; F = {'L': [], 'R': []}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); P.append(tuple((rig.matrix_world @ rig.pose.bones['B_Pelvis'].matrix).translation))
        for s in 'LR':
            t = (rig.matrix_world @ rig.pose.bones[f'B_{s}_Foot'].matrix).translation; F[s].append((f, round(t.y, 3), round(t.z, 3)))
    P = np.array(P)
    print('TRAVEL', an, 'pelvis y', np.round(P[::6, 1], 3).tolist(), 'z', np.round(P[::6, 2], 3).tolist())
    for s in 'LR':
        print('TRAVEL', an, s, 'foot (f, y, z)', F[s][::3])
