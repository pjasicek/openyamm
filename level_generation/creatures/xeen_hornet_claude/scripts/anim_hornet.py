"""Procedural clips of the Hell Hornet (30 fps; quadruped playbook: flyers, floating heads, segmented creatures).
Darkside image 20: a teal beetle-hornet hovering with leaf-green wings beating (mon frames: wings up / level / down),
legs dangling, the front pair raised beside the head; its attack (att 0-2) thrusts the red proboscis at the party,
growing from a thin tube into a big cone; att 3 tumbles.

  Standing  2.0 s loop   hover: bob, wings buzz (7.5 Hz, 4 frames a beat), legs and antennae sway
  Walking   1.0 s loop   10 degree nose-down lean, legs trail
  Running   0.8 s loop   18 degree lean, legs swept back, wider beat
  Attack    1.0 s        rears back, abdomen tucks, the proboscis swings forward and thrusts out x2.6: IMPACT 0.45 s
  Hit       0.5 s        knocked back with a twist, wings flare
  Death     1.6 s        wings stall, it rolls onto its back and drops, legs curl, wings settle flat on the floor
  Dead      1.0 s        Death's last pose
  Fidget    2.0 s        the front legs rub the face and antennae, head turns
The wings are modelled flat in the frontal plane; every clip leans them back (WING_TILT) about their span axis so
they read from the side and above too.

Flyer rule (CLAUDE_QUADRUPED_PLAYBOOK.md, Flyers): one uniform lift in every living clip so the lowest living point
over all living clips meets the floor; the death eases it out and lands the corpse on the floor.
Reads work/hornet_anim_base.blend (or work/hornet_rig.blend), writes work/hornet_anim.blend and
work/hornet_anim_info.json."""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posing as P
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W_ = os.path.join(HERE, 'work')
src = os.path.join(W_, 'hornet_anim_base.blend')
bpy.ops.wm.open_mainfile(filepath=src if os.path.exists(src) else os.path.join(W_, 'hornet_rig.blend'))
rig = bpy.data.objects['Hornet_Rig']; mesh = bpy.data.objects['Hornet']
info = json.load(open(os.path.join(W_, 'hornet_rig.json')))
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
FPS = 30; IMPACT = 0.45
BEAT = 7.5                      # wing beats per second (4 frames)
WING_TILT = -50.0               # lean the leaf wings back about their span axis (deg)
for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
P.reset(rig)
pb = rig.pose.bones
REST = {b.name: b.matrix.copy() for b in pb}
LEGS = list(info['legs'])
SIDE = {'L': 1.0, 'R': -1.0}
BODY_C = REST['Body'].translation.copy()
_dg = bpy.context.evaluated_depsgraph_get()
_names = [g.name for g in mesh.vertex_groups]
_dom = np.array([_names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices])
CORE = np.isin(_dom, ['Body', 'Head', 'Abdomen'])
WINGM = {s: _dom == f'Wing{s}' for s in 'LR'}
LIFT = [0.0]


def mesh_co():
    ev = mesh.evaluated_get(_dg); me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); ev.to_mesh_clear()
    return co.reshape(-1, 3)


