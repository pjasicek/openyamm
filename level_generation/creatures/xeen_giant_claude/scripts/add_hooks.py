"""The two hooks' frames in hand space (Giant): for each side the solved handle (work/grip_pose_<S>.json: centre and
axis in hand-local space) and a prop frame: +Y along the handle toward the thumb side (the bar stands out of the top
of the fist, as in Darkside image 22), +X the body's lateral outward direction (the hook curls away from the body in
the native frames) made perpendicular to +Y in Standing frame 0, +Z = X x Y. Writes work/hooks.json
{side: {'prop_to_hand': 4x4 rows (prop space -> B_<S>_Hand bone space), 'centre', 'axis'}}; the export
(export_runtime.py) and the gates (g6_contacts.py, render scripts) read it. Args: -- <rig blend>"""
import bpy, sys, os, json
from mathutils import Vector, Matrix
blend = sys.argv[sys.argv.index('--') + 1]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
rig = bpy.data.objects['Rig']; scene = bpy.context.scene
st = bpy.data.actions['Standing']; rig.animation_data_create(); rig.animation_data.action = st
if len(st.slots): rig.animation_data.action_slot = st.slots[0]
scene.frame_set(0)
out = {}
for S in 'RL':
    G = json.load(open(os.path.join(HERE, 'work', f'grip_pose_{S}.json')))
    c = Vector(G['handle_centre_hand_local']); ax = Vector(G['handle_axis_hand_local']).normalized()
    hb = rig.data.bones[f'B_{S}_Hand']
    th = hb.matrix_local.inverted() @ rig.data.bones[('B_R_Finger0' if S == 'R' else 'B_L_Finger0')].head_local
    pk = hb.matrix_local.inverted() @ rig.data.bones[f'B_{S}_Finger4'].head_local
    if (th - pk).dot(ax) < 0:
        ax = -ax                                                   # toward the thumb side
    Hw = (rig.matrix_world @ rig.pose.bones[f'B_{S}_Hand'].matrix).to_3x3().normalized()
    lat_w = Vector((-1, 0, 0)) if S == 'R' else Vector((1, 0, 0))
    x = Hw.inverted() @ lat_w; x = (x - ax * x.dot(ax)).normalized(); z = x.cross(ax)
    M = Matrix((x, ax, z)).transposed().to_4x4(); M.translation = c
    out[S] = {'prop_to_hand': [list(r) for r in M], 'centre': list(c), 'axis': list(ax)}
    print('HOOKS', S, 'axis (hand)', [round(v, 3) for v in ax], 'world up at Standing 0', round((Hw @ ax).z, 3))
json.dump(out, open(os.path.join(HERE, 'work', 'hooks.json'), 'w'), indent=1)
