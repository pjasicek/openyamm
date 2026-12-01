"""Procedural clips for the Annihilator (quadruped playbook: an own rigid rig, legs on IK footholds, every frame checked
against the floor). Native Xeen frames (Darkside image 2, front only): 002.mon an idle with no visible motion;
002.att 0 both guns turned to the viewer, 1-2 both guns firing with flashes, 3 the machine blown apart (its death).

Legs (L1 front left, R1 front right, L2 back left, R2 back right; L = +X, forward -Y): the blade tip is the foothold.
Per frame the blade keeps its rest orientation turned with the leg's heading (yaw about the hip) plus a pitch (> 0
swings the tip out and up); the ankle target is the tip minus that blade, and Femur + Tibia reach it by two-bone IK
with the knee pole below the leg (`kup` moves the pole above: the legs buckle knee-up as it collapses).
Gait: diagonal pairs (L1 + R2, R1 + L2), the tips planted on the floor and sliding back at the body's speed.
Guns: Gun_s turns about its elbow in the torso frame (pitch > 0 raises the muzzle, `conv` turns both toward the
middle) and recoils along its axis; Barrel_s spins about the gun axis (keyed angle; every clip that spins ends on a
whole turn, so loops and blends meet the rest pose).
Floor rules every frame: the core (pelvis, torso, guns) is lifted when it sinks ('ground' mode puts the lowest core point
on the floor for the corpse); a leg whose vertices dip under the floor gets its tip target raised.

  Standing      2.0 s loop   hydraulic bob, the torso sways and scans a little, the guns drift
  Walking       0.8 s loop   diagonal pairs, 0.70 m per cycle
  Running       0.55 s loop  the same, lower, 1.00 m per cycle
  AttackRanged  1.0 s        braces and aims both guns at the party, the barrels spin up; FIRES at 0.50 s (recoil,
                             torso jolt), two more kicks while spinning, spins down (one full turn in all)
  Attack        1.0 s        rears back on the hind legs, the front blades rise, stab forward and down at the party:
                             IMPACT 0.47 s at their furthest reach; recovers
  Hit           0.5 s        jolts back and twists, the guns flinch up
  Death         1.5 s        shudders (explosion burst from the engine), the legs splay out, the body drops onto its
                             folded legs (knees and flattened blades on the floor), the torso and guns slump forward
  Dead          1.0 s        Death's last pose
  Fidget        2.0 s        the torso scans left then right with the guns, a test spin of the barrels, a front leg taps
Reads work/anim_base.blend (UV master), writes work/anim_v1.blend and work/anim_info.json.
Usage: anim.py [clip ...]  (a partial rerun keeps the other clips of anim_v1.blend)"""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posing as P

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(HERE, 'work')
_only = '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 1
_base = 'anim_base.blend' if os.path.exists(os.path.join(WORK, 'anim_base.blend')) else 'rig_v1.blend'
_src = 'anim_v1.blend' if _only and os.path.exists(os.path.join(WORK, 'anim_v1.blend')) else _base
bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK, _src))
rig = bpy.data.objects['Annihilator_Rig']; mesh = bpy.data.objects['Annihilator']
J = json.load(open(os.path.join(WORK, 'joints.json')))
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
FPS = 30
SIDES = {'L': 1.0, 'R': -1.0}
LEGS = ('L1', 'R1', 'L2', 'R2')
PAIR_A = ('L1', 'R2')

if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.rotation_mode = 'QUATERNION'
P.reset(rig)
pbn = rig.pose.bones
W = rig.matrix_world
REST = {b.name: b.matrix.copy() for b in pbn}
HIP = {k: Vector(J['legs'][k]['hip']) for k in LEGS}
KNEE = {k: Vector(J['legs'][k]['knee']) for k in LEGS}
ANKLE = {k: Vector(J['legs'][k]['ankle']) for k in LEGS}
TIP = {k: Vector(J['legs'][k]['tip']) for k in LEGS}
NRM = {k: Vector(J['legs'][k]['normal']) for k in LEGS}
BLADEV = {k: TIP[k] - ANKLE[k] for k in LEGS}
BODYC = pbn['Body'].head.copy()