def ss(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def bump(t, a, b):
    return 0.0 if t <= a or t >= b else math.sin(math.pi * (t - a) / (b - a)) ** 2


def baxis(v):
    """A body-frame axis in world space (follows the Body bone's current rotation)."""
    R = pb['Body'].matrix.to_3x3() @ REST['Body'].to_3x3().inverted()
    return (R @ Vector(v)).normalized()


def bpoint(p):
    return pb['Body'].matrix @ REST['Body'].inverted() @ Vector(p)


def body(fwd=0.0, lift=0.0, pitch=0.0, roll=0.0, yaw=0.0, side=0.0):
    root = pb['Body']
    root.matrix = Matrix.Translation(Vector((side, -fwd, lift + LIFT[0]))) @ root.matrix; bpy.context.view_layer.update()
    c = pb['Body'].head.copy()
    if yaw: P.rotate_world(rig, 'Body', Z, yaw, c)
    if pitch: P.rotate_world(rig, 'Body', X, pitch, c)
    if roll: P.rotate_world(rig, 'Body', Y, -roll, c)


def wings(t, amp=32.0, up=8.0, beat=BEAT, tilt=WING_TILT, flare=0.0, extra=None):
    """Stroke about the body's forward axis at the root; + = up. extra: per side (tilt, stroke) override."""
    for s in 'LR':
        name = f'Wing{s}'
        if extra and s in extra:
            tl, st = extra[s]
        else:
            tl = tilt
            st = up + flare + amp * math.sin(2 * math.pi * beat * t + (0.0 if s == 'L' else 0.0))
        P.rotate_world(rig, name, baxis(X), tl)
        P.rotate_world(rig, name, baxis(Y), -SIDE[s] * st)


def head(pitch=0.0, yaw=0.0, t=0.0, ant=0.0, ant_amp=1.0):
    if pitch: P.rotate_world(rig, 'Head', baxis(X), pitch)
    if yaw: P.rotate_world(rig, 'Head', baxis(Z), yaw)
    for s in 'LR':
        for k in (1, 2, 3):
            n = f'Ant{s}{k}'
            P.rotate_local(rig, n, 'X', ant_amp * 6 * math.sin(2 * math.pi * 0.7 * t + k * 0.9 + (0 if s == 'L' else 1.3)) + ant * (1.0 if k == 1 else 0.5))
            P.rotate_local(rig, n, 'Z', ant_amp * 5 * math.sin(2 * math.pi * 0.45 * t + k + (0 if s == 'L' else 2.0)))


def proboscis(fwd=0.0, scale=1.0, sway=0.0):
    """Swing it forward (deg; 90 = pointing at the party) and stretch it (length x scale, width x sqrt)."""
    if fwd or sway:
        P.rotate_world(rig, 'Proboscis', baxis(X), -fwd)
        if sway: P.rotate_world(rig, 'Proboscis', baxis(Y), sway)
    if scale != 1.0:
        b = pb['Proboscis']; w = 1.0 + (scale - 1.0) * 0.8
        b.scale = Vector((w, scale, w)); bpy.context.view_layer.update()


def abdomen(curl=0.0, sway=0.0):
    if curl: P.rotate_world(rig, 'Abdomen', baxis(X), -curl)
    if sway: P.rotate_world(rig, 'Abdomen', baxis(Z), sway)


def leg(k, lift=0.0, back=0.0, flex=0.0):
    """FK: femur lift (+ = tip up), sweep (+ = back), tibia flex (+ = tip toward the body's centre line)."""
    ch = info['legs'][k]['chain']
    if back: P.rotate_world(rig, ch[0], baxis(Z), SIDE[k[0]] * back)
    if lift:
        b = pb[ch[0]]; ax = (b.tail - b.head).cross(baxis(Z))
        if ax.length > 1e-6: P.rotate_world(rig, ch[0], ax.normalized(), lift)
    if flex:
        b = pb[ch[1]]; tip = b.tail; c = bpoint(BODY_C)
        ax = (tip - b.head).cross(c - b.head)
        if ax.length > 1e-6: P.rotate_world(rig, ch[1], ax.normalized(), flex)


def legs(t, lift=0.0, back=0.0, flex=0.0, sway=1.0, front=None):
    for i, k in enumerate(LEGS):
        ph = i * 1.1
        l = lift + sway * 4 * math.sin(2 * math.pi * 0.5 * t + ph)
        b = back + sway * 3 * math.sin(2 * math.pi * 0.5 * t + ph + 1.0)
        f = flex + sway * 3 * math.sin(2 * math.pi * 0.5 * t + ph + 2.0)
        if front and k[1] == '1':
            l += front.get('lift', 0); b += front.get('back', 0); f += front.get('flex', 0)
        leg(k, l, b, f)


def hover(t, lean=0.0, bob=0.02, amp=32.0, back=0.0, lift_legs=0.0, cycle=2.0):
    w = 2 * math.pi / cycle
    body(lift=bob * math.sin(2 * w * t), pitch=lean + 2.0 * math.sin(w * t + 0.6), roll=2.0 * math.sin(w * t))
    head(pitch=-0.6 * lean + 2.0 * math.sin(w * t + 1.2), yaw=3 * math.sin(w * t), t=t)
    abdomen(curl=-0.4 * lean + 3.0 * math.sin(2 * w * t + 0.4))
    proboscis(sway=3 * math.sin(w * t + 0.3))
    wings(t, amp=amp)
    legs(t, lift=lift_legs, back=back)


def keyed(keys, t):
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = ss((t - t0) / (t1 - t0)); return {n: a.get(n, 0) + (b.get(n, 0) - a.get(n, 0)) * k for n in set(a) | set(b)}
    return dict(keys[-1][1])


def action(keys, t, cycle=2.0):
    """Standing's hover (identical at zero keys, so one-shots start on Standing's frame) plus the keyed offsets."""
    k = keyed(keys, t)
    w = 2 * math.pi / cycle
    body(fwd=k.get('fwd', 0), lift=k.get('lift', 0) + 0.02 * math.sin(2 * w * t),
         pitch=k.get('pitch', 0) + 2.0 * math.sin(w * t + 0.6), roll=k.get('roll', 0) + 2.0 * math.sin(w * t),
         yaw=k.get('yaw', 0))
    head(pitch=k.get('head', 0) + 2.0 * math.sin(w * t + 1.2), yaw=k.get('hyaw', 0) + 3 * math.sin(w * t), t=t,
         ant=k.get('ant', 0))
    abdomen(curl=k.get('abd', 0) + 3.0 * math.sin(2 * w * t + 0.4))
    proboscis(fwd=k.get('prob', 0), scale=1.0 + k.get('stretch', 0), sway=3 * math.sin(w * t + 0.3))
    wings(t, amp=32.0 + k.get('amp', 0), flare=k.get('flare', 0))
    legs(t, lift=k.get('legs_up', 0), back=k.get('legs_back', 0), flex=k.get('legs_flex', 0),
         front={'lift': k.get('front_up', 0), 'back': k.get('front_back', 0), 'flex': k.get('front_flex', 0)})


ATTACK = [(0.0, {}),
          (0.28, {'fwd': -0.08, 'pitch': -14, 'head': 6, 'abd': 18, 'prob': 55, 'stretch': 0.4, 'flare': 6, 'amp': 6,
                  'front_up': 18, 'front_back': -10, 'ant': -10}),
          (0.45, {'fwd': 0.09, 'pitch': 10, 'head': -6, 'abd': 30, 'prob': 88, 'stretch': 1.6, 'amp': 8,
                  'front_up': 10, 'front_back': -18, 'legs_back': 8, 'ant': 8}),
          (0.6, {'fwd': 0.07, 'pitch': 8, 'head': -4, 'abd': 24, 'prob': 80, 'stretch': 1.2}),
          (1.0, {})]
HIT = [(0.0, {}), (0.08, {'fwd': -0.09, 'lift': 0.03, 'pitch': -12, 'roll': 14, 'yaw': 8, 'head': 10, 'flare': 16,
                          'abd': -8, 'legs_up': 12, 'legs_flex': 15}),
       (0.25, {'fwd': -0.05, 'roll': 5, 'pitch': -4, 'flare': 6}), (0.5, {})]
FIDGET = [(0.0, {}), (0.3, {'hyaw': 14, 'head': 6, 'front_up': 25, 'front_back': -25, 'front_flex': 30}),
          (0.55, {'hyaw': 10, 'head': 9, 'front_up': 18, 'front_back': -30, 'front_flex': 40}),
          (0.8, {'hyaw': 14, 'head': 6, 'front_up': 25, 'front_back': -25, 'front_flex': 30}),
          (1.05, {'hyaw': 10, 'head': 9, 'front_up': 18, 'front_back': -30, 'front_flex': 40}),
          (1.4, {'hyaw': -12, 'head': 2, 'ant': 12}), (1.75, {'hyaw': 0}), (2.0, {})]

DEAD_WING = {}
DEAD_PITCH = [0.0]   # lays the curved body (tail-down when flying) flat on its back; found by measurement


def death_pose(t):
    """Stall, roll onto the back and drop (lift eased out); legs curl; wings fitted flat by DEAD_WING at the end."""
    fall = ss((t - 0.15) / 0.9); roll = ss((t - 0.1) / 0.85); curl = ss((t - 0.45) / 0.8)
    lft = LIFT[0] * (1 - fall)
    root = pb['Body']
    root.matrix = Matrix.Translation(Vector((0, 0.04 * fall, lft + 0.06 * bump(t, 0.0, 0.35)))) @ root.matrix
    bpy.context.view_layer.update()
    c = pb['Body'].head.copy()
    P.rotate_world(rig, 'Body', X, -15 * bump(t, 0.0, 0.5) + 12 * roll, c)
    P.rotate_world(rig, 'Body', Y, -180 * roll, c)
    if DEAD_PITCH[0]: P.rotate_world(rig, 'Body', X, DEAD_PITCH[0] * ss((t - 0.6) / 0.6), c)
    head(pitch=-18 * curl, t=0.0, ant=-25 * curl, ant_amp=0.0)
    abdomen(curl=-12 * curl)
    proboscis(fwd=20 * curl)
    k = ss((t - 0.9) / 0.6)
    stall = 1.0 - ss((t - 0.0) / 0.5)
    extra = {}
    for s in 'LR':
        tl0, st0 = WING_TILT, 8.0 + 30 * stall * math.sin(2 * math.pi * BEAT * t)
        tl1, st1 = DEAD_WING.get(s, (WING_TILT, 8.0))
        extra[s] = (tl0 + (tl1 - tl0) * k, st0 + (st1 - st0) * k)
    wings(t, extra=extra)
    tw = math.sin(2 * math.pi * 5 * t) * bump(t, 0.9, 1.5)
    for i, kk in enumerate(LEGS):
        leg(kk, lift=-10 * curl + 5 * tw * (1 if i % 2 else -1), back=0, flex=55 * curl)


INFO = {}


def ground_now(lo_mask=None):
    co = mesh_co()
    lo = co[:, 2].min() if lo_mask is None else co[lo_mask, 2].min()
    r = pb['Body']; r.matrix = Matrix.Translation(Vector((0, 0, -lo))) @ r.matrix; bpy.context.view_layer.update()


def sample(fn, n, loop):
    lows = []
    for f in range(n + 1):
        t = (f % n) / FPS if loop else f / FPS
        P.reset(rig); fn(t)
        lows.append(float(mesh_co()[:, 2].min()))
    return lows


def key_action(name, n, fn, loop=False, ground=None, settle=0.0):
    old = bpy.data.actions.get(name)
    if old: bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name); act.use_fake_user = True
    if rig.animation_data is None: rig.animation_data_create()
    rig.animation_data.action = None
    poses, lows = [], []
    for f in range(n + 1):
        t = (f % n) / FPS if loop else f / FPS
        P.reset(rig); fn(t)
        if ground is not None and ground(t):
            ground_now()
        else:
            co = mesh_co()
            if name in ('Death', 'Dead') and co[:, 2].min() < -0.002:   # never through the floor while falling
                ground_now()
        pose = {b.name: (b.rotation_quaternion.copy(), b.location.copy(), b.scale.copy()) for b in pb}
        T = n / FPS
        if settle and t > T - settle:
            # one-shots end on Standing's frame 0: blend into Standing at (t - T), which reaches its frame 0 at T
            u = ss((t - (T - settle)) / settle)
            P.reset(rig); hover(t - T)
            for b in pb:
                q, loc, sc = pose[b.name]
                q2 = b.rotation_quaternion.copy()
                if q.dot(q2) < 0: q2 = -q2
                pose[b.name] = (q.slerp(q2, u), loc.lerp(b.location, u), sc.lerp(b.scale, u))
            for b in pb:
                q, loc, sc = pose[b.name]
                b.rotation_quaternion = q; b.location = loc; b.scale = sc
            bpy.context.view_layer.update()
        lows.append(float(mesh_co()[:, 2].min()))
        poses.append(pose)
    if loop: poses[-1] = poses[0]
    rig.animation_data.action = act
    if len(getattr(act, 'slots', [])): rig.animation_data.action_slot = act.slots[0]
    prev = {}
    for f, pose in enumerate(poses):
        for b in pb:
            q, loc, sc = pose[b.name]
            if b.name in prev and prev[b.name].dot(q) < 0: q = -q
            prev[b.name] = q
            b.rotation_quaternion = q; b.location = loc; b.scale = sc
            for path in ('rotation_quaternion', 'location', 'scale'):
                b.keyframe_insert(path, frame=f)
    act.use_frame_range = True; act.frame_start, act.frame_end = 0, n; act['fps'] = FPS
    rig.animation_data.action = None
    INFO[name] = {'seconds': round(n / FPS, 4), 'lowest_cm': [round(min(lows) * 100, 2), round(max(lows) * 100, 2)]}
    print('CLIP', name, INFO[name], flush=True)


