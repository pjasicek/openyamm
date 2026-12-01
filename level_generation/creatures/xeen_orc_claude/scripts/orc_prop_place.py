"""Shared prop placement for the orc (imported by export_runtime.py and pose_shots.py, inside Blender).
rest_frames(rig) -> {prop: (parent bone, origin, X, Y, Z)} in the rig's rest (armature) space:
- 'Weapon' (spear, sword and staff share it): child of B_R_Hand at the solved handle centre (work/grip_pose.json),
  +Y along the grip axis toward the business end, X horizontal across the weapon in Standing frame 0;
- 'Shield': child of B_L_ForearmTwist, on the forearm's outer side at SHIELD_AT of its length, SHIELD_OFF out, face
  outward (+Z = the arm's lateral direction), +Y along the forearm;
- 'Helm': child of B_Head at the head joint + HELM_OFF (rest), scaled by HELM_SCALE (unit-height helm), facing -Y."""
import bpy, os, json
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHIELD_AT = float(os.environ.get('SHIELD_AT', '0.55')); SHIELD_OFF = float(os.environ.get('SHIELD_OFF', '0.05'))
HELM_SCALE = float(os.environ.get('HELM_SCALE', '0.58'))
HELM_OFF = [float(x) for x in os.environ.get('HELM_OFF', '0,-0.05,0.17').split(',')]


def set_act(rig, act):
    rig.animation_data_create(); rig.animation_data.action = act
    if act is not None and getattr(act, 'slots', None) is not None and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]


def rest_frames(rig):
    scene = bpy.context.scene
    G = json.load(open(os.path.join(HERE, 'work', 'grip_pose.json')))
    AXL = Vector(G['handle_axis_hand_local']).normalized(); GCL = Vector(G['handle_centre_hand_local'])
    Hm = rig.data.bones['B_R_Hand'].matrix_local
    c = Hm @ GCL; ax = (Hm.to_3x3() @ AXL).normalized()
    st = bpy.data.actions['Standing']; set_act(rig, st); scene.frame_set(0)
    Hw = rig.matrix_world @ rig.pose.bones['B_R_Hand'].matrix
    d_w = (Hw.to_3x3() @ AXL).normalized(); x_w = d_w.cross(Vector((0, 1, 0))).normalized()
    if x_w.length < 0.5:
        x_w = d_w.cross(Vector((1, 0, 0))).normalized()
    x_l = Hw.to_3x3().normalized().inverted() @ x_w
    set_act(rig, None)
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    SX = (Hm.to_3x3().normalized() @ x_l); SX = (SX - ax * SX.dot(ax)).normalized(); SZ = SX.cross(ax)
    fb = 'B_L_ForearmTwist' if 'B_L_ForearmTwist' in rig.data.bones else 'B_L_Forearm'
    fa, ha = rig.data.bones['B_L_Forearm'].head_local, rig.data.bones['B_L_Hand'].head_local
    BY = (ha - fa).normalized(); BZ = Vector((1, 0, 0)); BZ = (BZ - BY * BZ.dot(BY)).normalized(); BX = BY.cross(BZ)
    BO = fa + (ha - fa) * SHIELD_AT + BZ * SHIELD_OFF
    hh = rig.data.bones['B_Head'].head_local
    HO = hh + Vector(HELM_OFF)
    return {'Weapon': ('B_R_Hand', c, SX, ax, SZ), 'Shield': (fb, BO, BX, BY, BZ),
            'Helm': ('B_Head', HO, Vector((HELM_SCALE, 0, 0)), Vector((0, HELM_SCALE, 0)), Vector((0, 0, HELM_SCALE)))}


def rest_matrix(fr):
    _, O, X, Y, Z = fr
    M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = O
    return M
