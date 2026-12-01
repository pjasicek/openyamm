"""Ninja Standing: the sword rests pointing down along the leg (polish pass 2026-12-01: the source idle's hammer grip
pointed the blade straight forward from the hanging fist). Per frame of Standing, the right hand turns about the
wrist by the smallest rotation that brings the blade axis (work/grip_pose.json) ANGLE degrees toward a target
direction (down, a little forward and out from the leg: TARGET), capped by the angle between them; the hand's motion
from the idle stays. Runs before spear_clear.py (which then clears the blade from the leg) and clip_timing.py (whose
blends start from Standing frame 0). Env ANGLE (default 55), TARGET (x,y,z; default -0.25,-0.45,-1: out, forward,
down in the rig frame). Args: -- <in blend> <out blend> [Action ...]  (default Standing)"""
import bpy, sys, os, json, math
from mathutils import Vector, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armik, common
a = sys.argv[sys.argv.index('--') + 1:]
src, out, acts = a[0], a[1], (a[2:] or ['Standing'])
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
rig = bpy.data.objects['Rig']; sc = bpy.context.scene
G = json.load(open(os.path.join(common.WORK, 'grip_pose.json')))
AX = Vector(G['handle_axis_hand_local']).normalized()
ANGLE = math.radians(float(os.environ.get('ANGLE', '55')))
TGT = Vector([float(x) for x in os.environ.get('TARGET', '-0.25,-0.45,-1').split(',')]).normalized()


def set_act(x):
    rig.animation_data_create(); rig.animation_data.action = x
    if x is not None and len(x.slots): rig.animation_data.action_slot = x.slots[0]


for an in acts:
    act = bpy.data.actions[an]; f0, f1 = int(act.frame_range[0]), int(act.frame_range[1]); turned = []
    for f in range(f0, f1 + 1):
        set_act(act); sc.frame_set(f)
        snap = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}
        set_act(None)
        for pb in rig.pose.bones: pb.matrix_basis = snap[pb.name]
        bpy.context.view_layer.update()
        H = armik.W(rig, 'B_R_Hand'); d = (H.to_3x3().normalized() @ AX).normalized()
        full = d.angle(TGT); t = min(1.0, ANGLE / max(full, 1e-6))
        q = d.rotation_difference(TGT); q = Quaternion().slerp(q, t)
        armik.set_world(rig, 'B_R_Hand', armik.rot_world(H, q.to_matrix() @ H.to_3x3().normalized()))
        pb = rig.pose.bones['B_R_Hand']; qq = pb.rotation_quaternion.copy()
        set_act(act); pb.rotation_quaternion = qq; pb.keyframe_insert('rotation_quaternion', frame=f)
        turned.append(math.degrees(full * t))
    set_act(None)
    print(f'CARRY {an}: blade turned toward down/forward/out by {min(turned):.0f}..{max(turned):.0f} deg')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