LIVING = {
    'Standing': (60, lambda t: hover(t), True),
    'Walking': (30, lambda t: hover(t, lean=10, bob=0.025, amp=34, back=10, cycle=1.0), True),
    'Running': (24, lambda t: hover(t, lean=18, bob=0.02, amp=38, back=22, lift_legs=8, cycle=0.8), True),
    'Attack': (30, lambda t: action(ATTACK, t), False),
    'Hit': (15, lambda t: action(HIT, t), False),
    'Fidget': (60, lambda t: action(FIDGET, t), False),
}
SETTLE = {'Attack': 0.3, 'Hit': 0.2, 'Fidget': 0.3}
# flyer rule: measure the living clips without lift, then one uniform lift
low = min(min(sample(fn, n, loop)) for n, fn, loop in LIVING.values())
LIFT[0] = -low
print('LIFT', round(LIFT[0], 4))
# the dead body pitch: the least height spread of head, thorax and abdomen on the floor
def core_spread(p):
    DEAD_PITCH[0] = p; P.reset(rig); death_pose(1.6); ground_now(CORE)
    z = mesh_co()[CORE, 2]; return z.max() - z.min()


DEAD_PITCH[0] = min((core_spread(p), p) for p in range(-75, 76, 3))[1]
print('DEAD_PITCH', DEAD_PITCH[0], 'core spread', round(core_spread(DEAD_PITCH[0]), 3), 'vs 0:', round(core_spread(0), 3))
DEAD_PITCH[0] = min((core_spread(p), p) for p in range(-75, 76, 3))[1]
# the dead wing fit: in the final pose, the tilt with the least height spread, then the stroke that lays it on the floor
P.reset(rig); death_pose(1.6); ground_now(CORE)


