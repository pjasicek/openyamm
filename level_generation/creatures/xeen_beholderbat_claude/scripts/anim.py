"""Procedural clips for the Beholder Bat (30 fps), after Darkside of Xeen picture 18 (sprites/dark/018.mon: eight
flap frames, wings from high and level through swept down and back; 018.att 0-2: wings spread high while the pupil
flares and a fire beam leaves it; 018.att 3: wings clutched round the eye) and the bat's own flap
(mm6_bat_claude, `Fly`). Wing rotations are set first, about world axes through their joints at rest, and the Body
root transform last, so the wings ride on it.
  Standing      1.6 s loop   hover with two wing beats (0.8 s each, downstroke faster), body bob 2 cm
  Walking       0.8 s loop   one beat, nose-down lean 8 deg, stronger stroke
  Running       0.6 s loop   one beat, lean 14 deg, full stroke
  Attack        1.0 s        wings up and back, draws back; dives forward with a hard downstroke and rams with
                             the brow of the cap: impact IMPACT_MELEE
  AttackRanged  1.2 s        rears and spreads the wings high (018.att), stares; the fire leaves Socket_Pupil at
                             IMPACT_RANGED with a small recoil and a wing beat
  Hit           0.5 s        knocked back and twisted, wings jerk up and flail
  Death         1.6 s        wings clutch round the eye (018.att 3), it tumbles, drops, rolls back with the eye
                             staring up and the wings spread flat on the floor
  Dead          1.0 s        Death's last pose
  Fidget        2.4 s        hovering (three beats, so it ends on Standing's first frame), the big eye rolls to look left, right and up, a quick double beat
Flyer floor rule (CLAUDE_QUADRUPED_PLAYBOOK.md, Flyers): one uniform lift for every living clip so that their lowest
point over all frames (wing tips included) meets the floor (no z_offset); the death eases it out and the corpse rests
on the floor. Reads work/anim_base.blend, writes work/anim_v1.blend and work/anim_info.json."""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posing as P

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'anim_base.blend'))
rig = bpy.data.objects['Bat_Rig']; mesh = bpy.data.objects['Bat']
FPS = 30
IMPACT_MELEE, IMPACT_RANGED = 0.45, 0.62
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
for b in rig.pose.bones:
    b.rotation_mode = 'QUATERNION'
P.reset(rig)
_dg = bpy.context.evaluated_depsgraph_get()
part = np.zeros(len(mesh.data.polygons), np.int32)
mesh.data.attributes['part'].data.foreach_get('value', part)
_vpart = np.zeros(len(mesh.data.vertices), np.int32)
for p, v in zip(mesh.data.polygons, part):
    for vi in p.vertices:
        _vpart[vi] = v
BODY_V = np.isin(_vpart, (1, 2, 3, 4))
side_x = np.array([v.co.x for v in mesh.data.vertices])
WING_V = {1: (~BODY_V) & (side_x > 0), -1: (~BODY_V) & (side_x < 0)}
REST = {b.name: (b.bone.head_local.copy(), b.bone.tail_local.copy()) for b in rig.pose.bones}
DIH = math.radians(12)
S_AX = {s: Vector((s * math.cos(DIH), 0, math.sin(DIH))) for s in (1, -1)}
C_AX = Vector((0, 0.55, -0.835)).normalized()
N_AX = {s: S_AX[s].cross(C_AX).normalized() for s in (1, -1)}


