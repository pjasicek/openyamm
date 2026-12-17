"""Clips for the Rise of Baa spider. Reads n/work/rig_<tag>.blend, writes n/work/anim_<tag>.blend.

1. Action clips from the installed MM6 spider (assets_source/worlds/mm6/models/mm6_spi1.glb: same 28 bone names;
   its Attack, Hit, Death and Fidget were fitted to LoMM's SPIDER/SPIDER2 by the December rework, attack motion 0.99
   of MM9's non-bipeds). Transfer by world rotation: each of our bones turns, in world space, as the source bone turns
   away from its rest; the Thorax also moves by the source's offset times our/source hip height. Legs whose source
   tip stays near the floor are re-planted by IK on our longer legs (blended by the source tip's height), so the
   feet hold instead of skating. Floor rule every frame (the body lifts out of the floor; the corpse is grounded).
2. Walk2, Run2, Sprint: an alternating tetrapod (L1 R2 L3 R4 / R1 L2 R3 L4) on IK footholds as
   mm6_spi1_claude/scripts/gait2_spi1.py, authored at the game's speeds for our scale (see SPEEDS).
Args: <tag> [scale]"""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posing as P

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(N, '..', '..', '..', '..'))
argv = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if a != '--']
TAG = argv[0]
SCALE = float(argv[1]) if len(argv) > 1 else 190.0
bpy.ops.wm.open_mainfile(filepath=os.path.join(N, 'work', f'rig_{TAG}.blend'))
for o in list(bpy.data.objects):
    if o.name == 'rods':
        bpy.data.objects.remove(o, do_unlink=True)
rig = bpy.data.objects['Spider_Rig']; mesh = bpy.data.objects['Spider']
import abd_variant
abd_variant.apply(mesh, rig, os.environ.get('ABD', ''))   # big-abdomen variant: the floor fits see its abdomen
FPS = 24
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
LEGS = [f'{s}{i}' for s in 'LR' for i in range(1, 5)]
GROUP_A = ('L1', 'R2', 'L3', 'R4')
SIZE = 0.5

# ---------------------------------------------------------------- source
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, 'assets_source', 'worlds', 'mm6', 'models', 'mm6_spi1.glb'))
src = next(o for o in set(bpy.data.objects) - before if o.type == 'ARMATURE')
for o in set(bpy.data.objects) - before:
    if o.type == 'MESH':
        bpy.data.objects.remove(o, do_unlink=True)
SRC_ACTIONS = {}
for a in list(bpy.data.actions):
    SRC_ACTIONS[a.name] = a
    a.name = 'SRC_' + a.name      # our clips reuse the names
print('SRC actions', sorted(SRC_ACTIONS))
if src.animation_data is None:
    src.animation_data_create()


def set_action(obj, act):
    obj.animation_data.action = act
    if act is not None and len(getattr(act, 'slots', [])):
        obj.animation_data.action_slot = act.slots[0]


P.reset(rig)
for b in rig.pose.bones:
    b.rotation_mode = 'QUATERNION'