def wing_eval(s, tl, st):
    P.reset(rig); DEAD_WING[s] = (tl, st); death_pose(1.6); ground_now(CORE)
    w = mesh_co()[WINGM[s], 2]
    return w.min(), w.max() - w.min()


for s in 'LR':
    best = min((wing_eval(s, tl, 8.0)[1], tl) for tl in range(-90, 91, 6))[1]
    # stroke: the smallest |down| that keeps the wing on or above the floor, searched upward from deep down
    cand = [(abs(wing_eval(s, best, st)[0]), st) for st in range(-120, 121, 4)]
    st = min(cand)[1]
    DEAD_WING[s] = (best, st)
    print('DEAD_WING', s, DEAD_WING[s], 'min/spread', [round(x, 3) for x in wing_eval(s, best, st)])
for name, (n, fn, loop) in LIVING.items():
    key_action(name, n, fn, loop, settle=SETTLE.get(name, 0.0))
key_action('Death', 48, death_pose, ground=lambda t: t >= 1.3)
key_action('Dead', 30, lambda t: death_pose(1.6), ground=lambda t: True)
INFO['Walking']['stride'] = 0.5; INFO['Running']['stride'] = 0.8
json.dump({'clips': INFO, 'impact': IMPACT, 'lift': LIFT[0], 'dead_wing': DEAD_WING, 'dead_pitch': DEAD_PITCH[0]},
          open(os.path.join(W_, 'hornet_anim_info.json'), 'w'), indent=1)
P.reset(rig); rig.animation_data.action = bpy.data.actions['Standing']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W_, 'hornet_anim.blend'))
print('SAVED hornet_anim.blend')