def ss(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def rot_about(name, axis, deg, pivot):
    P.rotate_world(rig, name, axis, deg, pivot=pivot)


def wing(side, flap=0.0, fore=0.0, sweep=0.0, fan=0.0, twist=0.0, curl=0.0):
    """Degrees. flap: + raises the wing at the shoulder (about the forward axis); fore: the outer wing's extra raise at
    the elbow; sweep: + folds the fingers back toward the trailing edge (about the wing normal at the wrist), fan:
    + spreads them apart; twist: + lifts the trailing edge about the span (leading-edge) axis; curl: + bends the fingers down."""
    sfx = '_L' if side > 0 else '_R'
    root = REST['UpperArm' + sfx][0]; elbow = REST['ForeArm' + sfx][0]; wrist = REST['Finger1' + sfx][0]
    if twist:
        rot_about('UpperArm' + sfx, S_AX[side], twist * side, root)
    if flap:
        rot_about('UpperArm' + sfx, -side * Y, flap, root)
    fa = P.pb(rig, 'ForeArm' + sfx)
    if fore:
        rot_about('ForeArm' + sfx, -side * Y, fore, fa.head.copy())
    w = P.pb(rig, 'Finger1' + sfx).head.copy()
    n = (rig.pose.bones['ForeArm' + sfx].matrix.to_3x3() @ (rig.pose.bones['ForeArm' + sfx].bone.matrix_local.to_3x3().inverted() @ N_AX[side])).normalized()
    for k, f in enumerate(('Finger1', 'Finger2', 'Finger3', 'Finger4')):
        amount = sweep * (0.55 + 0.15 * k) + fan * (k - 1.5) * 0.5
        if amount:
            rot_about(f + sfx, n, amount, w)
        if curl:
            rot_about(f + sfx, -side * Y, -curl * (0.7 + 0.2 * k), w)


def body(lift=0.0, forward=0.0, side=0.0, pitch=0.0, yaw=0.0, roll=0.0):
    """pitch + = nose (eye) down, yaw + = turn to its left, roll + = left side down (degrees)."""
    root = rig.pose.bones['Body']
    root.matrix = Matrix.Translation(Vector((side, -forward, lift))) @ root.matrix
    bpy.context.view_layer.update()
    if yaw:
        P.rotate_world(rig, 'Body', Z, yaw)
    if pitch:
        P.rotate_world(rig, 'Body', X, pitch)
    if roll:
        P.rotate_world(rig, 'Body', Y, roll)


def eye(yaw=0.0, pitch=0.0):
    """The big eye turns inside the cap: yaw + = to its left, pitch + = looks down."""
    c = REST['Eye'][0]
    if yaw:
        rot_about('Eye', Z, yaw, c)
    if pitch:
        rot_about('Eye', X, pitch, c)


def pose(p):
    P.reset(rig)
    eye(p.get('eye_yaw', 0.0), p.get('eye_pitch', 0.0))
    for s in (1, -1):
        k = 'l' if s > 0 else 'r'
        wing(s, flap=p.get('flap', 0.0) + p.get('flap_' + k, 0.0), fore=p.get('fore', 0.0) + p.get('fore_' + k, 0.0),
             sweep=p.get('sweep', 0.0) + p.get('sweep_' + k, 0.0), fan=p.get('fan', 0.0),
             twist=p.get('twist', 0.0) + p.get('twist_' + k, 0.0), curl=p.get('curl', 0.0))
    body(p.get('lift', 0.0), p.get('forward', 0.0), p.get('side', 0.0), p.get('pitch', 0.0), p.get('yaw', 0.0),
         p.get('roll', 0.0))


def verts():
    ev = mesh.evaluated_get(_dg); me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); ev.to_mesh_clear()
    return co.reshape(-1, 3)


def lowest(mask=None):
    v = verts()
    return float((v if mask is None else v[mask])[:, 2].min())


def beat(phase, amp, bias, down=0.42):
    """Wing angle over one beat: phase 0 = top; the downstroke takes `down` of the beat (faster than the upstroke).
    Returns (flap, fore, sweep, lift_shape) with lift_shape -1 at the top, +1 at the bottom."""
    ph = phase % 1.0
    u = 0.5 * ph / down if ph < down else 0.5 + 0.5 * (ph - down) / (1 - down)      # warped phase
    c = math.cos(2 * math.pi * u)
    flap = bias + amp * c
    fore = 0.35 * amp * math.cos(2 * math.pi * (u - 0.1))
    sweep = 14.0 * max(0.0, math.sin(2 * math.pi * (u - 0.5)))    # fold during the upstroke
    return flap, fore, sweep, -c


def hover(t, period, amp, bias, lean, bob, extra=None):
    flap, fore, sweep, shape = beat(t / period, amp, bias)
    w = 2 * math.pi * t / period
    p = dict(flap=flap, fore=fore, sweep=sweep, lift=bob * shape, pitch=lean + 2.0 * math.sin(w + 0.8),
             roll=1.2 * math.sin(w * 0.5), yaw=2.0 * math.sin(w * 0.5 + 1.0), curl=4.0 * shape)
    if extra:
        p.update(extra(t))
    return p


def keyed(keys, t):
    for (t0, a), (t1, b) in zip(keys[:-1], keys[1:]):
        if t <= t1:
            u = ss((t - t0) / max(t1 - t0, 1e-6))
            return {k: a.get(k, 0.0) + (b.get(k, 0.0) - a.get(k, 0.0)) * u for k in set(a) | set(b)}
    return dict(keys[-1][1])