bpy.context.view_layer.update()
W = rig.matrix_world
REST_FOOT = {leg: (W @ rig.pose.bones[f'Tarsus_{leg}'].tail).copy() for leg in LEGS}
REST_ANKLE = {leg: (W @ rig.pose.bones[f'Tarsus_{leg}'].head).copy() for leg in LEGS}
REST_KNEE = {leg: (W @ rig.pose.bones[f'Tibia_{leg}'].head).copy() for leg in LEGS}
REST_HIP = {leg: (W @ rig.pose.bones[f'Femur_{leg}'].head).copy() for leg in LEGS}
REST_TARSUS = {leg: rig.pose.bones[f'Tarsus_{leg}'].matrix.to_quaternion() for leg in LEGS}
CHAIN = {leg: rig.pose.bones[f'Femur_{leg}'].length + rig.pose.bones[f'Tibia_{leg}'].length for leg in LEGS}
TARSUS_VEC = {leg: REST_FOOT[leg] - REST_ANKLE[leg] for leg in LEGS}
OUR_REST_ROT = {b.name: (W @ b.bone.matrix_local).to_quaternion() for b in rig.pose.bones}
# YAW env "3:5,4:15": the rear legs turned out about the hip's vertical (degrees, away from the body axis) in every
# clip, so their femurs clear the abdomen (Meshy laid them along its flanks; the gaits swung them through it). The
# transfer's rest rotations, the planted footholds, the IK rest ankle/knee and the gait footholds all turn with them.
YAW = {k: float(v) for k, v in (p.split(':') for p in os.environ.get('YAW', '3:5,4:15').split(',') if p)}
for leg in LEGS:
    deg = YAW.get(leg[1], 0.0)
    if not deg:
        continue
    rz = Quaternion(Z, math.radians(deg) * (-1 if leg[0] == 'L' else 1))
    hip = REST_HIP[leg]
    for table in (REST_FOOT, REST_ANKLE, REST_KNEE):
        table[leg] = hip + rz @ (table[leg] - hip)
    REST_TARSUS[leg] = rz @ REST_TARSUS[leg]
    for bone in ('Femur', 'Tibia', 'Tarsus'):
        OUR_REST_ROT[f'{bone}_{leg}'] = rz @ OUR_REST_ROT[f'{bone}_{leg}']
TARSUS_VEC = {leg: REST_FOOT[leg] - REST_ANKLE[leg] for leg in LEGS}
print('YAW', YAW, flush=True)
SW = src.matrix_world
SRC_REST_ROT = {b.name: (SW @ b.bone.matrix_local).to_quaternion() for b in src.pose.bones}
SRC_REST_HEAD = {b.name: SW @ b.bone.head_local for b in src.pose.bones}
SRC_REST_FOOT = {leg: SW @ src.pose.bones[f'Tarsus_{leg}'].bone.tail_local for leg in LEGS}
K_HIP = (W @ rig.pose.bones['Thorax'].head).z / SRC_REST_HEAD['Thorax'].z
K_FOOT = {leg: Vector((REST_FOOT[leg].x, REST_FOOT[leg].y, 0)).length /
          Vector((SRC_REST_FOOT[leg].x, SRC_REST_FOOT[leg].y, 0)).length for leg in LEGS}
ORDER = []


def walk(b):
    ORDER.append(b.name)
    for c in b.children:
        walk(c)


walk(rig.pose.bones['Thorax'])

# ---------------------------------------------------------------- mesh and floor
_dg = bpy.context.evaluated_depsgraph_get()
_names = [g.name for g in mesh.vertex_groups]
_dom = np.array([_names[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in mesh.data.vertices])


def mesh_co():
    ev = mesh.evaluated_get(_dg); me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); ev.to_mesh_clear()
    co = co.reshape(-1, 3)
    return co @ np.array(W.to_3x3()).T + np.array(W.translation)


REST_CO = mesh_co()
FLOOR_CLEAR = 0.002
TIP_Z = {leg: REST_FOOT[leg].z - REST_CO[_dom == f'Tarsus_{leg}', 2].min() + FLOOR_CLEAR for leg in LEGS}
BODY = np.isin(_dom, ('Thorax', 'Abdomen', 'Fang_L', 'Fang_R'))


def lift_root(dz):
    root = rig.pose.bones['Thorax']
    root.matrix = Matrix.Translation(Vector((0, 0, dz))) @ root.matrix
    bpy.context.view_layer.update()


def floor_fit(ground=False):
    low = float(mesh_co()[:, 2].min())
    if low < -0.003 or (ground and low > 0.002):
        lift_root(-low)


