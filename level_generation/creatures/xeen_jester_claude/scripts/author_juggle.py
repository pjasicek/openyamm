"""Jester: authored juggling arms (a three-ball cascade) over a clip's own body (Standing, Walking, Fidget).

The cascade, in beats of B seconds (hands throw alternately, right on even beats, left on odd ones):
- each hand's cycle is 2B: it carries a ball inward along a scoop (dip DIP) for the dwell D and throws it upward at its
  INNER point, then travels empty outward over a small rise to its OUTER point and catches the ball coming across;
- a ball flies F = 3B - D from one hand's inner point to the other hand's outer point, so the pattern repeats every
  6B (each ball back in the same hand) and a clip of 6B x k loops exactly.
Targets are palm points (the socket point export_runtime.py puts 3 cm off the palm), defined in the rest frame and
carried by the chest (B_Spine2) per frame, so the hands follow the idle's breathing and the walk's bob and sway. The
hand is turned palm up, fingers forward and 20 deg out, the palm tilted 15 deg toward the midline; the elbow bends
down, back and out (pole). Clavicles keep the clip's own motion. Fingers stay open (the sprite's open palms).
Each item: <Action>:<beat s>:<dwell s>[:<cycles>] - cycles > 1 repeats the source clip first (the 1.0 s walk becomes a
2.0 s clip so one 6B cascade fits it). Writes work/juggle.json (per clip beat, dwell, flight, hand path) for
juggle_balls.py. Args: -- <in blend> <out blend> <item> [...]"""
import bpy, sys, os, json, math
from mathutils import Vector, Matrix, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import armik, common
a = sys.argv[sys.argv.index('--') + 1:]
src, out, items = a[0], a[1], a[2:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
rig = bpy.data.objects['Rig']; scene = bpy.context.scene; scene.render.fps = 30; scene.render.fps_base = 1
FPS = 30
Z0, Y0, X_IN, X_OUT = 1.00, -0.36, 0.09, 0.27          # palm path (rest frame, m): height, forward, inner / outer |x|
RISE, DIP = 0.04, 0.07
JPATH = os.path.join(common.WORK, 'juggle.json')
JUG = json.load(open(JPATH)) if os.path.exists(JPATH) else {}


def set_act(act):
    rig.animation_data_create(); rig.animation_data.action = act
    if act is not None and getattr(act, 'slots', None) is not None and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]


def smooth(s):
    s = min(1.0, max(0.0, s)); return s * s * (3 - 2 * s)


# rest hand frames: palm point and the palm basis (finger direction, palm normal)
MW = rig.matrix_world
REST = {}
for sd in 'LR':
    bh = rig.data.bones
    wr = MW @ bh[f'B_{sd}_Hand'].head_local; k2 = MW @ bh[f'B_{sd}_Finger2'].head_local
    across = (MW @ bh[f'B_{sd}_Finger1'].head_local) - (MW @ bh[f'B_{sd}_Finger4'].head_local)
    pn = (k2 - wr).cross(across).normalized()
    if pn.y > 0:
        pn = -pn                                                     # the A-pose palms face forward (-Y)
    palm = wr + (k2 - wr) * 0.45 + pn * 0.03
    fd = (k2 - wr).normalized(); pn = (pn - fd * pn.dot(fd)).normalized()
    Bm = Matrix((fd, pn, fd.cross(pn))).transposed()
    out_ = 1.0 if sd == 'L' else -1.0                              # character faces -Y; left = +X
    ft = Vector((out_ * 0.34, -0.94, -0.10)).normalized()
    nt = Vector((-out_ * 0.26, 0.0, 0.97)); nt = (nt - ft * nt.dot(ft)).normalized()
    Bt = Matrix((ft, nt, ft.cross(nt))).transposed()
    D = Bt @ Bm.transposed()                                         # rest hand -> juggling hand (world delta)
    REST[sd] = {'wr': wr, 'palm_off': palm - wr, 'delta': D, 'out': out_,
                'hand_rest': (MW @ bh[f'B_{sd}_Hand'].matrix_local).to_3x3().normalized()}
C_REST = MW @ rig.data.bones['B_Spine2'].matrix_local


def palm_target(sd, t, beat, dwell):
    """Rest-frame palm point of hand sd at time t (s) of the cascade."""
    out_ = REST[sd]['out']
    t0 = 0.0 if sd == 'R' else beat                                 # first throw of this hand
    u = (t - t0) % (2 * beat)
    inner = Vector((out_ * X_IN, Y0, Z0)); outer = Vector((out_ * X_OUT, Y0, Z0))
    empty = 2 * beat - dwell
    if u < empty:                                                     # thrown: inner -> outer over a small rise
        s = u / empty
        p = inner.lerp(outer, smooth(s)); p.z += RISE * math.sin(math.pi * s)
    else:                                                             # carrying: outer -> inner along the scoop
        s = (u - empty) / dwell
        p = outer.lerp(inner, smooth(s)); p.z -= DIP * math.sin(math.pi * s)
    return p