STAND = lambda t: hover(t, 0.8, 34, -3, 0.0, 0.02)          # noqa: E731
ATTACK = [
    (0.00, dict(flap=24, fore=10, sweep=2)),
    (0.28, dict(flap=48, fore=14, sweep=10, forward=-0.10, lift=0.04, pitch=-10)),
    (0.38, dict(flap=6, fore=-6, sweep=0, forward=0.08, lift=0.0, pitch=12)),
    (IMPACT_MELEE, dict(flap=-28, fore=-14, sweep=-4, forward=0.15, lift=-0.01, pitch=20, curl=10)),
    (0.62, dict(flap=-20, fore=-8, sweep=6, forward=0.10, pitch=10, curl=6)),
    (1.00, dict(flap=24, fore=10, sweep=2)),
]
RANGED = [
    (0.00, dict(flap=24, fore=10, sweep=2)),
    (0.30, dict(flap=40, fore=16, sweep=-6, fan=6, forward=-0.05, lift=0.03, pitch=-4)),
    (0.52, dict(flap=44, fore=18, sweep=-8, fan=8, forward=-0.06, lift=0.035, pitch=-2)),
    (IMPACT_RANGED, dict(flap=40, fore=16, sweep=-6, fan=8, forward=-0.10, lift=0.04, pitch=-6)),
    (0.80, dict(flap=-12, fore=-6, sweep=4, forward=-0.06, lift=0.02, pitch=-2)),
    (1.20, dict(flap=24, fore=10, sweep=2)),
]
HIT = [
    (0.00, dict(flap=24, fore=10, sweep=2)),
    (0.10, dict(flap=52, fore=20, sweep=14, forward=-0.10, lift=0.03, pitch=-16, yaw=14, roll=-10, flap_l=-8)),
    (0.28, dict(flap=-10, fore=-6, sweep=4, forward=-0.06, lift=0.015, pitch=-6, yaw=7, roll=-5, flap_r=-10)),
    (0.50, dict(flap=24, fore=10, sweep=2)),
]


def fidget(t):
    p = hover(t, 0.8, 32, -3, 0.0, 0.018)
    u = t / 2.4
    env = math.sin(math.pi * u) ** 2
    p['eye_yaw'] = 24 * math.sin(2 * math.pi * u) * env
    p['eye_pitch'] = -10 * math.sin(math.pi * u) ** 4
    p['yaw'] += 6 * math.sin(2 * math.pi * u)
    return p


LIVING = {
    'Standing': (1.6, True, STAND),
    'Walking': (0.8, True, lambda t: hover(t, 0.8, 36, -3, 8.0, 0.025)),
    'Running': (0.6, True, lambda t: hover(t, 0.6, 40, -3, 14.0, 0.03)),
    'Attack': (1.0, False, lambda t: keyed(ATTACK, t)),
    'AttackRanged': (1.2, False, lambda t: keyed(RANGED, t)),
    'Hit': (0.5, False, lambda t: keyed(HIT, t)),
    'Fidget': (2.4, False, fidget),
}


def frames(seconds, loop):
    n = int(round(seconds * FPS))
    return [(f % n) / FPS if loop else f / FPS for f in range(n + 1)]


# The attack/ranged/hit keys start and end on the Standing frame 0 pose (flap 24 = beat top with bias -6 +36 = 30;
# close enough, the engine cross-fades 0.1 s); check: STAND(0)
st0 = STAND(0.0)
print('STAND0', {k: round(v, 2) for k, v in st0.items()})

# pass 1: the lowest point over every living clip -> one uniform lift
low = {}
for name, (sec, loop, fn) in LIVING.items():
    m = 1e9
    for t in frames(sec, loop):
        pose(fn(t)); m = min(m, lowest())
    low[name] = m
HOVER = -min(low.values())
print('LOWEST per clip (m, before lift)', {k: round(v, 4) for k, v in low.items()}, 'HOVER lift', round(HOVER, 4))


def living(fn):
    def f(t):
        p = dict(fn(t)); p['lift'] = p.get('lift', 0.0) + HOVER; pose(p)
    return f


# ---- dead pose: eye rolled back to stare up, wings flattened onto the floor
DEAD_BODY = dict(pitch=-72, roll=6, yaw=-6)