def ss(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def azimuth(v):
    return math.atan2(v.y, v.x)


def place_tip(leg, tip, curl=0.0):
    """IK the leg so the tarsus tip reaches `tip` (gait2_spi1.py): the tarsus turns about the vertical with the leg's
    azimuth and pitches its tip down by `curl` degrees; knee pole above and outside."""
    hip = W @ rig.pose.bones[f'Femur_{leg}'].head
    turn = Quaternion(Z, 0.0)
    rot = turn
    for _ in range(3):
        rot = turn
        if curl:
            side = Vector((tip.x - hip.x, tip.y - hip.y, 0)).normalized().cross(Z)
            rot = Quaternion(side, -math.radians(curl)) @ turn
        ankle = tip - rot @ TARSUS_VEC[leg]
        turn = Quaternion(Z, azimuth(ankle - hip) - azimuth(REST_ANKLE[leg] - REST_HIP[leg]))
    knee = REST_KNEE[leg]
    out = Vector((knee.x, knee.y, 0)).normalized()
    pole = hip + (knee - REST_HIP[leg]) + out * 0.3 * SIZE + Z * 0.7 * SIZE
    P.two_bone_ik(rig, f'Femur_{leg}', f'Tibia_{leg}', ankle, pole)
    tarsus = rig.pose.bones[f'Tarsus_{leg}']
    tarsus.matrix = Matrix.LocRotScale(tarsus.head.copy(), rot @ REST_TARSUS[leg], Vector((1, 1, 1)))
    bpy.context.view_layer.update()
    return ((W @ tarsus.tail) - tip).length


# ---------------------------------------------------------------- transfer
def src_frame_range(act):
    a, b = act.frame_range
    return float(a), float(b)


DEATH_DAMP = float(os.environ.get('DEATH_DAMP', '0.6'))


def transfer_pose(act, t, plant=True, amp=1.0, damp=0.0):
    """Pose our rig from the source clip at time t (seconds)."""
    f0, f1 = src_frame_range(act)
    fr = f0 + t * bpy.context.scene.render.fps / bpy.context.scene.render.fps_base
    fr = min(fr, f1)
    bpy.context.scene.frame_set(int(math.floor(fr)), subframe=fr - math.floor(fr))
    P.reset(rig)
    sb = src.pose.bones
    for name in ORDER:
        s = sb[name]
        q_src = (SW @ s.matrix).to_quaternion()
        d = q_src @ SRC_REST_ROT[name].inverted()
        if name == 'Thorax':
            d_body = d.copy()
        elif damp and name.split('_')[0] in ('Femur', 'Tibia', 'Tarsus'):
            if d_body.dot(d) < 0:
                d = -d
            d = d.slerp(d_body, damp)
        if amp != 1.0:
            if d.w < 0:
                d = -d
            ax, ang = d.to_axis_angle()
            d = Quaternion(ax, ang * amp)
        q = d @ OUR_REST_ROT[name]
        pb = rig.pose.bones[name]
        if name == 'Thorax':
            head = (W @ pb.bone.head_local) + ((SW @ s.head) - SRC_REST_HEAD[name]) * K_HIP * amp
        else:
            head = W @ pb.head
        pb.matrix = W.inverted() @ Matrix.LocRotScale(head, q, Vector((1, 1, 1)))
        bpy.context.view_layer.update()
    if not plant:
        return
    for leg in LEGS:
        sfoot = SW @ sb[f'Tarsus_{leg}'].tail
        dz = sfoot.z - SRC_REST_FOOT[leg].z
        w = 1.0 - ss((dz - 0.01) / 0.04)
        if w <= 1e-3:
            continue
        names = [f'Femur_{leg}', f'Tibia_{leg}', f'Tarsus_{leg}']
        fk = {n: rig.pose.bones[n].rotation_quaternion.copy() for n in names}
        dh = sfoot - SRC_REST_FOOT[leg]
        tip = REST_FOOT[leg] + Vector((dh.x * K_FOOT[leg], dh.y * K_FOOT[leg], 0)) \
            + Vector((0, 0, TIP_Z[leg] - REST_FOOT[leg].z + max(0.0, dz) * K_HIP))
        place_tip(leg, tip)
        for n in names:
            ik = rig.pose.bones[n].rotation_quaternion.copy()
            rig.pose.bones[n].rotation_quaternion = fk[n].slerp(ik, w)
        bpy.context.view_layer.update()


# ---------------------------------------------------------------- keying
def key_action(name, n, fn, fps=FPS, loop=False):
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    poses, lows = [], []
    for f in range(n + 1):
        fn((f % n) / fps if loop else f / fps, f)
        co = mesh_co(); lows.append(float(co[:, 2].min()))
        poses.append({b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in rig.pose.bones})
    act = bpy.data.actions.new(name); act.use_fake_user = True
    if rig.animation_data is None:
        rig.animation_data_create()
    set_action(rig, act)
    prev = {}
    for f, pose in enumerate(poses):
        for b in rig.pose.bones:
            q, loc = pose[b.name]
            if b.name in prev and prev[b.name].dot(q) < 0:
                q = -q
            prev[b.name] = q
            b.rotation_quaternion = q; b.location = loc
            b.keyframe_insert('rotation_quaternion', frame=f)
            b.keyframe_insert('location', frame=f)
    act.use_frame_range = True; act.frame_start, act.frame_end = 0, n
    set_action(rig, None)
    return min(lows), max(lows)


FOLD = float(os.environ.get('FOLD', '65'))       # corpse: femurs folded toward the belly (deg)
FOLD_T = float(os.environ.get('FOLD_T', '30'))   # and the tibias


SWING_OUT = float(os.environ.get('SWING_OUT', '0.05'))
LIFT4 = float(os.environ.get('LIFT4', '1.0'))
DEAD_REAR_FWD = float(os.environ.get('DEAD_REAR_FWD', '25'))
DEAD_SPREAD = float(os.environ.get('DEAD_SPREAD', '0'))


def corpse_fold(w):
    """Our legs are much longer than the MM6 spider's: its curled corpse pose leaves our femurs and knees under the
    back, propping the body 17 cm up. Fold every femur and tibia toward the belly (the thorax's rest down, wherever
    the body has rolled) by weight w, so the corpse lies on its back with the legs curled over it."""
    if w <= 1e-3:
        return
    th = rig.pose.bones['Thorax']
    belly = -((W @ th.matrix).to_3x3() @ (th.bone.matrix_local.to_3x3().inverted() @ Z)).normalized()
    fwd = ((W @ th.matrix).to_3x3() @ (th.bone.matrix_local.to_3x3().inverted() @ -Y)).normalized()
    for leg in LEGS:
        femur = rig.pose.bones[f'Femur_{leg}']
        d = ((W @ femur.tail) - (W @ femur.head)).normalized()
        # rear femurs forward, away from the abdomen; DEAD_SPREAD fans legs 1/4 out from 2/3 (deg)
        turn = {'3': DEAD_REAR_FWD * 0.6, '4': DEAD_REAR_FWD}.get(leg[1], 0.0) \
            + {'1': DEAD_SPREAD, '2': DEAD_SPREAD * 0.3, '3': -DEAD_SPREAD * 0.3, '4': -DEAD_SPREAD}[leg[1]]
        axis = d.cross(fwd)
        if turn and axis.length > 1e-4:
            P.rotate_world(rig, femur.name, axis, turn * w)
        for bone, deg in ((f'Femur_{leg}', FOLD), (f'Tibia_{leg}', FOLD_T)):
            b = rig.pose.bones[bone]
            d = ((W @ b.tail) - (W @ b.head)).normalized()
            axis = d.cross(belly)
            if axis.length < 1e-4:
                continue
            P.rotate_world(rig, bone, axis, deg * w)


INFO = {}
AMP = {'Attack': float(os.environ.get('ATTACK_AMP', '1.15'))}   # MM9 non-biped motion ratio >= 0.9 (H = our wider leg span)
TRANSFER = {  # our clip: (source clip, seconds, floor mode)
    'Standing': ('Standing', 2.0, 'lift'),
    'Fidget': ('Fidget', 0.75, 'lift'),
    'Attack': ('Attack', 0.75, 'lift'),
    'Hit': ('Hit', 0.75, 'lift'),
    'Death': ('Death', 1.0, 'death'),
}
for name, (sname, sec, mode) in TRANSFER.items():
    act = SRC_ACTIONS[sname]
    set_action(src, act)
    n = int(round(sec * FPS))

    def fn(t, f, act=act, mode=mode, sec=sec):
        transfer_pose(act, t, plant=(mode != "death" or t < 0.3 * sec), amp=AMP.get(name, 1.0),
                      damp=DEATH_DAMP * ss(t / (0.3 * sec)) if mode == "death" else 0.0)
        if mode == "death":
            corpse_fold(ss((t / sec - 0.5) / 0.35))
        floor_fit(ground=(mode == 'death' and t >= 0.85 * sec))
    lo, hi = key_action(name, n, fn, loop=(name == 'Standing'))
    INFO[name] = {'seconds': sec, 'source': sname, 'lowest': [round(lo, 4), round(hi, 4)]}
    print('CLIP', name, INFO[name], flush=True)
set_action(src, SRC_ACTIONS['Death'])
lo, hi = key_action('Dead', 1, lambda t, f: (transfer_pose(SRC_ACTIONS['Death'], 1.0, plant=False, damp=DEATH_DAMP), corpse_fold(1.0),
                                            floor_fit(True)))
INFO['Dead'] = {'seconds': 1 / FPS, 'lowest': [lo, hi]}

# ---------------------------------------------------------------- gait
# Rise of Baa Spd: Dread 300, Wolf 280, Widow 260 (wander); chase 2x; MAW chase (Spd/2 + 300) x 2. Model units/s
# = game units / SCALE; authored for the middle tier so all three play inside the gait window (0.75-1.5).
SPEEDS = {'Walk2': 280.0 / SCALE, 'Run2': 560.0 / SCALE, 'Sprint': 880.0 / SCALE}
GAIT = {
    'Walk2': dict(stride=0.62, duty=0.55, lift=0.09, base=0.0, bob=0.008, yaw=2.0, roll=1.5, pitch=0.0, lead=0.03,
                  abdomen=3.0),
    'Run2': dict(stride=0.86, duty=0.45, lift=0.12, base=-0.04, bob=0.012, yaw=2.5, roll=2.0, pitch=-3.0, lead=0.02,
                 abdomen=5.0),
    'Sprint': dict(stride=1.10, duty=0.40, lift=0.14, base=-0.06, bob=0.015, yaw=2.5, roll=2.0, pitch=-4.0, lead=0.02,
                   abdomen=6.0),
}
GFPS = 60
REACH, FOLD = 0.96, 0.08
MIN_RATIO = {leg: abs(rig.pose.bones[f'Femur_{leg}'].length - rig.pose.bones[f'Tibia_{leg}'].length) / CHAIN[leg] + FOLD
             for leg in LEGS}


# SPREAD env (m): middle footholds pushed apart along the body (legs 2 forward, legs 3 back) so adjacent legs in
# opposite phase do not cross
SPREAD = {"2": -float(os.environ.get("SPREAD", "0.04")), "3": float(os.environ.get("SPREAD", "0.04"))}


def plan(leg, sweep, lift):
    hip = REST_HIP[leg] + Vector((0, 0, lift))
    foot = REST_FOOT[leg]
    best = None
    for r in np.linspace(0.86, 1.05, 20):
        for dy in np.linspace(-0.6, 0.6, 61) * SIZE:
            cx, cy = hip.x + (foot.x - hip.x) * r, hip.y + (foot.y - hip.y) * r + dy
            ratios = []
            for k in np.linspace(-0.5, 0.5, 11):
                tip = Vector((cx, cy + k * sweep, TIP_Z[leg]))
                ratios.append(((tip - TARSUS_VEC[leg]) - hip).length / CHAIN[leg])
            cost = 100 * max(0.0, max(ratios) - REACH) + 100 * max(0.0, MIN_RATIO[leg] - min(ratios)) \
                + abs(r - 1) + abs(dy - SPREAD.get(leg[1], 0.0)) / SIZE
            if best is None or cost < best[0]:
                best = (cost, cx, cy, min(ratios), max(ratios), r, dy)
    return best


def body(lift=0.0, pitch=0.0, roll=0.0, yaw=0.0, abdomen=0.0):
    lift_root(lift)
    if roll:
        P.rotate_world(rig, 'Thorax', Y, roll)
    if pitch:
        P.rotate_world(rig, 'Thorax', X, -pitch)
    if yaw:
        P.rotate_world(rig, 'Thorax', Z, yaw)
    if abdomen:
        P.rotate_world(rig, 'Abdomen', X, abdomen)


MISSES = {}
CURL = float(os.environ.get('CURL', '-12'))   # swing tarsus pitch (deg; negative = the tip flicks out, the ankle comes in)


def gait(p, c, centres, stride):
    P.reset(rig)
    body(lift=c['base'] + c['bob'] * math.cos(4 * math.pi * p) - c['bob'], pitch=c['pitch'],
         roll=c['roll'] * math.sin(2 * math.pi * p), yaw=c['yaw'] * math.sin(2 * math.pi * p),
         abdomen=c['abdomen'] * (0.5 + 0.5 * math.sin(4 * math.pi * p + 0.6)))
    miss = 0.0
    for leg in LEGS:
        s = stride * c['duty']
        q = (p + (0.0 if leg in GROUP_A else 0.5) + c['lead'] * (int(leg[1]) - 1)) % 1.0
        cx, cy = centres[leg]
        if q < c['duty']:
            y = cy - s / 2 + s * (q / c['duty']); z = 0.0; curl = 0.0
        else:
            u = (q - c['duty']) / (1 - c['duty'])
            y = cy + s / 2 - s * ss(u); z = c['lift'] * math.sin(math.pi * u) ** 0.8; curl = CURL * math.sin(math.pi * u)
            if leg[1] == '4':
                z *= LIFT4   # rear legs swing low under a big abdomen
        x_out = 0.0
        if q >= c['duty'] and leg[1] in '34':
            x_out = SWING_OUT * (1.0 if leg[1] == '4' else 0.5) * math.sin(math.pi * u) * (1 if leg[0] == 'L' else -1)
        m = place_tip(leg, Vector((cx + x_out, y, TIP_Z[leg] + z)), curl)
        if m > 0.005:
            key = (leg, 'stance' if q < c['duty'] else 'swing')
            MISSES[key] = max(MISSES.get(key, 0.0), round(m * 1000, 1))
        miss = max(miss, m)
    return miss


for name, c in GAIT.items():
    stride = c["stride"] * float(os.environ.get("STRIDE_" + name.upper(), os.environ.get("STRIDE", "0.6" if name == "Sprint" else "0.7")))  # cadence (legs crossing)
    T = stride / SPEEDS[name]
    frames = max(8, int(round(T * GFPS)))
    T = frames / GFPS
    centres = {}
    for leg in LEGS:
        cost, cx, cy, lo_, hi_, r, dy = plan(leg, stride * c['duty'], c['base'])
        centres[leg] = (cx, cy)
        print(f'PLAN {name} {leg}: r {r:.2f} dy {dy:+.3f} hip-ankle {lo_:.2f}-{hi_:.2f} of chain', flush=True)
    MISSES.clear()
    MISS = [0.0]

    def fn(t, f, c=c, centres=centres, stride=stride, frames=frames):
        MISS[0] = max(MISS[0], gait((f % frames) / frames, c, centres, stride))
    lo, hi = key_action(name, frames, fn, fps=GFPS, loop=True)
    INFO[name] = {'seconds': round(T, 4), 'frames_60': frames, 'stride': stride, 'speed': round(stride / T, 3),
                  'target_speed': round(SPEEDS[name], 3), 'lowest': [round(lo, 4), round(hi, 4)],
                  'tip_miss_mm': round(MISS[0] * 1000, 1)}
    print('CLIP', name, INFO[name], flush=True)
    print('MISSES', name, MISSES, flush=True)

json.dump(INFO, open(os.path.join(N, 'work', f'anim_{TAG}.json'), 'w'), indent=1)
for o in list(bpy.data.objects):
    if o not in (rig, mesh):
        bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions):
    if a.name not in INFO or a.name.startswith('SRC_'):
        bpy.data.actions.remove(a)
P.reset(rig)
set_action(rig, bpy.data.actions['Standing'])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(N, 'work', f'anim_{TAG}.blend'))
print('SAVED', f'anim_{TAG}.blend', sorted(INFO))
