"""The Hive Queen's clips (30 fps), keyed on a rigged blend: queen_clips.py <in blend> <out blend> [preview glb].
Posing: every bone's rotation is given about WORLD axes of the rest pose and conjugated into its rest frame.
Floor rule: blade tips and knuckles stay TIP_MARGIN above the floor (the upper segment is raised until they do)."""
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Quaternion, Vector
from common import HERE, args, out

FPS = 30
ARM_K = 0.0      # the hands stay on the sac: the arms follow the chest (the thin Meshy arms stretch when posed)
UP = Vector((0, 0, 1))
a = args()
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, a[0]))
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
rig = bpy.data.objects['Queen_Rig']
body = bpy.data.objects['Queen']
arm = rig.data
info = json.load(open(os.path.join(HERE, 'work', 'queen_rig.json')))
limbs = {nm: dict(side=L['side'], k=L['k'], dir=Vector(L['dir'])) for nm, L in info['limbs'].items()}
for act in list(bpy.data.actions):
    bpy.data.actions.remove(act)
# --- posing -----------------------------------------------------------------------------------------------------
pb = rig.pose.bones
rest_q = {b.name: b.matrix_local.to_quaternion() for b in arm.bones}
LNAMES = list(limbs)


def q(axis, angle):
    a_ = Vector(axis)
    if abs(angle) < 1e-9 or a_.length < 1e-9:
        return Quaternion()
    return Quaternion(a_.normalized(), angle)


def set_world_rot(name, quat):
    r = rest_q[name]
    pb[name].rotation_quaternion = r.inverted() @ quat @ r


def reset_pose():
    for b in pb:
        b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = Quaternion()
        b.location = (0, 0, 0)
        b.scale = (1, 1, 1)