def ss(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def bump(t, a, b):
    if t <= a or t >= b:
        return 0.0
    return math.sin(math.pi * (t - a) / (b - a)) ** 2


_dg = bpy.context.evaluated_depsgraph_get()
_names = [g.name for g in mesh.vertex_groups]
_dom = np.array([_names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices])
LEGMASK = {k: np.isin(_dom, (f'Femur_{k}', f'Tibia_{k}', f'Blade_{k}')) for k in LEGS}
CORE = np.isin(_dom, ('Body', 'Torso', 'Gun_L', 'Gun_R', 'Barrel_L', 'Barrel_R'))


def mesh_co():
    ev = mesh.evaluated_get(_dg); me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); ev.to_mesh_clear()
    co = co.reshape(-1, 3)
    return co @ np.array(W.to_3x3()).T + np.array(W.translation)


def move_root(d):
    root = pbn['Body']
    root.matrix = Matrix.Translation(d) @ root.matrix
    bpy.context.view_layer.update()


LIFT = [0.0]      # the floor rule's body lift of the current frame, applied inside body() so the legs follow it


def floor_need(co, mode):
    low = co[CORE, 2].min()
    if mode == 'ground':
        return -low + 0.003
    return -low if low < -0.004 else 0.0


def bone_q(name):
    return (pbn[name].matrix @ REST[name].inverted()).to_quaternion()


def carried(point, bone='Body'):
    return pbn[bone].matrix @ REST[bone].inverted() @ point


def set_world_rot(name, q):
    b = pbn[name]
    b.matrix = Matrix.LocRotScale(b.head.copy(), q, b.matrix.to_scale()); bpy.context.view_layer.update()


def body(fwd=0.0, lift=0.0, pitch=0.0, roll=0.0, yaw=0.0, side=0.0):
    """pitch > 0 raises the front, roll > 0 lowers the left (+X) side, yaw > 0 turns the front toward +X."""
    lift += LIFT[0]
    move_root(Vector((side, -fwd, lift)))
    c = BODYC + Vector((side, -fwd, lift))
    if yaw:
        P.rotate_world(rig, 'Body', Z, yaw, c)
    if pitch:
        P.rotate_world(rig, 'Body', X, -pitch, c)
    if roll:
        P.rotate_world(rig, 'Body', Y, roll, c)


def torso(lean=0.0, turn=0.0, tilt=0.0):
    """lean > 0 tips the chest forward, turn > 0 turns it toward +X, tilt > 0 lowers its left (+X) side."""
    bq = bone_q('Body')
    if turn:
        P.rotate_world(rig, 'Torso', bq @ Z, turn)
    if lean:
        P.rotate_world(rig, 'Torso', bq @ X, lean)
    if tilt:
        P.rotate_world(rig, 'Torso', bq @ Y, tilt)


# The narrow carriage (2026-12-01, walls in FD-01 and DD-22: the row's collision radius is 63): outside AttackRanged
# the guns are pulled in against the body and turned a little inward, the pauldrons fold up and back, the legs stand
# tucked in. `open` 1 is D2's wide pose (the guns out, the pauldrons spread), used only while it fires.
CARRIAGE = {'gin': 0.10, 'gback': 0.10, 'gconv': 5.0, 'praise': 35.0, 'pback': 56.0, 'ltuck': 0.22, 'lbp': -10.0}


def pauldron(s, open=0.0):
    """Fold the pauldron up (raise) and back (sweep) about its inner end by (1 - open) of the carriage."""
    sg = SIDES[s]; k = 1.0 - open
    if k <= 0:
        return
    tq = bone_q('Torso')
    P.rotate_world(rig, f'Pauldron_{s}', tq @ Y, -sg * CARRIAGE['praise'] * k)
    P.rotate_world(rig, f'Pauldron_{s}', tq @ Z, sg * CARRIAGE['pback'] * k)


