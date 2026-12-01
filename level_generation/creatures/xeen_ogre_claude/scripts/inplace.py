"""In-place locomotion: Mixamo 'Mutant Walking' carries root motion (the pelvis travels 2.0 m forward per 1.43 s cycle),
while the engine moves the actor itself. Per listed action the pelvis's mean horizontal travel (a straight line from
frame 0 to the last frame) is subtracted from its world position at every frame, so the planted feet slide backward at
the walking speed and the cycle loops; the travel per cycle is printed (the binding's stride_length).
Args: -- <in blend> <out blend> <Action> [...]"""
import bpy, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
src, out, acts = a[0], a[1], a[2:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
rig = bpy.data.objects['Rig']; sc = bpy.context.scene; pb = rig.pose.bones['B_Pelvis']
for name in acts:
    act = bpy.data.actions[name]; rig.animation_data_create(); rig.animation_data.action = act
    if len(act.slots): rig.animation_data.action_slot = act.slots[0]
    n = int(act.frame_range[1])
    W = []
    for f in range(n + 1):
        sc.frame_set(f); W.append((rig.matrix_world @ pb.matrix).copy())
    d = W[-1].translation - W[0].translation; d.z = 0
    for f in range(n + 1):
        M = W[f].copy(); M.translation = M.translation - d * (f / n)
        sc.frame_set(f); pb.matrix = rig.matrix_world.inverted() @ M
        pb.keyframe_insert('location', frame=f)
    print(f'INPLACE {name}: travel per cycle {d.length:.3f} m over {n / 30:.3f} s ({d.length / (n / 30):.2f} m/s), direction {tuple(round(x, 2) for x in d.normalized())}')
rig.animation_data.action = None
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
