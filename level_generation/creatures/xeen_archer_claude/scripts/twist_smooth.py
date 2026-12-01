"""Hand twist smoothing (arm gate: forearm/hand twist continuous). The hand's local rotation is split into swing and twist
about the forearm axis (local Y, armik.split_swing_twist); the twist angle sequence is unwrapped and Gaussian-smoothed
inside the listed window until no frame-to-frame step exceeds STEP deg (default 15), blended back to the clip's own
twist over 3 frames at each window edge; the swing is kept. The archer's draw hand flew back after the release with a
46 deg twist step in one frame (mirrored Mixamo Standing Aim Recoil). Runs before the twist bones are re-baked.
Args: -- <in blend> <out blend> <Action>:<L|R>[:f0:f1] ..."""
import bpy, sys, os, math
import numpy as np
from mathutils import Quaternion, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armik
a = sys.argv[sys.argv.index('--') + 1:]
src, out, items = a[0], a[1], a[2:]
STEP = math.radians(float(os.environ.get('STEP', '15')))
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
rig = bpy.data.objects['Rig']; sc = bpy.context.scene
Y = Vector((0, 1, 0))
for it in items:
    parts = it.split(':'); name, side = parts[0], parts[1]
    act = bpy.data.actions[name]; rig.animation_data_create(); rig.animation_data.action = act
    if len(act.slots): rig.animation_data.action_slot = act.slots[0]
    F0, F1 = int(act.frame_range[0]), int(act.frame_range[1])
    w0, w1 = (int(parts[2]), int(parts[3])) if len(parts) > 3 else (F0, F1)
    pb = rig.pose.bones[f'B_{side}_Hand']; pb.rotation_mode = 'QUATERNION'
    sw, tw = [], []
    for f in range(F0, F1 + 1):
        sc.frame_set(f); s_, t_ = armik.split_swing_twist(pb.rotation_quaternion.copy(), Y); sw.append(s_); tw.append(t_)
    tw = np.unwrap(np.array(tw)); orig = tw.copy()
    before = float(np.degrees(np.abs(np.diff(tw[w0 - F0:w1 - F0 + 1])).max())) if w1 > w0 else 0.0
    gk = np.exp(-0.5 * (np.arange(-3, 4) / 1.2) ** 2); gk /= gk.sum()
    seg = tw.copy(); passes = 0
    while passes < 40 and np.abs(np.diff(seg[w0 - F0:w1 - F0 + 1])).max() > STEP:
        pad = np.concatenate([np.repeat(seg[:1], 3), seg, np.repeat(seg[-1:], 3)])
        sm = np.convolve(pad, gk, 'valid')
        seg[w0 - F0:w1 - F0 + 1] = sm[w0 - F0:w1 - F0 + 1]; passes += 1
    for i, f in enumerate(range(F0, F1 + 1)):
        k = min(f - w0, w1 - f)
        wgt = 0.0 if k < 0 else min(1.0, (k + 1) / 3.0) if (w0 > F0 or w1 < F1) else 1.0
        t = orig[i] + (seg[i] - orig[i]) * wgt
        sc.frame_set(f); pb.rotation_quaternion = sw[i] @ Quaternion(Y, float(t))
        pb.keyframe_insert('rotation_quaternion', frame=f)
    after = float(np.degrees(np.abs(np.diff((orig + (seg - orig))[w0 - F0:w1 - F0 + 1])).max())) if w1 > w0 else 0.0
    print(f'TWISTSMOOTH {name} {side} frames {w0}-{w1}: max twist step {before:.0f} -> {after:.0f} deg ({passes} passes)')
rig.animation_data.action = None
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
