"""Brood procedural clips (30 fps) on work/<in>.blend (Rig + Body); saves work/anim.blend and work/clips.json.

Clips: Standing, Walking, Running, Attack (two-blade strike), Spit (acid spit from Socket_Mouth), Hit, Death, Dead,
Fidget. Every frame is a function of time (quadruped playbook step 7):
  - legs: two-bone IK (Thigh + Shin) on footholds, knee pole up and out, the foot keeps its rest direction plus a
    toe pitch in swing; the planted claw (lowest vertex of the lower-leg piece) sits on the floor;
  - gait: trot with diagonal pairs (FL+RR, FR+RL), footholds pulled in so hip-to-ankle stays under REACH of the
    chain; running: longer stride, lower duty, lower body, scythes swept back;
  - scythes, neck/head, mandibles, abdomen chain: keyed parameter sets with smoothstep between keys;
  - floor rules every frame: the body is raised when any non-foot vertex dips under the floor; the corpse is grounded
    exactly (lowest vertex at 0) at the end of Death and in Dead.
Socket_Sac pulses (scale 1 to 1.07) in every clip, a whole number of beats per clip (the Brood Mother's egg sac).
Usage: blender -b --factory-startup --python anim.py -- [in.blend]"""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import posing as PO

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SRC = argv[0] if argv else os.path.join(P, 'work', 'uv.blend')
bpy.ops.wm.open_mainfile(filepath=SRC)
rig = bpy.data.objects['Rig']; mesh = bpy.data.objects['Body']
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
FPS = 30
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
LEGS = ['FL', 'FR', 'RL', 'RR']
PAIR_A = ('FL', 'RR')
REACH = 0.955
PB = rig.pose.bones
LIFT_FIX = [0.0]   # floor rule for living clips: extra hip lift, legs re-solved


def reset():
    PO.reset(rig)


reset()
REST = {b.name: b.matrix.copy() for b in PB}
REST_HIP = {l: PB[f'Thigh_{l}'].head.copy() for l in LEGS}
REST_KNEE = {l: PB[f'Shin_{l}'].head.copy() for l in LEGS}
REST_ANKLE = {l: PB[f'Foot_{l}'].head.copy() for l in LEGS}
REST_TOE = {l: PB[f'Foot_{l}'].tail.copy() for l in LEGS}
CHAIN = {l: PB[f'Thigh_{l}'].length + PB[f'Shin_{l}'].length for l in LEGS}
FOOTVEC = {l: REST_TOE[l] - REST_ANKLE[l] for l in LEGS}

# ---------------------------------------------------------------- mesh sampling
names = [g.name for g in mesh.vertex_groups]
dom = np.array([names[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in mesh.data.vertices])
IS_FOOTPIECE = np.char.startswith(dom.astype(str), 'Shin_') | np.char.startswith(dom.astype(str), 'Foot_')


def mesh_co():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg); me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); ev.to_mesh_clear()
    return co.reshape(-1, 3)


REST_CO = mesh_co()
REST_MIN = float(REST_CO[:, 2].min())


