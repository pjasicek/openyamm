"""Procedural clips for the Demon head (30 fps), after the Clouds of Xeen frames (sprites/xeen/070.mon, 070.att: the
Devil; 064.mon, 064.att: the Demon) and the Guardian (xeen_guardian_claude/scripts/anim.py). A floating horned head: no
body, no floor contact while alive.
  Standing   2.0 s loop   hover bob, slow sway; the jaw opens and shuts once (native idle 070.mon 0-7: shut, opens,
                          open, shuts) and grins shut for a moment
  Walking    1.0 s loop   gliding forward: nose-down lean, faster bob, the jaw half shut
  Running    0.8 s loop   stronger lean and bob, the jaw open (whole keys at 30 fps)
  Attack     1.0 s        bite: draws back and up with the jaw gaping, lunges and snaps shut: impact at IMPACT_MELEE
  Cast       1.2 s        rears back gaping (native 070.att 0-2: eyes flare, the spell rings), thrusts forward with
                          the jaw wide; the spell leaves Socket_Mouth at IMPACT_CAST, then settles
  Hit        0.5 s        knocked back with a twist, the jaw snaps open
  Death      1.5 s        shudders gaping, drops slack-jawed, slumps forward and rolls onto its right cheek; the
                          lowest point lands on the floor and never cuts it
  Dead       1.0 s        Death's last pose
  Fidget     2.0 s        a chomping cackle while the head turns side to side
Jaw angles are degrees about the world X axis through the hinge, from the modelled opening: + opens, JAW_SHUT (-16)
interlocks the rows (the lower row slides behind the upper one, about 3 mm apart: rig.py's clearance table).
Flyer floor rule (CLAUDE_QUADRUPED_PLAYBOOK.md, Flyers): one uniform lift for every living clip so that their lowest
point over all frames meets the floor (no z_offset); the death eases it out and grounds the corpse exactly.
Reads work/anim_base.blend (the UV master), writes work/anim_v1.blend and work/anim_info.json."""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posing as P

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'anim_base.blend'))
rig = bpy.data.objects['Demon_Rig']; mesh = bpy.data.objects['Head']
FPS = 30
IMPACT_MELEE, IMPACT_CAST = 0.45, 0.60
JAW_SHUT = -16.0
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
for b in rig.pose.bones:
    b.rotation_mode = 'QUATERNION'
P.reset(rig)
_dg = bpy.context.evaluated_depsgraph_get()


def ss(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def pose(lift=0.0, forward=0.0, side=0.0, pitch=0.0, yaw=0.0, roll=0.0, jaw=0.0):
    """pitch + = nose down, yaw + = turn to its left, roll + = left side down (degrees); jaw (see above)."""
    P.reset(rig)
    jaw = max(jaw, JAW_SHUT)
    if jaw:
        P.rotate_world(rig, 'Jaw', X, jaw)
    root = rig.pose.bones['Body']
    root.matrix = Matrix.Translation(Vector((side, -forward, lift))) @ root.matrix
    bpy.context.view_layer.update()
    if yaw:
        P.rotate_world(rig, 'Body', Z, yaw)
    if pitch:
        P.rotate_world(rig, 'Body', X, pitch)
    if roll:
        P.rotate_world(rig, 'Body', Y, roll)


def lowest():
    ev = mesh.evaluated_get(_dg); me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); ev.to_mesh_clear()
    return float(co.reshape(-1, 3)[:, 2].min())


D = {}


def keyed(keys, t):
    for (t0, a), (t1, b) in zip(keys[:-1], keys[1:]):
        if t <= t1:
            u = ss((t - t0) / max(t1 - t0, 1e-6))
            return {k: a.get(k, D.get(k, 0.0)) + (b.get(k, D.get(k, 0.0)) - a.get(k, D.get(k, 0.0))) * u
                    for k in set(a) | set(b)}
    return dict(keys[-1][1])


def idle_jaw(t, period):
    """One open-shut cycle per period: shut grin, opens over a third, holds, shuts (native idle 0-7)."""
    u = (t / period) % 1.0
    if u < 0.15:
        return JAW_SHUT
    if u < 0.4:
        return JAW_SHUT + (2.0 - JAW_SHUT) * ss((u - 0.15) / 0.25)
    if u < 0.75:
        return 2.0 + 2.0 * math.sin(2 * math.pi * (u - 0.4) / 0.35)
    return 2.0 + (JAW_SHUT - 2.0) * ss((u - 0.75) / 0.25)


def hover(t, period, lean, bob, jaw):
    w = 2 * math.pi * t / period
    return dict(lift=bob * math.sin(w), pitch=lean + 2.0 * math.sin(w + 0.6), roll=1.5 * math.sin(w * 0.5),
                yaw=3.0 * math.sin(w * 0.5 + 1.0), jaw=jaw(t))


