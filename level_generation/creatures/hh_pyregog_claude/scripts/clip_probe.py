"""G1 numbers for candidate Mixamo clips (no mesh): per clip the duration, pelvis travel, and per hand the peak speed,
its time, the hand height there and the velocity direction (forward = character's facing). Args: -- <fbx>..."""
import bpy, sys, os, json
import numpy as np
files = sys.argv[sys.argv.index('--') + 1:]
out = []
for f in files:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f, automatic_bone_orientation=False)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    act = arm.animation_data.action
    f0, f1 = [int(round(x)) for x in act.frame_range]
    fps = bpy.context.scene.render.fps
    sc = bpy.context.scene
    names = {b.name.split(':')[-1]: b.name for b in arm.pose.bones}
    P = {k: [] for k in ('Hips', 'RightHand', 'LeftHand', 'Head', 'LeftFoot', 'RightFoot')}
    for fr in range(f0, f1 + 1):
        sc.frame_set(fr)
        for k in P:
            P[k].append(np.array(arm.matrix_world @ arm.pose.bones[names[k]].head))
    P = {k: np.array(v) for k, v in P.items()}
    H = P['Head'][0][2] - min(P['LeftFoot'][:, 2].min(), P['RightFoot'][:, 2].min())
    # facing: Mixamo characters face +Y in Blender after FBX import (-Z forward in FBX) -> estimate from hips->head? use +Y
    fwd = np.array([0, -1, 0]) if P['Head'][0][1] < P['Hips'][0][1] - 0.02 else np.array([0, 1, 0])
    r = {'clip': os.path.basename(f), 'dur': round((f1 - f0) / fps, 2), 'frames': f1 - f0, 'height': round(float(H), 2),
         'pelvis_travel': [round(float(x), 2) for x in (P['Hips'][-1] - P['Hips'][0])],
         'pelvis_drop': round(float(P['Hips'][:, 2].max() - P['Hips'][:, 2].min()), 2)}
    for h in ('RightHand', 'LeftHand'):
        v = np.gradient(P[h], axis=0) * fps
        s = np.linalg.norm(v, axis=1); i = int(s.argmax())
        d = v[i] / (s[i] + 1e-9)
        r[h] = {'peak': round(float(s[i]), 1), 't': round(i / fps, 2), 'z_rel': round(float((P[h][i][2]) / H), 2),
                'fwd': round(float(d @ fwd), 2), 'up': round(float(d[2]), 2)}
    out.append(r); print('CLIP', json.dumps(r))
