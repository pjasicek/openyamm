"""Fly: the Cinderling's hover and flight loop (DECISIONS H-107, imps fly; lane CM 2026-11-28).

Built on the rest pose (an upright body, straight digitigrade legs) with Standing frame 0's arms (claws held out): wings fully open (the rest spread) beating `beats` times per loop with a quick downstroke and
the outer finger segments lagging; body pitched forward, gaze kept level, legs trailing back and swinging against the
beat, the pelvis rising on each downstroke; tail wave. One floor offset for the whole loop puts the lowest foot frame
`foot_clearance` above z 0 (the actor's foot z is the hover height). Writes the blend with the new action and an
animation GLB of the rig (every action, so Standing can be compared against the accepted export before grafting).

    blender --background --factory-startup --python-exit-code 1 --python scripts/fly_clip.py -- \\
        work/body_uv.blend work/fly_v1.blend work/fly_clip.glb
"""
import bpy, sys, os, math
import numpy as np
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index('--') + 1:]
CFG = dict(frames=32, beats=2, flap_up_deg=18, flap_down_deg=48, lag_deg=14, pitch_deg=12, head_keep=0.7,
           leg_back_deg=22, leg_swing_deg=5, bob=0.035, tail_deg=8, tail_lift_deg=10, foot_clearance=0.02)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
sc = bpy.context.scene; rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
pbs = rig.pose.bones
for pb in pbs: pb.rotation_mode = 'QUATERNION'
B0 = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}


def local(n, Rd):           # armature-space rotation about the bone head (parent at rest) -> basis rotation
    return (B0[n].inverted() @ Rd @ B0[n]).to_quaternion()


def set_act(act):
    rig.animation_data.action = act
    if getattr(act, 'slots', None) is not None and len(act.slots): rig.animation_data.action_slot = act.slots[0]


def rotate_about_head(name, R):
    """Turn a posed bone (and its children) by armature-space R about its current head."""
    bpy.context.view_layer.update()
    pb = pbs[name]; T = Matrix.Translation(pb.head.copy())
    pb.matrix = T @ R.to_4x4() @ T.inverted() @ pb.matrix
    bpy.context.view_layer.update()


foot = np.zeros(len(me.vertices), bool)
for v in me.vertices:
    g = max(v.groups, key=lambda g: g.weight); nm = body.vertex_groups[g.group].name
    foot[v.index] = ('Foot' in nm or 'Toe0' in nm)


def foot_zmin():
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); m = ev.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); ev.to_mesh_clear()
    return float(c.reshape(-1, 3)[foot, 2].min())


stand = bpy.data.actions['Standing']; set_act(stand); sc.frame_set(0)
ARMS = ('Clavicle', 'UpperArm', 'Forearm', 'Hand')
base = {pb.name: (pb.rotation_quaternion.copy() if any(k in pb.name for k in ARMS) else Matrix().to_quaternion(),
                  Vector()) for pb in pbs}
if 'Fly' in bpy.data.actions: bpy.data.actions.remove(bpy.data.actions['Fly'])
fly = bpy.data.actions.new('Fly'); fly.use_fake_user = True; set_act(fly)
WING = {s: sorted(b.name for b in rig.data.bones if b.name.startswith(f'Wing_{s}_F') and b.name.endswith('a'))
        for s in 'LR'}
TAIL = sorted(b.name for b in rig.data.bones if b.name.startswith('Tail'))
n = CFG['frames']; frames = list(range(n + 1))


def stroke(t):
    """Wing angle below the rest spread (radians) and the downstroke's speed (0..1): 40 % of a beat down, 60 % up."""
    ph = (CFG['beats'] * t) % 1.0
    up, down = math.radians(CFG['flap_up_deg']), math.radians(CFG['flap_down_deg'])
    if ph < 0.4:
        u = ph / 0.4; s = 0.5 - 0.5 * math.cos(math.pi * u); return -up + (up + down) * s, math.sin(math.pi * u)
    u = (ph - 0.4) / 0.6; s = 0.5 - 0.5 * math.cos(math.pi * u); return down - (up + down) * s, 0.0