ATTACK = [
    (0.00, {}),
    (0.25, {'forward': -0.08, 'lift': 0.04, 'pitch': -14, 'jaw': 14}),
    (0.37, {'forward': 0.10, 'lift': -0.01, 'pitch': 6, 'jaw': 16}),
    (IMPACT_MELEE, {'forward': 0.14, 'lift': -0.02, 'pitch': 10, 'jaw': JAW_SHUT}),
    (0.62, {'forward': 0.09, 'pitch': 5, 'jaw': -10}),
    (1.00, {}),
]
CAST = [
    (0.00, {}),
    (0.30, {'lift': 0.05, 'forward': -0.07, 'pitch': -16, 'jaw': 10}),
    (0.48, {'lift': 0.06, 'forward': -0.05, 'pitch': -12, 'jaw': 16}),
    (IMPACT_CAST, {'lift': 0.04, 'forward': 0.06, 'pitch': 6, 'jaw': 16}),
    (0.80, {'lift': 0.02, 'forward': 0.03, 'pitch': 3, 'jaw': 6}),
    (1.20, {}),
]
HIT = [
    (0.00, {}),
    (0.10, {'forward': -0.10, 'lift': 0.03, 'pitch': -14, 'yaw': 16, 'roll': -8, 'jaw': 12}),
    (0.30, {'forward': -0.05, 'lift': 0.015, 'pitch': -6, 'yaw': 8, 'roll': -4, 'jaw': 4}),
    (0.50, {}),
]
DEATH = [
    (0.00, {}),
    (0.10, {'yaw': 8, 'roll': 6, 'jaw': 14, 'pitch': -12, 'lift': 0.03}),
    (0.20, {'yaw': -8, 'roll': -6, 'jaw': 16, 'pitch': -14, 'lift': 0.03}),
    (0.32, {'yaw': 6, 'roll': 4, 'jaw': 16, 'pitch': -8, 'lift': 0.02}),
    (0.42, {'yaw': 2, 'roll': 2, 'jaw': 12, 'pitch': -2, 'lift': 0.0, 'drop': 0.0}),
    (0.85, {'yaw': -6, 'roll': -30, 'pitch': 26, 'jaw': 8, 'drop': 1.0}),
    (1.00, {'yaw': -7, 'roll': -36, 'pitch': 30, 'jaw': 6, 'drop': 1.0, 'bounce': 1.0}),
    (1.20, {'yaw': -8, 'roll': -40, 'pitch': 32, 'jaw': 8, 'drop': 1.0}),
    (1.50, {'yaw': -8, 'roll': -40, 'pitch': 32, 'jaw': 8, 'drop': 1.0}),
]


def fidget(t):
    u = t / 2.0
    look = math.sin(2 * math.pi * u)
    env = math.sin(math.pi * u) ** 2
    chomp = 0.5 + 0.5 * math.cos(2 * math.pi * 3.0 * u)
    return dict(yaw=18 * look, roll=-3 * look, pitch=-5 * env + 1.5 * math.sin(4 * math.pi * u),
                jaw=JAW_SHUT + (JAW_SHUT * -1 + 4) * env * (1 - chomp), lift=0.012 * math.sin(2 * math.pi * u))


LIVING = {
    'Standing': (2.0, True, lambda t: hover(t, 2.0, 0.0, 0.025, lambda s: idle_jaw(s, 2.0))),
    'Walking': (1.0, True, lambda t: hover(t, 1.0, 8.0, 0.03, lambda s: -8 + 3 * math.sin(2 * math.pi * s))),
    'Running': (0.8, True, lambda t: hover(t, 0.8, 14.0, 0.035, lambda s: -2 + 4 * math.sin(2 * math.pi * s / 0.8))),
    'Attack': (1.0, False, lambda t: keyed(ATTACK, t)),
    'Cast': (1.2, False, lambda t: keyed(CAST, t)),
    'Hit': (0.5, False, lambda t: keyed(HIT, t)),
    'Fidget': (2.0, False, fidget),
}


def frames(seconds, loop):
    n = int(round(seconds * FPS))
    return [(f % n) / FPS if loop else f / FPS for f in range(n + 1)]


# pass 1: the lowest point over every living clip -> one uniform lift
low = {}
for name, (sec, loop, fn) in LIVING.items():
    m = 1e9
    for t in frames(sec, loop):
        pose(**fn(t)); m = min(m, lowest())
    low[name] = m
HOVER = -min(low.values())
print('LOWEST per clip (m, before lift)', {k: round(v, 4) for k, v in low.items()}, 'HOVER lift', round(HOVER, 4))


def living(fn):
    def f(t):
        p = fn(t); p['lift'] = p.get('lift', 0.0) + HOVER; pose(**p)
    return f


def death(t):
    k = keyed(DEATH, t)
    drop = k.pop('drop', 0.0); bounce = k.pop('bounce', 0.0)
    k['lift'] = k.get('lift', 0.0) + HOVER * (1 - ss(min(1.0, t / 0.42)))
    pose(**k)
    if drop > 0:
        lo = lowest()
        target = 0.03 * bounce
        root = rig.pose.bones['Body']
        root.matrix = Matrix.Translation(Vector((0, 0, (target - lo) * drop))) @ root.matrix
        bpy.context.view_layer.update()
    lo = lowest()                     # floor rule: the falling head never cuts the floor
    if lo < 0:
        root = rig.pose.bones['Body']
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
key_action('Death', 1.5, False, death)
dead_low = lowest()
key_action('Dead', 1.0, False, lambda t: death(1.5))
print('CLIP Death 1.5 Dead 1.0 corpse lowest', round(dead_low, 5))
json.dump({'fps': FPS, 'hover_lift_m': HOVER, 'impact_melee': IMPACT_MELEE, 'impact_cast': IMPACT_CAST,
           'jaw_shut_deg': JAW_SHUT, 'lowest_before_lift': low, 'clips': report},
          open(os.path.join(HERE, 'work', 'anim_info.json'), 'w'), indent=1)
rig.animation_data.action = bpy.data.actions['Standing']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'anim_v1.blend'))
print('SAVED anim_v1.blend')