def repeat(act, cycles):
    """Re-key act as `cycles` copies of itself (sampled per frame; last frame = first)."""
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1]); n = f1 - f0
    snaps = []
    set_act(act)
    for f in range(f0, f1):
        scene.frame_set(f)
        snaps.append({pb.name: (pb.rotation_quaternion.copy(), pb.location.copy()) for pb in rig.pose.bones})
    set_act(None)
    name = act.name; bpy.data.actions.remove(act)
    new = bpy.data.actions.new(name); new.use_fake_user = True; set_act(new)
    prev = {}
    for i in range(n * cycles + 1):
        s = snaps[i % n]
        for bn, (q, l) in s.items():
            pb = rig.pose.bones[bn]; pb.rotation_mode = 'QUATERNION'
            if bn in prev and q.dot(prev[bn]) < 0:
                q = -q
            prev[bn] = q; pb.rotation_quaternion = q; pb.location = l
            pb.keyframe_insert('rotation_quaternion', frame=i)
            if bn == 'B_Pelvis':
                pb.keyframe_insert('location', frame=i)
    new.use_frame_range = True; new.frame_start, new.frame_end = 0, n * cycles
    set_act(None)
    return new


for item in items:
    parts = item.split(':'); name = parts[0]; beat = float(parts[1]); dwell = float(parts[2])
    cycles = int(parts[3]) if len(parts) > 3 else 1
    act = bpy.data.actions[name]
    if cycles > 1:
        act = repeat(act, cycles)
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    dur = (f1 - f0) / FPS
    k = dur / (6 * beat)
    if abs(k - round(k)) > 0.02:
        raise SystemExit(f'{name}: {dur:.3f} s is not a whole number of 6 x {beat} s cascades')
    beat = dur / (6 * round(k))                                       # exact loop
    flight = 3 * beat - dwell
    poses, stats = [], []
    for f in range(f0, f1 + 1):
        set_act(act); scene.frame_set(f)
        C = MW @ rig.pose.bones['B_Spine2'].matrix
        carry = C @ C_REST.inverted()
        t = (f - f0) / FPS
        pose = {}
        for sd in 'LR':
            R = REST[sd]
            ptgt = carry @ palm_target(sd, t, beat, dwell)
            hand_rot = carry.to_3x3().normalized() @ R['delta'] @ R['hand_rest']
            wrist = ptgt - carry.to_3x3().normalized() @ (R['delta'] @ R['palm_off'])
            S = armik.W(rig, f'B_{sd}_UpperArm').translation
            pole = S + carry.to_3x3().normalized() @ Vector((R['out'] * 0.25, 0.15, -0.6))
            reach = armik.solve(rig, sd, wrist, pole=pole, hand_rot=hand_rot)
            sw, tw = armik.wrist_cost(rig, sd, hand_rot)
            stats.append((sd, reach, sw, tw))
            for bn in (f'B_{sd}_UpperArm', f'B_{sd}_Forearm', f'B_{sd}_Hand'):
                pose[bn] = rig.pose.bones[bn].matrix_basis.to_quaternion()
        poses.append(pose)
    set_act(act)
    prev = {}
    for i, f in enumerate(range(f0, f1 + 1)):
        for bn, q in poses[i].items():
            pb = rig.pose.bones[bn]; pb.rotation_mode = 'QUATERNION'
            if bn in prev and q.dot(prev[bn]) < 0:
                q = -q
            prev[bn] = q; pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=f)
    set_act(None)
    JUG[name] = {'beat': beat, 'dwell': dwell, 'flight': flight, 'frames': f1 - f0 + 1, 'apex_m': 9.81 * flight ** 2 / 8}
    print(f'JUGGLE {name}: {dur:.3f} s, beat {beat:.3f} s, dwell {dwell:.2f} s, flight {flight:.3f} s '
          f'(rise {9.81 * flight ** 2 / 8:.2f} m), reach max {max(s[1] for s in stats):.3f}, wrist swing max '
          f'{max(s[2] for s in stats):.1f} deg, hand twist {min(s[3] for s in stats):.0f}..{max(s[3] for s in stats):.0f} deg')
json.dump(JUG, open(JPATH, 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