zs = []
for f in frames:
    t = f / n
    for pb in pbs:
        q, l = base[pb.name]; pb.rotation_quaternion = q; pb.location = l
    flap, push = stroke(t)
    lagged, _ = stroke((t - 0.06) % 1.0)
    for s, sg in (('L', 1), ('R', -1)):
        pbs[f'Wing_{s}_Arm'].rotation_quaternion = local(f'Wing_{s}_Arm', Matrix.Rotation(sg * flap, 3, 'Y'))
        lag = math.radians(CFG['lag_deg']) * (lagged - flap) / math.radians(CFG['flap_up_deg'] + CFG['flap_down_deg'])
        for fa in WING[s]:
            pbs[fa].rotation_quaternion = (1, 0, 0, 0)
            fb = fa[:-1] + 'b'; pbs[fb].rotation_quaternion = local(fb, Matrix.Rotation(sg * lag * 2.0, 3, 'Y'))
    for i, tb in enumerate(TAIL):
        k = (i + 1) / len(TAIL); ph = 2 * math.pi * t - 0.55 * i
        Rd = Matrix.Rotation(math.radians(CFG['tail_deg']) * (0.4 + 0.6 * k) * math.sin(ph), 3, 'Z') @ \
            Matrix.Rotation(math.radians(CFG['tail_lift_deg']) * (0.3 + 0.7 * k) * 0.3
                            + math.radians(CFG['tail_deg']) * 0.3 * math.sin(2 * math.pi * CFG['beats'] * t), 3, 'X')
        pbs[tb].rotation_quaternion = local(tb, Rd)
    # The pelvis rises through each downstroke and settles on the upstroke (a smooth loop of `beats` cycles).
    bob = CFG['bob'] * math.sin(2 * math.pi * CFG['beats'] * t - 0.9)
    pbs['B_Pelvis'].location = base['B_Pelvis'][1] + B0['B_Pelvis'].inverted() @ Vector((0, 0, bob))
    pitch = math.radians(CFG['pitch_deg'])
    rotate_about_head('B_Pelvis', Matrix.Rotation(pitch, 3, 'X'))
    swing = math.radians(CFG['leg_swing_deg']) * math.sin(2 * math.pi * CFG['beats'] * t + 1.2)
    for s, sg in (('L', 1), ('R', -1)):
        rotate_about_head(f'B_{s}_Thigh', Matrix.Rotation(math.radians(CFG['leg_back_deg']) + swing * (1 + 0.3 * sg),
                                                          3, 'X'))
    rotate_about_head('B_Neck', Matrix.Rotation(-pitch * CFG['head_keep'] * 0.5, 3, 'X'))
    rotate_about_head('B_Head', Matrix.Rotation(-pitch * CFG['head_keep'] * 0.5, 3, 'X'))
    for pb in pbs:
        pb.keyframe_insert('rotation_quaternion', frame=f)
        if pb.name == 'B_Pelvis': pb.keyframe_insert('location', frame=f)
    sc.frame_set(f); zs.append(foot_zmin())
lift = CFG['foot_clearance'] - min(zs)
for f in frames:
    sc.frame_set(f); pb = pbs['B_Pelvis']
    pb.location = pb.location + B0['B_Pelvis'].inverted() @ Vector((0, 0, lift)); pb.keyframe_insert('location', frame=f)
fly.use_frame_range = True; fly.frame_start, fly.frame_end = 0, n
print(f'FLY {n + 1} frames, {CFG["beats"]} beats, foot z {min(zs) + lift:.3f}..{max(zs) + lift:.3f} m, lift {lift:.3f}')
rig.animation_data.action = None
for pb in pbs: pb.matrix_basis = Matrix()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1]))
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=os.path.abspath(a[2]), use_selection=True, export_format='GLB',
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_range=False, export_def_bones=False, export_skins=True)