def ss(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def keyed(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ss((t - t0) / (t1 - t0))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def limb_axes(name):
    L = limbs[name]
    d = L['dir']
    raise_axis = d.cross(UP).normalized()
    return raise_axis, L['side']


TIP_MARGIN = 0.35


def tip_z(name):
    m = rig.matrix_world @ pb[f'{name}_3'].matrix
    return (m @ Vector((0, pb[f'{name}_3'].length, 0))).z, min(
        (rig.matrix_world @ pb[f'{name}_{i}'].matrix).translation.z for i in (2, 3))


def pose(spine=(0, 0, 0), spine_turn=0.0, neck=0.0, head=0.0, head_turn=0.0, jaw=0.06, sac=(1, 1, 1), sac_dead=0.0,
         arms=None, limb=None, sway=0.0):
    """spine: forward bend of Spine1/Spine2 and side bend; arms: {side: (abduct, reach, elbow, wrist)};
    limb: {name: (raise1, fwd1, curl2, curl3)} added to the rest."""
    reset_pose()
    set_world_rot('Spine1', q((0, 0, 1), spine_turn * 0.5) @ q((1, 0, 0), spine[0]) @ q((0, 1, 0), spine[2]))
    set_world_rot('Spine2', q((0, 0, 1), spine_turn * 0.5) @ q((1, 0, 0), spine[1]))
    set_world_rot('Neck', q((1, 0, 0), neck))
    set_world_rot('Head', q((0, 0, 1), head_turn) @ q((1, 0, 0), head))
    set_world_rot('Jaw', q((1, 0, 0), jaw))
    pb['Sac'].scale = sac
    d = max(sac_dead, 0.0005)
    pb['SacDead'].scale = (d, d, d)
    for side in (1, -1):
        s = 'R' if side > 0 else 'L'
        ab, reach, elbow, wrist = (ARM_K * x for x in (arms or {}).get(side, (0, 0, 0, 0)))
        set_world_rot(f'UpperArm_{s}', q((1, 0, 0), -reach) @ q((0, 1, 0), -side * ab))
        set_world_rot(f'ForeArm_{s}', q((1, 0, 0), -elbow))
        set_world_rot(f'Hand_{s}', q((1, 0, 0), -wrist))
    for nm in LNAMES:
        r1, f1, c2, c3 = (limb or {}).get(nm, (0, 0, 0, 0))
        ra, side = limb_axes(nm)
        set_world_rot(f'{nm}_1', q((0, 0, 1), -side * f1) @ q(ra, r1))
        set_world_rot(f'{nm}_2', q(ra, -c2))
        set_world_rot(f'{nm}_3', q(ra, -c3))
    bpy.context.view_layer.update()
    lift = 0.0
    for nm in LNAMES:                     # floor rule: blade tips and knuckles stay above the floor
        for _ in range(40):
            tz, kz = tip_z(nm)
            if min(tz, kz) >= TIP_MARGIN:
                break
            r1, f1, c2, c3 = (limb or {}).get(nm, (0, 0, 0, 0))
            limb = dict(limb or {})
            limb[nm] = (r1 + 0.04, f1, c2 - 0.02 if c2 > 0 else c2, c3)
            ra, side = limb_axes(nm)
            set_world_rot(f'{nm}_1', q((0, 0, 1), -side * f1) @ q(ra, r1 + 0.04))
            set_world_rot(f'{nm}_2', q(ra, -limb[nm][2]))
            bpy.context.view_layer.update()
            lift += 0.04
    return lift


report = {}


def key_action(name, seconds, fn, loop=False):
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = act
    frames = int(round(seconds * FPS))
    lift, minz = 0.0, 99.0
    for f in range(frames + 1):
        t = 0.0 if (loop and f == frames) else f / FPS
        lift += fn(t)
        for nm in LNAMES:
            minz = min(minz, *tip_z(nm))
        for b in pb:
            b.keyframe_insert('location', frame=f)
            b.keyframe_insert('rotation_quaternion', frame=f)
            b.keyframe_insert('scale', frame=f)
    report[name] = {'seconds': frames / FPS, 'frames': frames + 1, 'min_limb_z': round(minz, 3),
                    'floor_lift_rad': round(lift, 2)}
    out('clip', name, report[name])
    rig.animation_data.action = None


# --- clips --------------------------------------------------------------------------------------------------------
PH = {nm: (limbs[nm]['k'] * 1.3 + (0 if limbs[nm]['side'] > 0 else 0.6)) for nm in LNAMES}
T_STAND = 4.0


def heartbeat(t, period=2.0):
    ph = t % period
    return 0.03 * math.exp(-((ph - 0.15) / 0.08) ** 2) + 0.018 * math.exp(-((ph - 0.42) / 0.08) ** 2)


def idle_limbs(t, T, amp=1.0):
    res = {}
    for nm in LNAMES:
        ph = PH[nm]
        w = 2 * math.pi * t / T
        res[nm] = (amp * 0.06 * math.sin(w + ph), amp * 0.05 * math.sin(w + ph * 1.7 + 1.0),
                   amp * 0.07 * math.sin(w + ph + 0.8), amp * 0.08 * math.sin(w + ph + 1.6))
    return res


def breath(t, T=T_STAND):
    return math.sin(2 * math.pi * t / T)


def standing(t):
    hb = heartbeat(t)
    b = breath(t)
    return pose(spine=(0.02 * b, 0.015 * b, 0), neck=-0.01 * b, head=0.03 * math.sin(2 * math.pi * t / T_STAND + 1),
                head_turn=0.06 * math.sin(2 * math.pi * t / T_STAND), jaw=0.06 + 0.02 * b,
                sac=(1 + hb, 1 + hb, 1 + hb * 1.3),
                arms={s: (0.02 * b, 0.0, 0.03 * b, 0.02 * b) for s in (1, -1)}, limb=idle_limbs(t, T_STAND))


def fidget(t):
    T = 3.0
    hb = heartbeat(t, 1.5)
    lm = idle_limbs(t, T_STAND, 0.7)
    for i, nm in enumerate(LNAMES):         # each limb flexes in turn, blades scraping the air
        w = keyed([(0, 0), (0.2 + 0.25 * i, 0), (0.45 + 0.25 * i, 1), (0.8 + 0.25 * i, 0), (T, 0)], t)
        r1, f1, c2, c3 = lm[nm]
        lm[nm] = (r1 + 0.12 * w, f1 + 0.1 * w, c2 + 0.35 * w, c3 + 0.45 * w)
    look = keyed([(0, 0), (0.6, 0.35), (1.6, 0.35), (2.2, -0.25), (2.8, 0), (T, 0)], t)
    return pose(spine=(0, 0, 0.03 * look), spine_turn=0.1 * look, head_turn=0.3 * look, head=-0.05 * abs(look),
                jaw=0.06 + 0.05 * abs(look), sac=(1 + hb, 1 + hb, 1 + hb * 1.3), limb=lm,
                arms={s: (0, 0, 0.08 * abs(look), 0.15 * abs(look)) for s in (1, -1)})


def attack(t):
    """Limb sweep: the four lower limbs rear back and up, then hack forward and down across the platform (0.85 s)."""
    lm = idle_limbs(t, T_STAND, 0.3)
    wind = keyed([(0, 0), (0.55, 1), (0.7, 1), (0.85, -1), (1.15, -0.85), (1.8, 0)], t)
    for nm in LNAMES:
        k = limbs[nm]['k']
        r1, f1, c2, c3 = lm[nm]
        if k >= 2:
            g = (k - 1) / 3
            if wind > 0:
                lm[nm] = (r1 + 0.45 * wind, f1 - 0.25 * wind, c2 - 0.2 * wind, c3 - 0.3 * wind)
            else:
                lm[nm] = (r1 + (0.35 + 0.2 * g) * wind, f1 + (0.85 + 0.2 * g) * -wind, c2 + 0.3 * -wind,
                          c3 + 0.6 * -wind)
        else:
            lm[nm] = (r1 + 0.25 * max(wind, 0) - 0.1 * max(-wind, 0), f1 + 0.3 * max(-wind, 0), c2, c3 + 0.2 * -wind)
    lean = keyed([(0, 0), (0.55, -0.08), (0.85, 0.16), (1.15, 0.12), (1.8, 0)], t)
    return pose(spine=(lean * 0.6, lean * 0.6, 0), neck=lean * 0.3, head=-0.1 * max(-lean, 0) + 0.1 * lean,
                jaw=keyed([(0, 0.06), (0.6, 0.12), (0.85, 0.32), (1.2, 0.2), (1.8, 0.06)], t),
                sac=(1, 1, 1), limb=lm, arms={s: (0.15 * max(wind, 0), 0, 0.1, 0.1) for s in (1, -1)})


def spit(t):
    """Acid spit: rear the head back, gape, lunge; released from Socket_Mouth at 0.80 s."""
    lm = idle_limbs(t, T_STAND, 0.5)
    rear = keyed([(0, 0), (0.5, 1), (0.72, 1), (0.82, -0.6), (1.05, -0.4), (1.5, 0)], t)
    for nm in LNAMES:
        r1, f1, c2, c3 = lm[nm]
        lm[nm] = (r1 + 0.12 * max(rear, 0), f1 - 0.08 * rear, c2 + 0.1 * max(rear, 0), c3)
    return pose(spine=(-0.08 * rear, -0.08 * rear, 0), neck=-0.15 * rear, head=-0.25 * rear,
                jaw=keyed([(0, 0.06), (0.45, 0.2), (0.75, 0.36), (0.9, 0.32), (1.2, 0.12), (1.5, 0.06)], t),
                limb=lm, arms={s: (0.1 * max(rear, 0), 0, 0.05, 0.1) for s in (1, -1)})


def cast(t):
    """Spells (Acid Burst, Meteor Shower): arms and the upper limbs raised, the sac flares; impact 1.00 s."""
    lm = idle_limbs(t, T_STAND, 0.4)
    up = keyed([(0, 0), (0.7, 1), (1.0, 1.15), (1.3, 0.9), (1.8, 0)], t)
    for nm in LNAMES:
        k = limbs[nm]['k']
        r1, f1, c2, c3 = lm[nm]
        lm[nm] = (r1 + (0.5 if k <= 2 else 0.2) * up, f1 - 0.15 * up, c2 - 0.25 * up, c3 - 0.2 * up)
    sw = 1 + 0.05 * keyed([(0, 0), (0.9, 1), (1.05, 1.4), (1.8, 0)], t)
    return pose(spine=(-0.06 * up, -0.06 * up, 0), neck=-0.1 * up, head=-0.2 * up, jaw=0.06 + 0.26 * up,
                sac=(sw, sw, sw), limb=lm, arms={s: (0.6 * up, 0.9 * up, -0.4 * up, 0.2 * up) for s in (1, -1)})


def hit(t):
    lm = idle_limbs(t, T_STAND, 0.4)
    k_ = keyed([(0, 0), (0.12, 1), (0.7, 0)], t)
    for nm in LNAMES:
        r1, f1, c2, c3 = lm[nm]
        lm[nm] = (r1 + 0.12 * k_, f1 - 0.12 * k_, c2 + 0.2 * k_, c3 + 0.25 * k_)
    return pose(spine=(-0.06 * k_, -0.05 * k_, 0.03 * k_), neck=-0.06 * k_, head=-0.12 * k_, jaw=0.06 + 0.15 * k_,
                sac=(1 - 0.02 * k_, 1 - 0.02 * k_, 1 - 0.03 * k_), limb=lm,
                arms={s: (0.1 * k_, 0, 0.12 * k_, 0.1 * k_) for s in (1, -1)})


def scream(t):
    """Summons and phase changes: head thrown back, jaw wide, every limb spread and quivering (2.6 s)."""
    T = 2.6
    up = keyed([(0, 0), (0.5, 1), (2.0, 1), (T, 0)], t)
    quiver = math.sin(2 * math.pi * 9 * t) * keyed([(0, 0), (0.5, 1), (2.0, 1), (T, 0)], t)
    lm = {}
    for nm in LNAMES:
        k = limbs[nm]['k']
        lm[nm] = (0.35 * up + 0.04 * quiver, -0.35 * up, -0.25 * up + 0.05 * quiver, -0.3 * up - 0.05 * quiver)
    hb = heartbeat(t, 0.9)
    return pose(spine=(-0.12 * up, -0.1 * up, 0), neck=-0.25 * up, head=-0.4 * up + 0.02 * quiver,
                jaw=0.06 + 0.36 * up, sac=(1 + hb * 2, 1 + hb * 2, 1 + hb * 2.5), limb=lm,
                arms={s: (0.7 * up, 0.25 * up, -0.2 * up, -0.3 * up) for s in (1, -1)})


def shield_raise(t):
    """Phase 2: she draws on her unborn: arms clasp the sac, the limbs fold forward round her like a cage (2.4 s)."""
    T = 2.4
    c = keyed([(0, 0), (0.8, 1), (1.8, 1), (T, 0.0)], t)
    swell = keyed([(0, 0), (0.9, 1), (1.4, 1.2), (1.8, 1), (T, 0)], t)
    hb = heartbeat(t, 0.8)
    lm = {}
    for nm in LNAMES:
        k = limbs[nm]['k']
        lm[nm] = (0.15 * c if k <= 2 else -0.05 * c, 0.75 * c, 0.4 * c, 0.7 * c)
    s_ = 1 + 0.08 * swell + hb
    return pose(spine=(0.15 * c, 0.12 * c, 0), neck=0.2 * c, head=0.3 * c, jaw=0.06 + 0.1 * c,
                sac=(s_, s_, s_ * 1.05), limb=lm, arms={s: (-0.1 * c, 0.15 * c, 0.25 * c, 0.2 * c) for s in (1, -1)})


def enrage(t):
    """Phase 3: she tears at her roots: the torso wrenches side to side, the lower limbs hack down at the throne,
    the sac pulses fast (3.0 s)."""
    T = 3.0
    env = keyed([(0, 0), (0.3, 1), (2.6, 1), (T, 0)], t)
    wr = math.sin(2 * math.pi * 1.5 * t) * env
    hb = heartbeat(t, 0.5)
    lm = {}
    for nm in LNAMES:
        k = limbs[nm]['k']
        side = limbs[nm]['side']
        ph = math.sin(2 * math.pi * 2.0 * t + (0 if side > 0 else math.pi) + k * 0.5)
        if k >= 3:
            lm[nm] = ((-0.35 + 0.35 * ph) * env, 0.1 * env, (0.4 - 0.3 * ph) * env, 0.5 * env)
        else:
            lm[nm] = ((0.3 + 0.15 * ph) * env, -0.2 * env, -0.2 * env, -0.25 * env)
    return pose(spine=(0.08 * env, 0.05 * env, 0.12 * wr), spine_turn=0.25 * wr, neck=-0.1 * env,
                head=-0.25 * env, head_turn=-0.2 * wr, jaw=0.06 + 0.32 * env, sac=(1 + 2 * hb, 1 + 2 * hb, 1 + 2.4 * hb),
                limb=lm, arms={s: (0.5 * env, 0.3 * env + 0.2 * wr * s, -0.3 * env, -0.3 * env) for s in (1, -1)})


T_DEATH = 3.2


def death_state(t):
    spasm = keyed([(0, 0), (0.15, 1), (0.9, 0.8), (1.3, 0)], t)
    sag = keyed([(0, 0), (0.7, 0.0), (2.6, 1.0), (T_DEATH, 1.0)], t)
    thrash = math.sin(2 * math.pi * 6 * t) * spasm
    lm = {}
    for nm in LNAMES:
        k = limbs[nm]['k']
        side = limbs[nm]['side']
        th = math.sin(2 * math.pi * 5 * t + k + (side > 0)) * spasm
        lm[nm] = (0.3 * spasm + 0.12 * th - (0.85 if k <= 2 else 0.55) * sag, 0.1 * th - 0.25 * sag,
                  -0.15 * spasm + 0.55 * sag, -0.2 * spasm + 0.65 * sag)
    dark = keyed([(0, 0), (0.8, 0.0), (1.9, 1.0), (T_DEATH, 1.0)], t)
    sd = 0.0005 if dark <= 0 else 0.94 + 0.06 * dark
    return dict(spine=(-0.1 * spasm + 0.12 * sag, -0.12 * spasm + 0.3 * sag, 0.04 * thrash + 0.14 * sag),
                spine_turn=0.06 * thrash + 0.1 * sag, neck=-0.25 * spasm + 0.15 * sag, head=-0.35 * spasm + 0.2 * sag,
                head_turn=0.1 * thrash + 0.15 * sag, jaw=0.06 + 0.32 * spasm + 0.2 * sag,
                sac=(1 + 0.05 * sag, 1 + 0.05 * sag, 1 - 0.14 * sag), sac_dead=sd, limb=lm,
                arms={s: (0.4 * spasm - 0.05 * sag, 0.2 * spasm - 0.25 * sag, 0.3 * sag, 0.4 * sag) for s in (1, -1)})


def death(t):
    return pose(**death_state(t))


def dead(t):
    return pose(**death_state(T_DEATH))


key_action('Standing', T_STAND, standing, loop=True)
key_action('Fidget', 3.0, fidget)
key_action('Attack', 1.8, attack)
key_action('Spit', 1.5, spit)
key_action('Cast', 1.8, cast)
key_action('Hit', 0.7, hit)
key_action('Scream', 2.6, scream)
key_action('ShieldRaise', 2.4, shield_raise)
key_action('Enrage', 3.0, enrage)
key_action('Death', T_DEATH, death)
key_action('Dead', 1.0, dead)
reset_pose()
rig.animation_data.action = bpy.data.actions['Standing']
bpy.context.scene.render.fps = FPS
info['clips'] = report
json.dump(info, open(os.path.join(HERE, 'work', 'queen_rig.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, a[1]))
out('saved', a[1])
if len(a) > 2:
    for o in bpy.data.objects:
        o.select_set(o in (body, rig))
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, a[2]), use_selection=True,
                              export_format='GLB', export_yup=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_step=1,
                              export_skins=True, export_all_influences=False, export_materials='NONE',
                              export_reset_pose_bones=True, export_anim_slide_to_zero=True)
    out('preview exported')
