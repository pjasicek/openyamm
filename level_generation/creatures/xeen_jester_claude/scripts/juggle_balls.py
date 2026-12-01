"""Jester: the three juggling balls as bones Ball_R, Ball_G, Ball_B (no parent, rest on the floor behind the heels; the export builds a
sphere on each), keyed per frame in every clip from the final posed palms (after clip_timing.py, so the blends and
floor passes are in). A ball sits on the palm (palm point 3 cm off the hand bones, as export_runtime.py's sockets, plus the
ball radius along the palm normal: ball_gate.py measured the palm skin about 1.5 cm under the palm point).
- Standing, Walking, Fidget (author_juggle.py cascades, work/juggle.json): throw j at j x beat, right hand on even
  beats, ball j mod 3 (red, green, blue); a ball flies F = 3 beats - dwell under gravity from the thrower's palm at the
  throw to the catcher's palm at the catch, then rides the catcher's palm until its next throw. Loops wrap.
- Running: held, red and blue side by side in the right palm, green in the left.
- Hit and Attack (one-shots that start and end on Standing frame 0): each ball leaves its Standing frame-0 place, rises
  H on an arc (Attack: tossed high and fanned out while he kicks) and lands back on it at the clip's end, where the
  hands are back at Standing frame 0.
- Death: from the Standing frame-0 places the balls fly out in front, fall to the floor, bounce once and roll to rest
  (the original's attack frame 3 has them on the floor round his feet); Dead (the last Death frame) keeps them there.
Args: -- <in blend> <out blend>"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
rig = bpy.data.objects['Rig']; scene = bpy.context.scene; scene.render.fps = 30; scene.render.fps_base = 1
FPS, G, R_BALL = 30, 9.81, 0.045
BALLS = ['Ball_R', 'Ball_G', 'Ball_B']
JUG = json.load(open(os.path.join(common.WORK, 'juggle.json')))
MW = rig.matrix_world

# ---------------------------------------------------------------- bones
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects:
    o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
REST_HEAD = {'Ball_R': (-0.12, 0.30, R_BALL), 'Ball_G': (0.0, 0.30, R_BALL), 'Ball_B': (0.12, 0.30, R_BALL)}   # bind pose:
# on the floor behind the heels, apart (the keyed clips place them wherever they fly)
for n in BALLS:
    eb = rig.data.edit_bones.get(n) or rig.data.edit_bones.new(n)
    h = Vector(REST_HEAD[n]); eb.head = h; eb.tail = h + Vector((0, 0, 0.1)); eb.roll = 0.0; eb.parent = None; eb.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
REST_M = {n: rig.data.bones[n].matrix_local.copy() for n in BALLS}

# palm point and normal in each hand's frame (export_runtime.py's socket rule)
PALM = {}
for sd in 'LR':
    bh = rig.data.bones
    wr = bh[f'B_{sd}_Hand'].head_local; k2 = bh[f'B_{sd}_Finger2'].head_local
    across = bh[f'B_{sd}_Finger1'].head_local - bh[f'B_{sd}_Finger4'].head_local
    pn = (k2 - wr).cross(across).normalized()
    if pn.y > 0:
        pn = -pn
    pp = wr + (k2 - wr) * 0.45 + pn * 0.03
    Hi = bh[f'B_{sd}_Hand'].matrix_local.inverted()
    PALM[sd] = (Hi @ pp, (Hi.to_3x3() @ pn).normalized(), (Hi.to_3x3() @ across).normalized())


def set_act(act):
    rig.animation_data_create(); rig.animation_data.action = act
    if act is not None and getattr(act, 'slots', None) is not None and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]


def seats(act):
    """Per frame and hand: (ball seat on the palm, palm normal, lateral) in world."""
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1]); res = {'L': [], 'R': []}
    set_act(act)
    for f in range(f0, f1 + 1):
        scene.frame_set(f)
        for sd in 'LR':
            H = MW @ rig.pose.bones[f'B_{sd}_Hand'].matrix
            p, n, l = PALM[sd]
            nw = (H.to_3x3() @ n).normalized(); lw = (H.to_3x3() @ l).normalized()
            res[sd].append((np.array(H @ p + nw * (R_BALL - 0.03 + 0.03)), np.array(nw), np.array(lw)))   # ball_gate: palm skin
            # is ~1.5 cm under the palm point
    set_act(None)
    return res


def at(track, t, loop_frames=None):
    """Linear interpolation of a per-frame seat track at time t (s)."""
    x = t * FPS; n = len(track)
    if loop_frames:
        x %= (n - 1)
    x = min(max(x, 0.0), n - 1.0); i = min(int(x), n - 2); w = x - i
    return track[i][0] * (1 - w) + track[i + 1][0] * w


def cascade(name):
    J = JUG[name]; b, D, F = J['beat'], J['dwell'], J['flight']
    act = bpy.data.actions[name]; S = seats(act); n = len(S['R']); T = (n - 1) / FPS
    pos = np.zeros((3, n, 3))
    for k in range(n):
        t = k / FPS
        for i in range(3):
            # last throw of ball i at or before t: throws j = i + 3m
            m = math.floor((t / b - i) / 3 + 1e-9); j = i + 3 * m; tj = j * b
            thrower = 'R' if j % 2 == 0 else 'L'; catcher = 'L' if thrower == 'R' else 'R'
            tau = t - tj
            if tau < F:
                A = at(S[thrower], tj % T if tj < 0 else tj, True)
                B = at(S[catcher], (tj + F) % T, True)
                p = A + (B - A) * tau / F; p = p + np.array([0, 0, 1.0]) * 0.5 * G * tau * (F - tau)
            else:
                p = S[catcher][k][0]
            pos[i, k] = p
    return pos


def held(name):
    act = bpy.data.actions[name]; S = seats(act); n = len(S['R']); pos = np.zeros((3, n, 3))
    for k in range(n):
        (pr, nr, lr), (pl, _, _) = S['R'][k], S['L'][k]
        pos[0, k] = pr + lr * 0.036 + nr * 0.02; pos[2, k] = pr - lr * 0.036 + nr * 0.02; pos[1, k] = pl
    return pos


ST0 = cascade('Standing')[:, 0]                                     # every one-shot starts and ends here


def tossed(name, H, fan):
    n = int(bpy.data.actions[name].frame_range[1]) + 1; pos = np.zeros((3, n, 3))
    cen = ST0.mean(0)
    for i in range(3):
        out_ = ST0[i] - cen; out_[2] = 0; out_ = out_ / max(np.linalg.norm(out_), 1e-6)
        for k in range(n):
            s = k / (n - 1)
            pos[i, k] = ST0[i] + np.array([0, 0, 1.0]) * H * 4 * s * (1 - s) * (1 - 0.15 * i) + out_ * fan * math.sin(math.pi * s)
    return pos


def dropped(name):
    """Fly out in front, fall, one bounce, roll to rest."""
    n = int(bpy.data.actions[name].frame_range[1]) + 1; pos = np.zeros((3, n, 3))
    rest = [np.array([-0.55, -1.00, R_BALL]), np.array([0.45, -0.98, R_BALL]), np.array([-0.05, -1.15, R_BALL])]   # clear of the
    # falling body (its feet reach y -0.82 at frame 54, the corpse x -0.8..0.67, y -0.62..1.37)
    roll = [np.array([-0.10, -0.08, 0]), np.array([0.12, -0.05, 0]), np.array([0.02, -0.14, 0])]
    t_land = [0.62, 0.74, 0.86]; h_bounce, t_bounce, t_roll = 0.10, 0.29, 0.7
    for i in range(3):
        land = rest[i] - roll[i]
        for k in range(n):
            t = k / FPS
            if t <= t_land[i]:                                         # ballistic from the start place to the landing
                T = t_land[i]; tau = t
                vz = (land[2] - ST0[i][2] + 0.5 * G * T * T) / T
                xy = ST0[i][:2] + (land[:2] - ST0[i][:2]) * tau / T
                pos[i, k] = np.array([xy[0], xy[1], ST0[i][2] + vz * tau - 0.5 * G * tau * tau])
            elif t <= t_land[i] + t_bounce:                            # one small bounce, still moving out
                s = (t - t_land[i]) / t_bounce
                p = land + roll[i] * 0.5 * s; p = p.copy(); p[2] = R_BALL + h_bounce * 4 * s * (1 - s)
                pos[i, k] = p
            else:                                                       # roll the rest of the way, slowing down
                s = min(1.0, (t - t_land[i] - t_bounce) / t_roll); e = 1 - (1 - s) ** 2
                p = land + roll[i] * (0.5 + 0.5 * e); p = p.copy(); p[2] = R_BALL
                pos[i, k] = p
    return pos


TRACKS = {'Standing': cascade('Standing'), 'Walking': cascade('Walking'), 'Fidget': cascade('Fidget'),
          'Running': held('Running'), 'Hit': tossed('Hit', 0.30, 0.05), 'Attack': tossed('Attack', 0.85, 0.22),
          'Death': dropped('Death')}
rep = {}
for name, pos in TRACKS.items():
    act = bpy.data.actions[name]; set_act(act)
    for i, bn in enumerate(BALLS):
        pb = rig.pose.bones[bn]; pb.rotation_mode = 'QUATERNION'
        for k in range(pos.shape[1]):
            M = REST_M[bn].copy(); M.translation = Vector(pos[i, k].tolist())
            pb.matrix = MW.inverted() @ M
            bpy.context.view_layer.update()
            pb.keyframe_insert('location', frame=k); pb.keyframe_insert('rotation_quaternion', frame=k)
    set_act(None)
    lo = pos[:, :, 2].min(); hi = pos[:, :, 2].max()
    step = np.linalg.norm(np.diff(pos, axis=1), axis=2).max() if pos.shape[1] > 1 else 0
    rep[name] = (round(float(lo), 3), round(float(hi), 3), round(float(step) * 100, 1))
    print(f'BALLS {name}: frames {pos.shape[1]}, ball z {lo:.3f}..{hi:.3f} m, largest step per frame {step * 100:.1f} cm')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