def gun(s, pitch=0.0, conv=0.0, recoil=0.0, spin=0.0, open=0.0):
    """pitch > 0 raises the muzzle, conv > 0 turns it toward the middle, recoil (m) pulls it back along its axis,
    spin (degrees) turns the barrel cluster about the gun axis; open < 1 pulls the gun in (the carriage)."""
    sg = SIDES[s]
    tq = bone_q('Torso')
    if open < 1.0:
        b = pbn[f'Gun_{s}']
        b.matrix = Matrix.Translation(tq @ (X * (-sg * CARRIAGE['gin']) + Y * CARRIAGE['gback']) * (1 - open)) @ b.matrix
        bpy.context.view_layer.update()
        conv += CARRIAGE['gconv'] * (1 - open)
    if conv:
        P.rotate_world(rig, f'Gun_{s}', tq @ Z, -sg * conv)
    if pitch:
        P.rotate_world(rig, f'Gun_{s}', tq @ X, -pitch)
    if recoil:
        b = pbn[f'Gun_{s}']
        ax = (b.matrix.to_3x3() @ Vector((0, 1, 0))).normalized()      # bone Y: elbow -> muzzle
        b.matrix = Matrix.Translation(-ax * recoil) @ b.matrix; bpy.context.view_layer.update()
    b = pbn[f'Barrel_{s}']
    b.rotation_quaternion = Quaternion(Vector((0, 1, 0)), math.radians(spin * sg))
    bpy.context.view_layer.update()


ADJ = {}


def leg(k, off=Vector(), pitch=0.0, kup=0.0, carry=0.0):
    """Blade tip at its rest foothold + off (world); `carry` moves the rest foothold with the Body (0..1)."""
    tip = TIP[k].copy()
    rad = TIP[k] - HIP[k]; rad.z = 0; rad.normalize()
    tip = tip - rad * CARRIAGE['ltuck']                       # the tucked stance (the carriage)
    pitch = pitch + CARRIAGE['lbp']
    if carry:
        tip = tip.lerp(carried(tip), carry)
    tip = tip + off + Vector((0, 0, ADJ.get(k, 0.0)))
    hip = carried(HIP[k])
    d0 = (TIP[k] - HIP[k]); d0.z = 0
    d1 = (tip - hip); d1.z = 0
    yaw = math.atan2(d1.y, d1.x) - math.atan2(d0.y, d0.x)
    q = Quaternion(Z, yaw)
    nrm = q @ NRM[k]
    if pitch:
        q = Quaternion(nrm, math.radians(pitch)) @ q          # about out x Z: + swings the tip out and up
    ankle = tip - q @ BLADEV[k]
    out = d1.normalized() if d1.length > 1e-4 else Vector((1, 0, 0))
    mid = (hip + ankle) / 2
    # the knee pole swings round the outward side (below -> far out -> above) so the knee never flips through the leg
    pole = mid + out * (0.15 + 0.6 * math.sin(math.pi * kup)) + Z * (-0.6 * math.cos(math.pi * kup))
    P.two_bone_ik(rig, f'Femur_{k}', f'Tibia_{k}', ankle, pole)
    set_world_rot(f'Blade_{k}', q @ REST[f'Blade_{k}'].to_quaternion())


# ---------------------------------------------------------------- locomotion
def limb_cycle(p, duty, half, lift):
    if p < duty:
        q = p / duty
        return -half + 2 * half * q, 0.0, 0.0
    s = (p - duty) / (1 - duty)
    k = ss(s)
    return half - 2 * half * k, lift * math.sin(math.pi * s), math.sin(math.pi * s)