def ss(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def keyed(keys, t):
    """keys: list of (time, value-tuple); smoothstep between keys, held outside."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            u = ss((t - t0) / max(t1 - t0, 1e-6))
            return tuple(x + (y - x) * u for x, y in zip(a, b))
    return keys[-1][1]


# ---------------------------------------------------------------- posing primitives
def rot_local(name, rx=0.0, ry=0.0, rz=0.0):
    """Rotate a bone about its own rest-relative axes (degrees), on top of its current rotation."""
    b = PB[name]; b.rotation_mode = 'QUATERNION'
    q = Quaternion(X, math.radians(rx)) @ Quaternion(Y, math.radians(ry)) @ Quaternion(Z, math.radians(rz))
    b.rotation_quaternion = b.rotation_quaternion @ q


def rot_world(name, axis, deg, pivot=None):
    PO.rotate_world(rig, name, axis, deg, pivot)


def body_pose(lift=0.0, fwd=0.0, side=0.0, pitch=0.0, roll=0.0, yaw=0.0):
    """Hips: translate, then pitch (+ = front up), roll (+ = left side up), yaw (+ = turn left) about the hips."""
    b = PB['Body']
    b.matrix = Matrix.Translation(Vector((side, -fwd, lift + LIFT_FIX[0]))) @ b.matrix
    bpy.context.view_layer.update()
    if pitch:
        rot_world('Body', X, -pitch)  # world +X rotation pitches the front (-Y) down
    if roll:
        rot_world('Body', Y, -roll)
    if yaw:
        rot_world('Body', Z, yaw)


def chest_pose(pitch=0.0, yaw=0.0, roll=0.0):
    if pitch: rot_world('Chest', X, -pitch)
    if yaw: rot_world('Chest', Z, yaw)
    if roll: rot_world('Chest', Y, -roll)


def head_pose(pitch=0.0, yaw=0.0, roll=0.0, neck=0.5):
    for n, share in (('Neck', neck), ('Head', 1 - neck)):
        if pitch: rot_world(n, X, -pitch * share)
        if yaw: rot_world(n, Z, yaw * share)
        if roll: rot_world(n, Y, -roll * share)


def mandibles(open_deg):
    """Open the mandibles outward and down (both sides mirrored)."""
    for s, sx in (('L', 1), ('R', -1)):
        b = PB[f'Mandible_{s}']
        rot_world(f'Mandible_{s}', Y, -open_deg * sx * 0.8)
        rot_world(f'Mandible_{s}', Z, open_deg * sx * 0.6)


def abdomen(lift=0.0, sway=0.0, phase=0.0, curl=0.0):
    """Abdomen chain: per-segment pitch (+ lifts the tip) and yaw sway with a phase lag toward the tip."""
    for i in range(1, 6):
        k = i / 5
        p = lift * (0.4 + 0.6 * k) / 3 + curl * k
        y = sway * k * math.sin(phase - 0.7 * i)
        if p: rot_world(f'Abd{i}', X, p)  # +X lifts the rear (+Y) end
        if y: rot_world(f'Abd{i}', Z, y)


def scythe(side, shoulder=(0, 0, 0), elbow=0.0, blade=0.0, out=0.0):
    """side 'L'/'R'. shoulder=(raise, swing forward, twist) degrees in world terms, elbow/blade fold degrees
    (+ folds the forearm up / the blade down-in), out = swing the arm outward (+) about the body axis."""
    sx = 1 if side == 'L' else -1
    sh = f'Shoulder_{side}'
    raise_, fwd, twist = shoulder
    if out: rot_world(sh, Y, -out * sx)
    if raise_: rot_world(sh, Y, -raise_ * sx)
    if fwd: rot_world(sh, Z, fwd * sx)
    if twist:
        axis = (PB[sh].tail - PB[sh].head).normalized(); rot_world(sh, axis, twist * sx)
    if elbow:
        b = PB[f'Forearm_{side}']; ax = (PB[sh].tail - PB[sh].head).normalized().cross(Z).normalized()
        rot_world(f'Forearm_{side}', ax, elbow * sx)
    if blade:
        f = PB[f'Forearm_{side}']; ax = (f.tail - f.head).normalized().cross(Z).normalized()
        rot_world(f'Blade_{side}', ax, blade * sx)


def place_foot(leg, toe, pitch=0.0):
    """IK so the toe (Foot tail) reaches `toe`; the foot keeps its rest direction turned by the body yaw only and
    pitched by `pitch` degrees (+ = claw tip down)."""
    hip = PB[f'Thigh_{leg}'].head.copy()
    rot = Quaternion(Z, 0.0)
    if pitch:
        hor = Vector((FOOTVEC[leg].x, FOOTVEC[leg].y, 0))
        if hor.length > 1e-4:
            rot = Quaternion(hor.normalized().cross(Z), -math.radians(pitch))
    ankle = toe - rot @ FOOTVEC[leg]
    knee_dir = REST_KNEE[leg] - REST_HIP[leg]
    out = Vector((knee_dir.x, knee_dir.y, 0)).normalized()
    pole = hip + out * 0.4 + Z * 0.6
    PO.two_bone_ik(rig, f'Thigh_{leg}', f'Shin_{leg}', ankle, pole)
    f = PB[f'Foot_{leg}']
    f.matrix = Matrix.LocRotScale(f.head.copy(), rot @ REST[f'Foot_{leg}'].to_quaternion(), Vector((1, 1, 1)))
    bpy.context.view_layer.update()
    return (f.tail - toe).length


def sac(t, period=1.8, amp=0.07, length=None):
    """Egg-sac pulse; a whole number of beats over the clip so loops close."""
    if length:
        period = length / max(1, round(length / period))
    s = 1 + amp * (0.5 - 0.5 * math.cos(2 * math.pi * t / period))
    PB['Socket_Sac'].scale = (s, s, s)


def planted_feet(lift=0.0, pull=0.0):
    """Feet at their rest footholds (pulled toward the hips by `pull`), on the floor."""
    for l in LEGS:
        toe = REST_TOE[l].copy()
        h = REST_HIP[l]
        toe.x -= (toe.x - h.x) * pull; toe.y -= (toe.y - h.y) * pull * 0.5
        place_foot(l, Vector((toe.x, toe.y, 0.0)))


# ---------------------------------------------------------------- clips
CLIPS = {}


def clip(name, seconds, loop=True):
    def wrap(fn):
        CLIPS[name] = (seconds, loop, fn); return fn
    return wrap


STAND_LIFT = -0.04   # a slight crouch gives the straight-strut legs a bent knee


def idle_upper(t, T, scale=1.0):
    w = 2 * math.pi * t / T
    chest_pose(pitch=1.5 * math.sin(w) * scale)
    head_pose(pitch=-2 * math.sin(w + 0.6) * scale, yaw=3 * math.sin(w * 1 + 1.3) * scale)
    for s in 'LR':
        scythe(s, shoulder=(3 * math.sin(w + (0 if s == 'L' else 0.5)) * scale, 0, 0), elbow=-4 * math.sin(w + 0.4) * scale)
    mandibles(4 + 4 * math.sin(2 * w))
    abdomen(lift=4 * math.sin(w + 0.3) * scale, sway=3 * scale, phase=w)


@clip('Standing', 2.4)
def standing(t, T):
    reset()
    w = 2 * math.pi * t / T
    body_pose(lift=STAND_LIFT + 0.012 * math.sin(w), pitch=0.8 * math.sin(w + 0.2))
    idle_upper(t, T)
    planted_feet()
    sac(t, length=T)


@clip('Fidget', 2.4)
def fidget(t, T):
    """Cocks its head, tests the air with the mandibles, scrapes the left blade over the right."""
    reset()
    w = 2 * math.pi * t / T
    body_pose(lift=STAND_LIFT + 0.01 * math.sin(w), yaw=keyed([(0, (0,)), (0.7, (6,)), (1.7, (6,)), (2.4, (0,))], t)[0])
    hp, hy, hr = keyed([(0, (0, 0, 0)), (0.5, (-8, 14, 18)), (1.0, (-4, 10, 14)), (1.5, (6, -6, -10)),
                        (2.0, (2, -2, -3)), (2.4, (0, 0, 0))], t)
    head_pose(pitch=hp, yaw=hy, roll=hr)
    mandibles(keyed([(0, (4,)), (0.6, (18,)), (0.8, (2,)), (1.0, (16,)), (1.2, (3,)), (2.4, (4,))], t)[0])
    lr, lf, le = keyed([(0, (0, 0, 0)), (0.9, (0, 0, 0)), (1.3, (18, 20, 25)), (1.55, (10, 30, 10)),
                        (1.8, (16, 22, 22)), (2.4, (0, 0, 0))], t)
    scythe('L', shoulder=(lr, lf, 0), elbow=le)
    scythe('R', shoulder=(4 * math.sin(w), 0, 0))
    abdomen(lift=6 * math.sin(w), sway=6, phase=w)
    planted_feet()
    sac(t, length=T)


def gait(t, T, stride, duty, lift, base, bob, pitch, sway, run=False):
    reset()
    p = t / T
    w = 2 * math.pi * p
    body_pose(lift=base + bob * math.cos(2 * w), pitch=pitch, roll=1.5 * math.sin(w), yaw=2 * math.sin(w))
    chest_pose(pitch=1.5 * math.cos(2 * w))
    head_pose(pitch=-2 * math.cos(2 * w + 0.5), yaw=-2 * math.sin(w))
    for s in 'LR':
        sx = 1 if s == 'L' else -1
        if run:
            scythe(s, shoulder=(-8, -30, 0), elbow=-20, blade=25)
        else:
            scythe(s, shoulder=(4 * math.sin(w + (0 if s == 'L' else math.pi)), 8 * math.sin(w + (0 if s == 'L' else math.pi)), 0))
    mandibles(5)
    abdomen(lift=3 + 3 * math.cos(2 * w + 0.8), sway=sway, phase=w)
    miss = 0.0
    for l in LEGS:
        q = (p + (0.0 if l in PAIR_A else 0.5) + (0.04 if l[0] == 'R' else 0.0)) % 1.0
        cx, cy = FOOTHOLD[l]
        s = stride * duty
        if q < duty:
            y = cy - s / 2 + s * (q / duty); z = 0.0; pit = 0.0
        else:
            u = (q - duty) / (1 - duty)
            y = cy + s / 2 - s * ss(u); z = lift * math.sin(math.pi * u) ** 0.8; pit = 20 * math.sin(math.pi * u)
        miss = max(miss, place_foot(l, Vector((cx, y, z)), pit))
    sac(t, length=T)
    return miss


def plan_footholds(stride, duty, base):
    """Pull each rest foothold in (radially) and along the body until hip-to-ankle stays <= REACH x chain over the
    stance sweep with the body lowered by `base`."""
    out = {}
    for l in LEGS:
        hip = REST_HIP[l] + Vector((0, 0, base)); toe = REST_TOE[l]
        best = None
        for r in np.linspace(0.75, 1.0, 26):
            for dy in np.linspace(-0.25, 0.25, 26):
                cx = hip.x + (toe.x - hip.x) * r; cy = hip.y + (toe.y - hip.y) * r + dy
                worst = 0
                for k in np.linspace(-0.5, 0.5, 9):
                    ankle = Vector((cx, cy + k * stride * duty, 0)) - FOOTVEC[l]
                    worst = max(worst, (ankle - hip).length / CHAIN[l])
                cost = 100 * max(0, worst - REACH) + abs(1 - r) + abs(dy)
                if best is None or cost < best[0]:
                    best = (cost, cx, cy, worst, r, dy)
        out[l] = best[1:3]
        print(f'FOOTHOLD {l} r {best[4]:.2f} dy {best[5]:+.2f} worst {best[3]:.3f}')
    return out


GAITS = {'Walking': dict(T=0.8, stride=0.80, duty=0.6, lift=0.10, base=-0.10, bob=0.012, pitch=0.0, sway=4),
         'Running': dict(T=0.6, stride=1.35, duty=0.42, lift=0.16, base=-0.15, bob=0.02, pitch=-3.0, sway=6, run=True)}
FOOTHOLD = {}


def make_gait(name, g):
    def fn(t, T):
        global FOOTHOLD
        FOOTHOLD = FH[name]
        return gait(t, T, g['stride'], g['duty'], g['lift'], g['base'], g['bob'], g['pitch'], g['sway'], g.get('run', False))
    CLIPS[name] = (g['T'], True, fn)


FH = {}
for name, g in GAITS.items():
    FH[name] = plan_footholds(g['stride'], g['duty'], g['base'])
    make_gait(name, g)


@clip('Attack', 1.0, loop=False)
def attack(t, T):
    """Rears up with both scythes high, then hacks both blades down and forward (impact 0.50 s)."""
    reset()
    lift, fwd, pitch = keyed([(0, (STAND_LIFT, 0, 0)), (0.30, (0.06, -0.06, 14)), (0.42, (0.04, -0.02, 10)),
                              (0.52, (-0.015, 0.10, -4)), (0.70, (-0.015, 0.08, -3)), (1.0, (STAND_LIFT, 0, 0))], t)
    body_pose(lift=lift, fwd=fwd, pitch=pitch)
    cp, = keyed([(0, (0,)), (0.30, (8,)), (0.52, (-12,)), (0.75, (-8,)), (1.0, (0,))], t)
    chest_pose(pitch=cp)
    hp, = keyed([(0, (0,)), (0.30, (6,)), (0.52, (-14,)), (1.0, (0,))], t)
    head_pose(pitch=hp - pitch * 0.5)
    mandibles(keyed([(0, (4,)), (0.3, (25,)), (0.5, (30,)), (0.7, (10,)), (1.0, (4,))], t)[0])
    r, f, e, b = keyed([(0, (0, 0, 0, 0)), (0.30, (45, -10, 35, -10)), (0.40, (50, -14, 40, -14)),
                        (0.52, (-15, 45, -25, 30)), (0.70, (-12, 40, -20, 25)), (1.0, (0, 0, 0, 0))], t)
    for s in 'LR':
        scythe(s, shoulder=(r, f, 0), elbow=e, blade=b)
    abdomen(lift=keyed([(0, (0,)), (0.3, (-8,)), (0.52, (12,)), (1.0, (0,))], t)[0])
    planted_feet()
    sac(t, length=T)


@clip('Spit', 1.1, loop=False)
def spit(t, T):
    """Draws the head back with the mandibles wide, then thrusts it forward and spits (release 0.60 s)."""
    reset()
    lift, fwd, pitch = keyed([(0, (STAND_LIFT, 0, 0)), (0.40, (0.0, -0.08, 8)), (0.60, (-0.05, 0.08, -6)),
                              (0.80, (-0.05, 0.05, -4)), (1.1, (STAND_LIFT, 0, 0))], t)
    body_pose(lift=lift, fwd=fwd, pitch=pitch)
    cp, hp = keyed([(0, (0, 0)), (0.40, (10, 14)), (0.60, (-10, -12)), (0.80, (-6, -6)), (1.1, (0, 0))], t)
    chest_pose(pitch=cp)
    head_pose(pitch=hp)
    mandibles(keyed([(0, (4,)), (0.40, (32,)), (0.58, (40,)), (0.75, (14,)), (1.1, (4,))], t)[0])
    r, f, e = keyed([(0, (0, 0, 0)), (0.40, (12, -20, 10)), (0.60, (4, -8, 0)), (1.1, (0, 0, 0))], t)
    for s in 'LR':
        scythe(s, shoulder=(r, f, 0), elbow=e)
    abdomen(lift=keyed([(0, (0,)), (0.4, (10,)), (0.6, (-6,)), (1.1, (0,))], t)[0], sway=0)
    planted_feet()
    sac(t, length=T)


@clip('Hit', 0.5, loop=False)
def hit(t, T):
    reset()
    lift, fwd, pitch, roll = keyed([(0, (STAND_LIFT, 0, 0, 0)), (0.12, (0.0, -0.07, 9, 4)), (0.5, (STAND_LIFT, 0, 0, 0))], t)
    body_pose(lift=lift, fwd=fwd, pitch=pitch, roll=roll)
    head_pose(pitch=keyed([(0, (0,)), (0.12, (16,)), (0.5, (0,))], t)[0], roll=keyed([(0, (0,)), (0.12, (-10,)), (0.5, (0,))], t)[0])
    mandibles(keyed([(0, (4,)), (0.12, (30,)), (0.5, (4,))], t)[0])
    for s in 'LR':
        scythe(s, shoulder=keyed([(0, (0, 0, 0)), (0.12, (18, -12, 0)), (0.5, (0, 0, 0))], t), elbow=keyed([(0, (0,)), (0.12, (20,)), (0.5, (0,))], t)[0])
    abdomen(lift=keyed([(0, (0,)), (0.12, (-10,)), (0.5, (0,))], t)[0])
    planted_feet()
    sac(t, length=T)


DEATH_T = 1.5


def death_pose(t):
    """Recoil, legs buckle, the body drops and rolls onto its right side; legs curl in like a dead insect."""
    lift, pitch, roll = keyed([(0, (STAND_LIFT, 0, 0)), (0.25, (0.04, 12, 0)), (0.55, (-0.25, -4, 20)),
                               (0.95, (-0.45, -2, 82)), (1.2, (-0.45, 0, 92)), (1.5, (-0.45, 0, 90))], t)
    body_pose(lift=lift, pitch=pitch, roll=roll)
    head_pose(pitch=keyed([(0, (0,)), (0.25, (20,)), (0.8, (-25,)), (1.5, (-30,))], t)[0],
              roll=keyed([(0, (0,)), (0.25, (-15,)), (1.5, (10,))], t)[0])
    mandibles(keyed([(0, (4,)), (0.25, (38,)), (0.9, (20,)), (1.5, (24,))], t)[0])
    for s in 'LR':
        r, f, e, b = keyed([(0, (0, 0, 0, 0)), (0.25, (40, -10, 30, 0)), (0.8, (-10, 25, -40, 40)),
                            (1.5, (-20, 35, -55, 55))], t)
        scythe(s, shoulder=(r, f, 0), elbow=e, blade=b)
    abdomen(lift=keyed([(0, (0,)), (0.25, (12,)), (0.9, (-6,)), (1.5, (-4,))], t)[0], curl=keyed([(0, (0,)), (1.2, (6,)), (1.5, (6,))], t)[0])
    # legs: FK curl toward the belly (thigh up/in, shin folded), growing through the fall
    c = ss((t - 0.35) / 0.8)
    for l in LEGS:
        sx = 1 if l[1] == 'L' else -1
        th, sh = PB[f'Thigh_{l}'], PB[f'Shin_{l}']
        rot_world(f'Thigh_{l}', Y, -sx * 25 * c)
        ax = (th.tail - th.head).normalized().cross(Z)
        if ax.length > 1e-4:
            rot_world(f'Shin_{l}', ax.normalized(), -sx * 55 * c)


@clip('Death', DEATH_T, loop=False)
def death(t, T):
    reset()
    death_pose(t)
    sac(t, length=T)


@clip('Dead', 1.0, loop=False)
def dead(t, T):
    reset()
    death_pose(DEATH_T)
    sac(0.0)


# ---------------------------------------------------------------- keying with floor rules
def key_clip(name, T, loop, fn):
    n = int(round(T * FPS))
    poses, info = [], {'frames': n, 'seconds': n / FPS}
    lows, foot_lows, misses, body_lows, lifts = [], [], [], [], [0.0]
    corpse = name in ('Death', 'Dead')
    for f in range(n + 1):
        t = (f % n if loop else f) / FPS
        LIFT_FIX[0] = 0.0
        m = fn(t, T) or 0.0
        bpy.context.view_layer.update()
        co = mesh_co()
        if not corpse:
            for _ in range(3):  # raise the hips until no non-foot vertex dips under the floor; feet stay planted
                lb = float(co[~IS_FOOTPIECE, 2].min())
                if lb >= 0.0:
                    break
                LIFT_FIX[0] += -lb + 0.004
                m = fn(t, T) or 0.0
                bpy.context.view_layer.update()
                co = mesh_co()
            lifts.append(LIFT_FIX[0])
        low_body = float(co[~IS_FOOTPIECE, 2].min())
        low = float(co[:, 2].min())
        if corpse:
            # raise when sinking; from 1.1 s on ground the lowest point exactly
            shift = -low if (low < 0 or t >= 1.1 or name == 'Dead') else 0.0
            if t > 0.95 and t < 1.1:
                shift = -low * ss((t - 0.95) / 0.15) if low > 0 else -low
        else:
            shift = 0.0  # living clips: feet are IK-planted; a sinking body is reported (body_lowest), not hidden
        if abs(shift) > 1e-5:
            PB['Body'].matrix = Matrix.Translation(Vector((0, 0, shift))) @ PB['Body'].matrix
            bpy.context.view_layer.update()
            if not corpse:
                # feet stay planted: re-solve legs against the moved hips
                pass
            co = mesh_co(); low = float(co[:, 2].min())
        lows.append(low); misses.append(m); body_lows.append(float(co[~IS_FOOTPIECE, 2].min()))
        foot_lows.append(float(co[IS_FOOTPIECE, 2].min()))
        poses.append({b.name: (b.rotation_quaternion.copy(), b.location.copy(), b.scale.copy()) for b in PB})
    act = bpy.data.actions.new(name); act.use_fake_user = True
    if rig.animation_data is None:
        rig.animation_data_create()
    rig.animation_data.action = act
    prev = {}
    for f, pose in enumerate(poses):
        for b in PB:
            q, loc, sc = pose[b.name]
            if b.name in prev and prev[b.name].dot(q) < 0:
                q = -q
            prev[b.name] = q
            b.rotation_quaternion = q; b.location = loc; b.scale = sc
            b.keyframe_insert('rotation_quaternion', frame=f)
            b.keyframe_insert('location', frame=f)
            b.keyframe_insert('scale', frame=f)
    act.use_frame_range = True; act.frame_start, act.frame_end = 0, n
    rig.animation_data.action = None
    info.update(lowest=[round(min(lows), 4), round(max(lows), 4)], foot_lowest=[round(min(foot_lows), 4), round(max(foot_lows), 4)],
                end_lowest=round(lows[-1], 4), body_lowest=round(min(body_lows), 4), floor_lift=round(max(lifts), 4), tip_miss_mm=round(1000 * max(misses), 1))
    print('CLIP', name, json.dumps(info), flush=True)
    return info


report = {}
for name in ('Standing', 'Walking', 'Running', 'Attack', 'Spit', 'Hit', 'Death', 'Dead', 'Fidget'):
    T, loop, fn = CLIPS[name]
    report[name] = key_clip(name, T, loop, fn)
report['_gaits'] = {k: {kk: v for kk, v in g.items()} for k, g in GAITS.items()}
json.dump(report, open(os.path.join(P, 'work', 'clips.json'), 'w'), indent=1)
reset()
bpy.context.scene.render.fps = FPS; bpy.context.scene.render.fps_base = 1
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P, 'work', 'anim.blend'))
print('ANIM_DONE')
