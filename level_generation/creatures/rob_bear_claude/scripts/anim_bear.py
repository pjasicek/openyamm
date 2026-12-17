"""Procedural clips for the bear (quadruped playbook route, keyed at 48 Hz), on the custom-weighted rig.

Built on the rat's scripts (mm6_rat_claude/scripts/anim_rat.py and gait2_rat.py): every paw is planted by its contact
point (the front-most of its lowest vertices), the wrist/ankle follows it through the paw pitch (the heel lifts late in
the stance and the paw rolls over its toes), footholds are shifted along the body so the two-bone chain stays inside
REACH over the sweep. Bear-specific:
  - the front shoulder rides on the scapula, which swings with the paw (back in the stance, forward in the swing): it
    lengthens the short plantigrade front leg's reach as a bear's shoulder blade does;
  - the swing flips the front paw backward (palm up) before it reaches forward flat, the bear's paddling front step;
  - Walking: a heavy four-beat lateral-sequence amble (LH, LF, RH, RF, the same side's feet close together), the hips
    and the shoulder hump roll toward the stance side, the head hangs low and nods at each front footfall;
  - Running: a bounding (rotary) gallop: hind feet land almost together, then the front feet, short stances and a
    gathered suspension; the back rounds as the hind feet swing forward and stretches as the front feet reach.
  - AttackMelee: rise onto the hind and left front, right paw raised high, a forward-and-inward swipe with a head lunge.
  - Hit: flinch back and down, head up and aside. Death: rear in pain, collapse onto the left side; Dead = its last
    pose held 1 s. Standing: breathing; Fidget: head up, sniffing the air, a look aside.
Floor rules every frame: the core (body, head, upper legs) never below the floor, the clip's lowest vertex at least
-1.5 cm; a lying body settles onto the floor.

    anim_bear.py -- <rig.blend> <out anim.blend> [walk speed m/s] [run speed m/s]
"""
import bpy
import json
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posing as P  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
WALK_SPEED = float(argv[2]) if len(argv) > 2 else 1.15
RUN_SPEED = float(argv[3]) if len(argv) > 3 else 2.30
bpy.ops.wm.open_mainfile(filepath=SRC)
rig = bpy.data.objects['Bear_Rig']
mesh = bpy.data.objects['Bear']
FPS = 48              # keys at 48 Hz: at 24 the gallop's interpolated paws dipped 1.1 cm (3.4 world units)
REACH = 0.98
TOE_CLEAR = 0.002
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
V = Vector

LAT_SEQ = {'hind_L': 0.0, 'front_L': 0.2, 'hind_R': 0.5, 'front_R': 0.7}
GALLOP = {'hind_L': 0.0, 'hind_R': 0.08, 'front_L': 0.40, 'front_R': 0.50}
GAITS = {
    # speed (m/s, model units), frames, footfall phases, duty, swing lift front/hind (m), heel lift at push-off and paw
    # tuck in the swing front/hind (deg), body bob (m, at bob_freq per cycle), hips roll and shoulder roll (deg),
    # rocking (hips pitch, deg), back flex (deg), spine yaw, head carriage and nod, scapula swing (deg), body base (m)
    'Walking': dict(speed=WALK_SPEED, frames=28, feet=LAT_SEQ, duty=0.62, lift_f=0.075, lift_h=0.05, heel_f=28,
                    heel_h=32, tuck_f=55, tuck_h=22, bob=0.008, bob_freq=2, bob_phase=0.2, roll=3.5,
                    shoulder_roll=4.0, rock=1.0, rock_phase=0.0, flex=1.5, flex_phase=0.0, yaw=3.0, head_low=7.0,
                    head_nod=3.5, head_yaw=4.0, scap=16, base=-0.02),
    'Running': dict(speed=RUN_SPEED, frames=22, feet=GALLOP, duty=0.34, lift_f=0.10, lift_h=0.08, heel_f=40,
                    heel_h=45, tuck_f=65, tuck_h=35, bob=0.012, bob_freq=1, bob_phase=0.6, roll=1.0,
                    shoulder_roll=1.0, rock=6.0, rock_phase=0.25, flex=9.0, flex_phase=0.9, yaw=1.0, head_low=2.0,
                    head_nod=0.0, head_yaw=1.0, head_level=0.8, scap=22, base=-0.022),
}