def fit_dead_wings():
    """Per side: the twist (about the span axis) that lays the wing sheet flattest, each with the shoulder lowered
    until the wing's lowest point meets the body's lowest point (the floor once grounded)."""
    best = {}
    for s in (1, -1):
        k = 'l' if s > 0 else 'r'
        cands = []
        for tw in range(-180, 180, 15):
            lo, hi = -40.0, 30.0
            for _ in range(12):
                mid = (lo + hi) / 2
                p = dict(DEAD_BODY); p.update({'twist_' + k: tw, 'flap_' + k: mid, 'fore_' + k: 10, 'sweep_' + k: 6})
                pose(p)
                v = verts()
                body_low = v[BODY_V, 2].min(); wing_low = v[WING_V[s], 2].min()
                if wing_low < body_low + 0.004:
                    lo = mid
                else:
                    hi = mid
            v = verts()
            spread = float(np.percentile(v[WING_V[s], 2], 90) - v[BODY_V, 2].min())
            cands.append((spread, tw, hi))
        cands.sort()
        best[s] = cands[0]
        print('DEAD fit side', s, 'spread %.3f twist %d flap %.1f' % cands[0])
    return best


DW = fit_dead_wings()
DEAD = dict(DEAD_BODY)
for s, k in ((1, 'l'), (-1, 'r')):
    DEAD.update({'twist_' + k: DW[s][1], 'flap_' + k: DW[s][2], 'fore_' + k: 10, 'sweep_' + k: 6})
DW = {s: {'spread_m': v[0], 'twist': v[1], 'flap': v[2]} for s, v in DW.items()}
DEATH = [
    (0.00, dict(flap=24, fore=10, sweep=2, lift=HOVER)),
    (0.12, dict(flap=50, fore=20, sweep=12, pitch=-14, yaw=10, roll=-8, lift=HOVER + 0.03)),
    (0.30, dict(flap=-60, fore=-30, sweep=10, curl=25, pitch=8, yaw=-6, roll=6, lift=HOVER + 0.02)),   # clutch
    (0.46, dict(flap=-55, fore=-28, sweep=10, curl=25, pitch=14, yaw=-10, roll=10, lift=HOVER * 0.6)),
    (0.90, dict(DEAD, lift=0.0, drop=1.0)),
    (1.05, dict(DEAD, lift=0.0, drop=1.0, bounce=1.0)),
    (1.25, dict(DEAD, lift=0.0, drop=1.0)),
    (1.60, dict(DEAD, lift=0.0, drop=1.0)),
]


def death(t):
    k = keyed(DEATH, t)
    drop = k.pop('drop', 0.0); bounce = k.pop('bounce', 0.0)
    pose(k)
    root = rig.pose.bones['Body']
    if drop > 0:
        lo = lowest()
        target = 0.025 * bounce
        root.matrix = Matrix.Translation(Vector((0, 0, (target - lo) * drop))) @ root.matrix
        bpy.context.view_layer.update()
    lo = lowest()                     # floor rule: the falling body never cuts the floor
    if lo < 0:
        root.matrix = Matrix.Translation(Vector((0, 0, -lo))) @ root.matrix
        bpy.context.view_layer.update()


def key_action(name, seconds, loop, fn):
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name); act.use_fake_user = True
    if rig.animation_data is None:
        rig.animation_data_create()
    rig.animation_data.action = None
    poses = []
    for t in frames(seconds, loop):
        fn(t)
        poses.append({b.name: (b.rotation_quaternion.copy(), b.location.copy(), b.scale.copy()) for b in rig.pose.bones})
    rig.animation_data.action = act
    prev = {}
    for f, frame in enumerate(poses):
        for b in rig.pose.bones:
            q, loc, sc = frame[b.name]
            if b.name in prev and prev[b.name].dot(q) < 0:
                q = -q
            prev[b.name] = q
            b.rotation_quaternion = q; b.location = loc; b.scale = sc
            b.keyframe_insert('rotation_quaternion', frame=f + 1)
            b.keyframe_insert('location', frame=f + 1)
            b.keyframe_insert('scale', frame=f + 1)
    rig.animation_data.action = None
    return act


report = {}
for name, (sec, loop, fn) in LIVING.items():
    key_action(name, sec, loop, living(fn))
    report[name] = sec
    print('CLIP', name, sec, flush=True)
key_action('Death', 1.6, False, death)
dead_low = lowest()
key_action('Dead', 1.0, False, lambda t: death(1.6))
print('CLIP Death 1.6 Dead 1.0 corpse lowest', round(dead_low, 5))
json.dump({'fps': FPS, 'hover_lift_m': HOVER, 'impact_melee': IMPACT_MELEE, 'impact_ranged': IMPACT_RANGED,
           'lowest_before_lift': low, 'dead_wing_flap': DW, 'clips': report},
          open(os.path.join(HERE, 'work', 'anim_info.json'), 'w'), indent=1)
rig.animation_data.action = bpy.data.actions['Standing']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'anim_v1.blend'))
print('SAVED anim_v1.blend')