def gait(t, T, D, duty, lift, bob, sway, lean=0.0, low=0.0):
    u = (t / T) % 1.0
    body(lift=-low + bob * math.cos(4 * math.pi * u), pitch=-0.6 * math.cos(4 * math.pi * u),
         roll=sway * math.sin(2 * math.pi * u), yaw=0.5 * sway * math.sin(2 * math.pi * u))
    torso(lean=lean + 0.8 * math.sin(4 * math.pi * u + 0.6), turn=-0.8 * sway * math.sin(2 * math.pi * u + 0.5))
    for s in SIDES:
        gun(s, pitch=1.0 * math.sin(4 * math.pi * u + 1.2))
        pauldron(s)
    half = D * duty / 2
    for k in LEGS:
        ph = (u + (0.0 if k in PAIR_A else 0.5)) % 1.0
        y, h, sw = limb_cycle(ph, duty, half, lift)
        leg(k, Vector((0, y, h)), pitch=14 * sw)


# ---------------------------------------------------------------- keyed actions
def keyed(keys, t):
    """A per-side key (l_x) missing from a key takes that key's shared value (x), not 0."""
    keys = sorted(keys, key=lambda k: k[0])
    sided = {n for _, d in keys for n in d if n[:2] in ('l_', 'r_')}
    keys = [(t0, {**{n: d.get(n[2:], 0.0) for n in sided}, **d}) for t0, d in keys]
    if t <= keys[0][0]:
        return dict(keys[0][1])
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = ss((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            return {n: a.get(n, 0.0) + (b.get(n, 0.0) - a.get(n, 0.0)) * k for n in set(a) | set(b)}
    return dict(keys[-1][1])


def generic(k, spin=0.0):
    """k: body (fwd lift pitch roll yaw), torso (lean turn tilt), guns (gp, conv, rec; l_/r_ per side), legs: per leg
    tip offsets f1/u1 (front pair forward/up), f2/u2 (back pair), out (radial slide of every tip), bp1/bp2 blade
    pitch, kup (knee pole up), carry (footholds follow the body)."""
    body(fwd=k.get('fwd', 0), lift=k.get('lift', 0), pitch=k.get('pitch', 0), roll=k.get('roll', 0),
         yaw=k.get('yaw', 0))
    torso(lean=k.get('lean', 0), turn=k.get('turn', 0), tilt=k.get('tilt', 0))
    for s in SIDES:
        pre = s.lower() + '_'
        g = lambda n: k.get(pre + n, k.get(n, 0.0))
        gun(s, pitch=g('gp'), conv=g('conv'), recoil=g('rec'), spin=spin, open=k.get('open', 0.0))
        pauldron(s, open=k.get('popen', k.get('open', 0.0)))
    for leg_k in LEGS:
        front = leg_k[1] == '1'
        sfx = '1' if front else '2'
        own = lambda n: k.get(f'{leg_k.lower()}_{n}', k.get(n + sfx, 0.0))
        d = TIP[leg_k] - HIP[leg_k]; d.z = 0; d.normalize()
        off = Vector((0, -own('f'), own('u'))) + d * k.get('out', 0.0)
        leg(leg_k, off, pitch=own('bp'), kup=k.get('kup', 0.0), carry=k.get('carry', 0.0))


def spin_profile(t, t0, t1, t2, t3, turns=1.0):
    """Barrel angle (degrees): accelerate over [t0, t1], full speed to t2, slow down over [t2, t3]; `turns` in all."""
    a, b, c = t1 - t0, t2 - t1, t3 - t2
    vmax = 360.0 * turns / (a / 2 + b + c / 2)
    if t <= t0:
        return 0.0
    if t <= t1:
        x = t - t0; return vmax * x * x / (2 * a)
    if t <= t2:
        return vmax * a / 2 + vmax * (t - t1)
    if t <= t3:
        x = t - t2; return vmax * (a / 2 + b) + vmax * (x - x * x / (2 * c))
    return 360.0 * turns


# AttackRanged: brace (lower a little, lean in), both guns aim at the party and converge; fire at 0.50 s with recoil
# while it fires the guns swing out to D2's pose; the pauldrons open only part way (walls: FD-01, DD-22)
AIM = {'lift': -0.03, 'pitch': -2, 'lean': 4, 'gp': 3, 'conv': 3, 'open': 1.0, 'popen': 0.1}
ATTACK_RANGED = [(0.0, {}),
                 (0.30, {**AIM}),
                 (0.46, {**AIM, 'lean': 4.5}),
                 (0.50, {**AIM, 'lean': 1.5, 'fwd': -0.02, 'rec': 0.045, 'gp': 6}),
                 (0.56, {**AIM, 'rec': 0.008, 'gp': 3.5}),
                 (0.60, {**AIM, 'lean': 2.5, 'fwd': -0.012, 'rec': 0.035, 'gp': 5.5}),
                 (0.66, {**AIM, 'rec': 0.006, 'gp': 3.5}),
                 (0.70, {**AIM, 'lean': 3, 'fwd': -0.008, 'rec': 0.028, 'gp': 5}),
                 (0.76, {**AIM, 'rec': 0.0}),
                 (1.0, {})]
# Attack (melee): rears back on the hind legs, the front blades rise high, then stab forward and down at the party
ATTACK = [(0.0, {}),
          (0.28, {'pitch': 9, 'fwd': -0.05, 'lift': 0.04, 'lean': -6, 'gp': 3, 'f1': -0.02, 'u1': 0.22, 'bp1': 35,
                  'f2': 0.02}),
          (0.34, {'pitch': 10, 'fwd': -0.055, 'lift': 0.045, 'lean': -7, 'gp': 4, 'f1': -0.02, 'u1': 0.24,
                  'bp1': 38, 'f2': 0.02}),
          (0.47, {'pitch': -6, 'fwd': 0.10, 'lift': -0.02, 'lean': 8, 'gp': -4, 'f1': 0.30, 'u1': 0.03, 'bp1': -12,
                  'f2': 0.06}),
          (0.60, {'pitch': -5, 'fwd': 0.09, 'lift': -0.02, 'lean': 7, 'gp': -3, 'f1': 0.28, 'u1': 0.0, 'bp1': -10,
                  'f2': 0.05}),
          (0.82, {'pitch': -1, 'fwd': 0.02, 'lean': 1, 'f1': 0.06, 'u1': 0.05, 'bp1': 5}),
          (1.0, {})]
HIT = [(0.0, {}),
       (0.12, {'fwd': -0.07, 'lift': 0.02, 'pitch': 6, 'roll': -3, 'yaw': 4, 'lean': -8, 'turn': 3, 'tilt': -2,
               'gp': 5, 'l_gp': 7, 'conv': -3}),
       (0.24, {'fwd': -0.03, 'pitch': 2, 'roll': -2, 'yaw': 2, 'lean': -3, 'turn': 3, 'tilt': -1, 'gp': 2,
               'l_gp': 2.5}),
       (0.5, {})]
FIDGET = [(0.0, {}),
          (0.40, {'turn': 9, 'yaw': 2, 'conv': -2, 'l_gp': 4, 'r_gp': -2}),
          (0.75, {'turn': 9, 'yaw': 2, 'conv': -2, 'l_gp': 4, 'r_gp': -2}),
          (1.15, {'turn': -8, 'yaw': -2, 'conv': 2, 'l_gp': -2, 'r_gp': 4, 'l1_u': 0.10, 'l1_f': 0.04, 'l1_bp': 20}),
          (1.30, {'turn': -8, 'yaw': -2, 'conv': 2, 'l_gp': -2, 'r_gp': 4, 'l1_u': 0.0, 'l1_f': 0.06}),
          (1.42, {'turn': -8, 'yaw': -2, 'l_gp': -2, 'r_gp': 4, 'l1_u': 0.08, 'l1_f': 0.05, 'l1_bp': 15}),
          (1.56, {'turn': -7, 'yaw': -1, 'l1_u': 0.0, 'l1_f': 0.04}),
          (2.0, {})]
# collapse: the legs splay out, the body drops onto its folded legs (knees and blades on the floor), torso and guns
# slump forward
DEATH = [(0.0, {}),
         (0.18, {'lift': 0.03, 'pitch': 6, 'roll': -4, 'lean': -6, 'turn': 6, 'gp': 6, 'l_gp': 8}),
         (0.36, {'lift': 0.01, 'pitch': -3, 'roll': 5, 'lean': 4, 'turn': -6, 'gp': -4, 'r_gp': 6, 'out': 0.04}),
         (0.80, {'lift': -0.24, 'pitch': -3, 'roll': 3, 'lean': 7, 'turn': -4, 'tilt': 4, 'gp': -3, 'conv': -6,
                 'out': 0.22, 'bp1': 48, 'bp2': 48}),
         (1.05, {'lift': -0.30, 'pitch': -3, 'roll': 4, 'lean': 10, 'turn': -5, 'tilt': 5, 'gp': -5, 'conv': -8,
                 'out': 0.26, 'bp1': 55, 'bp2': 55}),
         (1.5, {'lift': -0.30, 'pitch': -3, 'roll': 4, 'lean': 10.5, 'turn': -5, 'tilt': 5, 'gp': -5.5, 'conv': -8,
                'out': 0.27, 'bp1': 56, 'bp2': 56})]

INFO = {}


def key_action(name, n, fn, loop=False, ground=None):
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name); act.use_fake_user = True
    if rig.animation_data is None:
        rig.animation_data_create()
    rig.animation_data.action = None
    poses, lows, core_lows, muzzles, blades, lowgrp, wide = [], [], [], [], [], [], []
    for f in range(n + 1):
        t = ((f % n) / FPS) if loop else f / FPS
        ADJ.clear(); LIFT[0] = 0.0
        mode = ground(t) if ground else 'lift'
        for _ in range(10):
            P.reset(rig); fn(t)
            co = mesh_co(); moved = False
            need = floor_need(co, mode)
            if abs(need) > 0.0015:
                LIFT[0] += need; moved = True
            for k, mask in LEGMASK.items():
                low = co[mask, 2].min()
                if low < -0.005:
                    ADJ[k] = ADJ.get(k, 0.0) - low + 0.002; moved = True
            if not moved:
                break
        co = mesh_co()
        lows.append(float(co[:, 2].min())); core_lows.append(float(co[CORE, 2].min()))
        lowgrp.append(_dom[int(co[:, 2].argmin())])
        local = co                                      # model x, y = 0 is the actor's origin (its collision axis)
        wide.append((float(np.abs(local[:, 0]).max()), float(np.hypot(local[:, 0], local[:, 1]).max()),
                     _dom[int(np.abs(local[:, 0]).argmax())]))
        if f == 0:
            r = np.hypot(local[:, 0], local[:, 1])
            print('WIDTHS', name, {g: (round(float(np.abs(local[_dom == g, 0]).max()) * 100, 1),
                                       round(float(r[_dom == g].max()) * 100, 1))
                                   for g in sorted(set(_dom)) if not g.startswith(('Femur', 'Tibia'))}, flush=True)
        muzzles.append(tuple(pbn['Socket_Muzzle_R'].head))
        blades.append(min(pbn['Blade_L1'].tail.y, pbn['Blade_R1'].tail.y))
        poses.append({b.name: (b.matrix_basis.copy()) for b in pbn})
    if loop:
        poses[-1] = poses[0]
    rig.animation_data.action = act
    if len(getattr(act, 'slots', [])):
        rig.animation_data.action_slot = act.slots[0]
    prev = {}
    for f, pose in enumerate(poses):
        for b in pbn:
            loc, q, sc = pose[b.name].decompose()
            if b.name in prev and prev[b.name].dot(q) < 0:
                q = -q
            prev[b.name] = q
            b.rotation_quaternion = q; b.location = loc; b.scale = sc
            b.keyframe_insert('rotation_quaternion', frame=f)
            b.keyframe_insert('location', frame=f)
            b.keyframe_insert('scale', frame=f)
    act.use_frame_range = True; act.frame_start, act.frame_end = 0, n
    rig.animation_data.action = None
    INFO[name] = {'seconds': round(n / FPS, 4), 'frames': n,
                  'lowest_cm': [round(min(lows) * 100, 2), round(max(lows) * 100, 2)],
                  'core_lowest_cm': round(min(core_lows) * 100, 2),
                  'adj': {k: round(v, 3) for k, v in ADJ.items()}, 'lowest_part': lowgrp[int(np.argmin(lows))],
                  'widest_x_cm': round(max(w[0] for w in wide) * 100, 1),
                  'widest_part': max(wide)[2], 'farthest_r_cm': round(max(w[1] for w in wide) * 100, 1),
                  'rest_x_cm': round(wide[0][0] * 100, 1), 'rest_r_cm': round(wide[0][1] * 100, 1)}
    if name == 'AttackRanged':
        my = np.array([m[1] for m in muzzles])
        f_imp = int(np.argmax(np.diff(my))) + 1   # the first recoil kick (largest jump back): the shot leaves
        INFO[name]['muzzle_r'] = [[round(v, 3) for v in m] for m in muzzles]
        INFO[name]['impact_frame'] = f_imp; INFO[name]['impact_s'] = round(f_imp / FPS, 3)
    if name == 'Attack':
        b = np.array(blades)
        f_imp = int(np.nonzero(b <= b.min() + 0.005)[0][0])   # the front blades reach their furthest: the blow lands
        INFO[name]['blade_y'] = [round(v, 3) for v in blades]
        INFO[name]['impact_frame'] = f_imp; INFO[name]['impact_s'] = round(f_imp / FPS, 3)
    print('CLIP', name, {k: v for k, v in INFO[name].items() if k not in ('muzzle_r', 'blade_y')}, flush=True)


def death(t):
    generic(keyed(DEATH, min(t, 1.5)))


def main():
    only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    idle = lambda t: generic({'lift': 0.010 * math.sin(math.pi * t), 'pitch': 0.6 * math.sin(math.pi * t + 0.5),
                              'lean': 1.2 * math.sin(math.pi * t + 0.9), 'turn': 3.0 * math.sin(math.pi * t),
                              'l_gp': 1.5 * math.sin(math.pi * t + 0.3), 'r_gp': 1.5 * math.sin(math.pi * t + 1.7),
                              'conv': 1.0 * math.sin(math.pi * t + 1.1)})
    clips = {
        'Standing': (60, idle, True, None),
        'Walking': (24, lambda t: gait(t, 0.8, 0.70, 0.60, 0.09, 0.012, 2.0), True, None),
        'Running': (17, lambda t: gait(t, 17 / 30, 1.00, 0.45, 0.12, 0.018, 3.0, lean=4.0, low=0.03), True, None),
        'AttackRanged': (30, lambda t: generic(keyed(ATTACK_RANGED, t), spin_profile(t, 0.08, 0.36, 0.70, 0.96)),
                         False, None),
        'Attack': (30, lambda t: generic(keyed(ATTACK, t)), False, None),
        'Hit': (15, lambda t: generic(keyed(HIT, t)), False, None),
        'Fidget': (60, lambda t: generic(keyed(FIDGET, t), spin_profile(t, 0.5, 0.75, 1.0, 1.3)), False, None),
        'Death': (45, death, False, None),
        'Dead': (30, lambda t: death(1.5), False, None),
    }
    for name, (n, fn, loop, ground) in clips.items():
        if only and name not in only:
            continue
        key_action(name, n, fn, loop=loop, ground=ground)
    for k, v in (('Walking', 0.70), ('Running', 1.00)):
        if k in INFO: INFO[k]['stride'] = v
    info_path = os.path.join(WORK, 'anim_info.json')
    old = json.load(open(info_path))['clips'] if (only and os.path.exists(info_path)) else {}
    old.update(INFO)
    json.dump({'clips': old}, open(info_path, 'w'), indent=1)
    P.reset(rig)
    rig.animation_data.action = bpy.data.actions['Standing'] if 'Standing' in bpy.data.actions else None
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, 'anim_v1.blend'))
    print('SAVED anim_v1.blend from', _src)


main()