P.reset(rig)
for b in rig.pose.bones:
    b.rotation_mode = 'QUATERNION'
bpy.context.view_layer.update()
W = rig.matrix_world
REST = {b.name: (W @ b.matrix).copy() for b in rig.pose.bones}
SIDE = {'L': 1.0, 'R': -1.0}
LIMB = {'front': ('UpperArm', 'ForeArm', 'FrontPaw'), 'hind': ('Thigh', 'Shin', 'HindPaw')}
FEET = [f'{k}_{s}' for k in ('front', 'hind') for s in 'LR']


def bones(foot):
    kind, side = foot.split('_')
    return [f'{n}_{side}' for n in LIMB[kind]]


def head_of(name):
    return (W @ rig.pose.bones[name].head).copy()


def tail_of(name):
    return (W @ rig.pose.bones[name].tail).copy()


SHOULDER = {f: head_of(bones(f)[0]) for f in FEET}
SCAP_PIVOT = {f: head_of(f'Scapula_{f[-1]}') for f in FEET if f.startswith('front')}
WRIST = {f: head_of(bones(f)[2]) for f in FEET}
CHAIN = {f: rig.pose.bones[bones(f)[0]].length + rig.pose.bones[bones(f)[1]].length for f in FEET}


def ss(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def rot(name, axis, deg, pivot=None):
    if abs(deg) > 1e-6:
        P.rotate_world(rig, name, axis, deg, pivot)


def set_world_rot(name, q):
    b = rig.pose.bones[name]
    b.matrix = Matrix.LocRotScale(b.head.copy(), q, Vector((1, 1, 1)))
    bpy.context.view_layer.update()


# ---------------------------------------------------------------- mesh and floor
_names = [g.name for g in mesh.vertex_groups]
_dom = np.array([_names[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in mesh.data.vertices])
CORE = np.array([n.startswith(('Spine', 'Neck', 'Head', 'Thigh', 'UpperArm', 'Scapula', 'Tail')) for n in _dom])
LIMB_MASK = {f: np.isin(_dom, bones(f)) for f in FEET}


def mesh_co():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get('co', co)
    ev.to_mesh_clear()
    co = co.reshape(-1, 3)
    return co @ np.array(mesh.matrix_world.to_3x3()).T + np.array(mesh.matrix_world.translation)


REST_CO = mesh_co()


def contact(foot):
    """The paw's front-most vertex within 6 mm of its lowest one at rest: the point it rolls over at push-off."""
    co = REST_CO[_dom == bones(foot)[2]]
    low = co[co[:, 2] < co[:, 2].min() + 0.006]
    return Vector(low[np.argmin(low[:, 1])])


TOE = {}
PAW_VEC = {}
for _f in FEET:
    c = contact(_f)
    TOE[_f] = Vector((c.x, c.y, TOE_CLEAR))
    PAW_VEC[_f] = TOE[_f] - WRIST[_f]
PAW_LOCAL = {f: (W @ rig.pose.bones[bones(f)[2]].matrix).inverted() @ TOE[f] for f in FEET}


def place_toe(foot, toe, pitch):
    """IK the limb so the paw, pitched by `pitch` degrees (+ = heel up / toes down), has its contact point at `toe`."""
    kind, side = foot.split('_')
    upper, lower, paw = bones(foot)
    q = Quaternion(X, math.radians(pitch))
    wrist = toe - q @ PAW_VEC[foot]
    pole = wrist + (V((SIDE[side] * 0.03, 0.25, 0.08)) if kind == 'front' else V((SIDE[side] * 0.03, -0.25, 0.10)))
    P.two_bone_ik(rig, upper, lower, wrist, pole)
    set_world_rot(paw, q @ REST[paw].to_quaternion())
    return ((W @ rig.pose.bones[paw].matrix @ PAW_LOCAL[foot]) - toe).length


PAW_MASK = {f: _dom == bones(f)[2] for f in FEET}
PAW_FLOOR = -0.002      # the paw's lowest vertex (claw tips at heel lift) at least this high (2.5 world units at 300 = 8 mm)


def plant(foot, toe, pitch):
    """place_toe, then lift the paw by its deficit when a claw tip dips under PAW_FLOOR (the contact point is the
    front-most of the sole's lowest vertices; pitched toes-down the claws below it reach through the floor)."""
    m = place_toe(foot, toe, pitch)
    low = mesh_co()[PAW_MASK[foot], 2].min()
    if low < PAW_FLOOR:
        m = place_toe(foot, toe + V((0, 0, PAW_FLOOR - low)), pitch)
    return m


def body(hips_d=V(), hips_pitch=0.0, hips_roll=0.0, spine_pitch=0.0, spine_yaw=0.0, shoulder_roll=0.0,
         head_pitch=0.0, head_yaw=0.0, head_roll=0.0, tail=0.0):
    root = rig.pose.bones['Spine1']
    root.matrix = Matrix.Translation(hips_d) @ root.matrix
    bpy.context.view_layer.update()
    rot('Spine1', Y, hips_roll)
    rot('Spine1', X, hips_pitch)
    for n, s in (('Spine2', 0.5), ('Spine3', 0.5)):
        rot(n, X, spine_pitch * s)
        rot(n, Z, spine_yaw * s)
    rot('Spine3', Y, shoulder_roll - hips_roll * 0.5)
    rot('Neck1', X, head_pitch * 0.5)
    rot('Head', X, head_pitch * 0.5)
    rot('Neck1', Z, head_yaw * 0.6)
    rot('Head', Z, head_yaw * 0.4)
    rot('Head', Y, head_roll)
    rot('Tail1', Z, tail)


def scapula(foot, deg):
    rot(f'Scapula_{foot[-1]}', X, deg)


def scap_shoulder(foot, deg):
    """Where the shoulder joint sits with the scapula swung by deg (for planning, body at rest)."""
    pv = SCAP_PIVOT[foot]
    return pv + Quaternion(X, math.radians(deg)) @ (SHOULDER[foot] - pv)


def lift_root(dz):
    root = rig.pose.bones['Spine1']
    root.matrix = Matrix.Translation(V((0, 0, dz))) @ root.matrix
    bpy.context.view_layer.update()


def floor_fit():
    """Lift the whole bear when the core sinks under the floor."""
    co = mesh_co()
    low = co[CORE, 2].min()
    if low < -0.004:
        lift_root(-low)


def clamp_limbs(feet=FEET):
    """A limb through the floor (the body lying on its side) swings up about its upper joint until it clears."""
    for foot in feet:
        mask = LIMB_MASK[foot]
        upper = bones(foot)[0]
        for _ in range(15):
            low = mesh_co()[mask, 2].min()
            if low > -0.002:
                break
            b = rig.pose.bones[upper]
            d = (b.tail - b.head).normalized()
            axis = d.cross(Z)
            if axis.length < 1e-3:
                axis = X.copy()
            axis.normalize()
            P.rotate_world(rig, upper, axis, -6.0)
            if mesh_co()[mask, 2].min() < low:
                P.rotate_world(rig, upper, axis, 12.0)


# ---------------------------------------------------------------- gaits
def paw_pitch(c, foot, q, duty):
    """Pitch over the stance (the heel lifts over its last 40 %) and the swing (the paw flips back, then reaches flat)."""
    front = foot.startswith('front')
    heel = c['heel_f'] if front else c['heel_h']
    if q < duty:
        return heel * ss((q / duty - 0.6) / 0.4)
    u = (q - duty) / (1 - duty)
    tuck = c['tuck_f'] if front else c['tuck_h']
    return heel * (1 - ss(u / 0.3)) + tuck * math.sin(math.pi * min(1.0, u / 0.75))


def foot_y(c, q, duty, s):
    """Toe offset along the body (+ = backward) over the cycle, and the swing fraction (None in the stance)."""
    if q < duty:
        return -s / 2 + s * (q / duty), None
    u = (q - duty) / (1 - duty)
    return s / 2 - s * ss(u), u


def plan(c, foot, stride):
    """Shift of the foothold along the body (dy, + = backward) keeping wrist/ankle within REACH over the stance."""
    s = stride * c['duty']
    best = None
    for dy in np.linspace(-0.16, 0.16, 65):
        worst = 0.0
        for k in np.linspace(0, 1, 11):
            off = -s / 2 + s * k
            toe = V((TOE[foot].x, TOE[foot].y + dy + off, TOE[foot].z))
            a = (c['heel_f'] if foot.startswith('front') else c['heel_h']) * ss((k - 0.6) / 0.4)
            wrist = toe - Quaternion(X, math.radians(a)) @ PAW_VEC[foot]
            if foot.startswith('front'):
                sh = scap_shoulder(foot, c['scap'] * (2 * k - 1))
            else:
                sh = SHOULDER[foot]
            worst = max(worst, (wrist - (sh + V((0, 0, c['base'] - c['bob'])))).length / CHAIN[foot])
        cost = 100 * max(0.0, worst - REACH) + abs(dy)
        if best is None or cost < best[0]:
            best = (cost, dy, worst)
    return best


MISSES = {}


def gait(p, c, centres, stride):
    P.reset(rig)
    rock = c['rock'] * math.sin(2 * math.pi * (p - c['rock_phase']))
    flex = c['flex'] * math.cos(2 * math.pi * (p - c['flex_phase']))
    bob = c['base'] - c['bob'] * (0.5 + 0.5 * math.cos(2 * math.pi * c['bob_freq'] * (p - c['bob_phase'])))
    hroll = c['roll'] * math.sin(2 * math.pi * (p - 0.25))
    sroll = c['shoulder_roll'] * math.sin(2 * math.pi * (p - 0.45))
    nod = c['head_nod'] * math.cos(4 * math.pi * (p - 0.2))
    level = c.get('head_level', 0.0)
    body(hips_d=V((0, 0, bob)), hips_pitch=rock - 0.6 * flex, hips_roll=hroll, spine_pitch=flex,
         spine_yaw=c['yaw'] * math.sin(2 * math.pi * p), shoulder_roll=sroll,
         head_pitch=c['head_low'] + nod - level * (rock + flex), head_yaw=-c['head_yaw'] * math.sin(2 * math.pi * p),
         tail=8 * math.sin(2 * math.pi * (p - 0.15)))
    duty = c['duty']
    s = stride * duty
    # the scapulae first (they carry the shoulders), then the legs
    for foot, phase in c['feet'].items():
        if foot.startswith('front'):
            y, _ = foot_y(c, (p - phase) % 1.0, duty, s)
            scapula(foot, c['scap'] * (2 * y / s))
    miss = 0.0
    for foot, phase in c['feet'].items():
        q = (p - phase) % 1.0
        y, u = foot_y(c, q, duty, s)
        z = 0.0
        if u is not None:
            z = (c['lift_f'] if foot.startswith('front') else c['lift_h']) * math.sin(math.pi * u)
        pitch = paw_pitch(c, foot, q, duty)
        m = plant(foot, V((TOE[foot].x, TOE[foot].y + centres[foot] + y, TOE[foot].z + z)), pitch)
        if m > 0.004:
            MISSES.setdefault(foot, []).append((round(p, 2), round(q, 2), round(m * 1000, 1)))
        miss = max(miss, m)
    return miss


# ---------------------------------------------------------------- keyed clips
def keyed(keys, t):
    """keys: list of (time, params dict); smoothstep interpolation per segment."""
    for (t0, a), (t1, b) in zip(keys[:-1], keys[1:]):
        if t <= t1:
            u = ss((t - t0) / max(t1 - t0, 1e-6))
            out = {}
            for k in set(a) | set(b):
                va, vb = a.get(k), b.get(k)
                if isinstance(va, Vector) or isinstance(vb, Vector):
                    out[k] = (va if va is not None else V()).lerp(vb if vb is not None else V(), u)
                else:
                    out[k] = (va or 0.0) + ((vb or 0.0) - (va or 0.0)) * u
            return out
    return keys[-1][1]


def generic(pr, legs_free=False, swipe=False):
    P.reset(rig)
    body(hips_d=pr.get('hips', V()), hips_pitch=pr.get('hips_pitch', 0.0), hips_roll=pr.get('roll', 0.0),
         spine_pitch=pr.get('spine', 0.0), spine_yaw=pr.get('yaw', 0.0), shoulder_roll=pr.get('sroll', 0.0),
         head_pitch=pr.get('head', 0.0), head_yaw=pr.get('head_yaw', 0.0), head_roll=pr.get('head_roll', 0.0),
         tail=pr.get('tail', 0.0))
    for side in 'LR':
        rot(f'Scapula_{side}', X, pr.get('scap_' + side, 0.0))
    if legs_free:
        for side in 'LR':
            for kind, (u, lo, sp) in (('front', ('fu', 'fl', 'fs')), ('hind', ('hu', 'hl', 'hs'))):
                ub, lb, _ = bones(f'{kind}_{side}')
                rot(ub, Y, pr.get(sp, 0.0) * SIDE[side])
                rot(ub, X, pr.get(u, 0.0))
                rot(lb, X, pr.get(lo, 0.0))
        return 0.0
    miss = 0.0
    for foot in FEET:
        if swipe and foot == 'front_R':
            # the swiping arm by FK on the body: upper arm forward/up (ru, - = forward), out (ry), elbow (rl), wrist (rp)
            ub, lb, pw = bones(foot)
            rot(ub, Y, pr.get('ry', 0.0))
            rot(ub, X, pr.get('ru', 0.0))
            rot(lb, X, pr.get('rl', 0.0))
            rot(pw, X, pr.get('rp', 0.0))
            continue
        off = pr.get(foot, V())
        mm = plant(foot, TOE[foot] + off, pr.get("pitch_" + foot, 0.0))
        if mm > 0.02:
            MISSES.setdefault("generic " + foot, []).append(round(mm * 1000, 1))
        miss = max(miss, mm)
    return miss


def standing(t):
    T = 3.0
    b = math.sin(2 * math.pi * t / T)
    return generic({'spine': -1.0 * b, 'hips': V((0, 0, 0.003 * b)), 'head': 3 + 1.5 * b,
                    'head_yaw': 5 * math.sin(2 * math.pi * t / T + 0.6), 'sroll': 0.8 * math.sin(2 * math.pi * t / T),
                    'tail': 4 * math.sin(2 * math.pi * t / T)})


def fidget(t):
    u = t / 2.0
    env = math.sin(math.pi * u) ** 2
    sniff = 2.5 * math.sin(2 * math.pi * 7 * u) * ss((u - 0.2) / 0.15) * (1 - ss((u - 0.65) / 0.15))
    return generic({'head': 3 - 22 * env + sniff, 'head_yaw': 18 * math.sin(math.pi * ss((u - 0.3) / 0.5)) * env,
                    'head_roll': -6 * env * math.sin(math.pi * ss((u - 0.3) / 0.5)), 'spine': -3 * env,
                    'hips': V((0, 0.01 * env, 0.004 * env)), 'sroll': 1.5 * env, 'tail': 6 * env})


ATTACK = [
    # rise back onto the hind and left front, the right arm raised (46 deg: past about 60 the shoulder skin tears) and out with the claws hooked (0.30), a
    # forward-and-inward swipe with a lunge and a head snap (impact 0.45), the paw follows through to the floor and
    # the bear settles back (1.0)
    (0.00, {}),
    (0.30, {'hips': V((0, 0.06, 0.015)), 'hips_pitch': -15, 'spine': -7, 'head': -14, 'head_yaw': 8, 'roll': 6,
            'sroll': 10, 'scap_R': -10, 'tail': 5, 'ru': -46, 'ry': 10, 'rl': 100, 'rp': 45,
            'front_L': V((0.01, 0.0, 0.15)), 'pitch_front_L': -15, 'pitch_hind_L': 10, 'pitch_hind_R': 10}),
    (0.45, {'hips': V((0, -0.07, -0.005)), 'hips_pitch': -2, 'spine': 3, 'head': 10, 'head_yaw': -12, 'roll': -4,
            'sroll': -8, 'yaw': 8, 'scap_R': -12, 'ru': -50, 'ry': -16, 'rl': 30, 'rp': 30,
            'front_L': V((0.0, -0.02, 0.0)), 'pitch_hind_L': 16, 'pitch_hind_R': 16}),
    (0.58, {'hips': V((0, -0.08, -0.012)), 'hips_pitch': 1, 'spine': 4, 'head': 12, 'head_yaw': -8, 'roll': -3,
            'sroll': -5, 'yaw': 6, 'scap_R': -6, 'ru': -30, 'ry': -14, 'rl': 30, 'rp': 35,
            'front_L': V((0.0, -0.02, 0.0)), 'pitch_hind_L': 12, 'pitch_hind_R': 12}),
    (1.00, {}),
]
HIT = [
    # a heavy flinch: thrown back and down, head jerked up and aside, front paws shuffle back, then recover
    (0.00, {}),
    (0.10, {'hips': V((0, 0.07, -0.03)), 'hips_pitch': -6, 'spine': 6, 'head': -26, 'head_yaw': 20, 'head_roll': 12,
            'roll': 6, 'sroll': -7, 'tail': -10,
            'front_L': V((0.02, 0.05, 0.0)), 'front_R': V((-0.02, 0.04, 0.0)),
            'pitch_hind_L': 10, 'pitch_hind_R': 10}),
    (0.28, {'hips': V((0, 0.06, -0.025)), 'hips_pitch': -4, 'spine': 5, 'head': -16, 'head_yaw': 14, 'head_roll': 8,
            'roll': 4, 'sroll': -4,
            'front_L': V((0.02, 0.05, 0.0)), 'front_R': V((-0.02, 0.04, 0.0)),
            'pitch_hind_L': 6, 'pitch_hind_R': 6}),
    (0.65, {}),
]
DEATH = [
    (0.00, {}),
    (0.30, {'hips': V((0, 0.04, 0.02)), 'hips_pitch': -16, 'spine': -6, 'head': -22, 'head_yaw': 8, 'fu': -35,
            'fl': 30, 'fs': 6, 'hu': -8, 'hl': 6}),
    (0.70, {'hips': V((0, 0.06, -0.08)), 'hips_pitch': -4, 'roll': 45, 'spine': 4, 'head': -4, 'head_yaw': -10,
            'fu': -20, 'fl': 45, 'fs': 20, 'hu': -15, 'hl': 25, 'hs': 15}),
    (1.10, {'hips': V((0, 0.06, -0.17)), 'hips_pitch': 0, 'roll': 88, 'spine': 8, 'head': 12, 'head_yaw': -6,
            'head_roll': 12, 'fu': 10, 'fl': 35, 'fs': 18, 'hu': 15, 'hl': 35, 'hs': 12, 'tail': 10}),
    (1.50, {'hips': V((0, 0.06, -0.17)), 'hips_pitch': 0, 'roll': 90, 'spine': 9, 'head': 14, 'head_yaw': -6,
            'head_roll': 14, 'fu': 14, 'fl': 40, 'fs': 18, 'hu': 18, 'hl': 40, 'hs': 12, 'tail': 10}),
]


def settle(t, t0, t1):
    """Lay a falling body onto the floor: from t0 to t1 the lowest vertex is drawn to the floor."""
    w = ss((t - t0) / (t1 - t0))
    if w > 0:
        low = mesh_co()[:, 2].min()
        if low > 0.002:
            lift_root(-(low - 0.002) * w)


def attack(t):
    m = generic(keyed(ATTACK, t), swipe=True)
    clamp_limbs(['front_R'])
    return m


def death(t):
    m = generic(keyed(DEATH, t), legs_free=True)
    clamp_limbs()
    settle(t, 0.55, 1.05)
    return m


# ---------------------------------------------------------------- keying
def key_action(name, n, loop, fn, fit=True):
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    if rig.animation_data is None:
        rig.animation_data_create()
    rig.animation_data.action = None
    poses, lows, core_lows, miss = [], [], [], 0.0
    for f in range(n + 1):
        t = (f % n) / FPS if loop else f / FPS
        miss = max(miss, fn(t) or 0.0)
        if fit:
            floor_fit()
        co = mesh_co()
        lows.append(float(co[:, 2].min()))
        core_lows.append(float(co[CORE, 2].min()))
        poses.append({b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in rig.pose.bones})
    rig.animation_data.action = act
    if len(getattr(act, 'slots', [])):
        rig.animation_data.action_slot = act.slots[0]
    prev = {}
    for f, pose in enumerate(poses):
        for b in rig.pose.bones:
            q, loc = pose[b.name]
            if b.name in prev and prev[b.name].dot(q) < 0:
                q = -q
            prev[b.name] = q
            b.rotation_quaternion = q
            b.location = loc
            b.keyframe_insert('rotation_quaternion', frame=f)
            b.keyframe_insert('location', frame=f)
    act.use_frame_range = True
    act.frame_start, act.frame_end = 0, n
    rig.animation_data.action = None
    return {'frames': n, 'seconds': n / FPS, 'lowest': [min(lows), max(lows)], 'core_lowest': min(core_lows),
            'toe_miss': miss}


info = {'fps': FPS}
for name, c in GAITS.items():
    T = c['frames'] / FPS
    stride = c['speed'] * T
    centres = {}
    for foot in FEET:
        cost, dy, worst = plan(c, foot, stride)
        centres[foot] = dy
        print(f'PLAN {name} {foot}: dy {dy:+.3f} reach {worst:.2f} of chain', flush=True)
    r = key_action(name, c['frames'], True, lambda p, c=c, centres=centres, stride=stride:
                   gait(p * FPS / c['frames'], c, centres, stride), fit=False)
    r.update({'stride': round(stride, 4), 'authored_speed': c['speed'], 'sweep': round(stride * c['duty'], 4),
              'duty': c['duty'], 'feet': c['feet']})
    info[name] = r
    for foot, rows in MISSES.items():
        print(f'MISS {name} {foot}: {rows[:6]}', flush=True)
    MISSES.clear()
for name, (sec, loop, fn) in {'Standing': (3.0, True, standing), 'Fidget': (2.0, False, fidget),
                              'AttackMelee': (1.0, False, attack),
                              'Hit': (0.65, False, lambda t: generic(keyed(HIT, t))),
                              'Death': (1.5, False, death)}.items():
    info[name] = key_action(name, int(round(sec * FPS)), loop, fn)
    for k, rows in MISSES.items():
        print(f"MISS {name} {k}: n={len(rows)} max {max(rows)} mm", flush=True)
    MISSES.clear()
info['Dead'] = key_action('Dead', FPS, False, lambda t: death(1.5))
for name, r in info.items():
    if name != 'fps':
        print(f'CLIP {name}: {r["seconds"]:.3f} s, lowest {r["lowest"][0] * 100:+.2f}..{r["lowest"][1] * 100:+.2f} cm, '
              f'core {r["core_lowest"] * 100:+.2f} cm, toe miss {r["toe_miss"] * 1000:.1f} mm'
              + (f', stride {r["stride"]} m, sweep {r["sweep"]} m' if 'stride' in r else ''), flush=True)
json.dump(info, open(os.path.join(HERE, 'work', 'anim_info.json'), 'w'), indent=1)
P.reset(rig)
sc = bpy.context.scene
sc.render.fps = FPS
sc.render.fps_base = 1
rig.animation_data.action = bpy.data.actions['Standing']
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
