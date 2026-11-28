"""Procedural layers on the retargeted clips -> out blend:
- ease: one-shot clips blend from and back to Standing frame 0 over 'ease' frames (Death only in).
- wings: a ground fold (arm swept back/down, finger fan closed by 'fan') weighted by 'fold' (1 = folded, 0 = open),
  opened inside 'open_window' (fraction of the clip, smooth), plus a flap (arm elevation sine, 'beats' whole beats
  per clip so loops close; outer finger segments lag 0.6 rad); 'limp' (death) drops the wings as the body falls.
- tail: lateral + small vertical travelling wave, 'tail_cycles' per clip, amplitude growing to the tip.
- floor: 'frame' = lowest foot vertex on the floor every frame; 'clip' = one offset so the clip's lowest foot frame
  touches (keeps airborne phases); 'body' = lowest vertex of the whole body on the floor every frame (death).
- Dead: the last Death frame held (2 keys).  Args: -- <in blend> <out blend>"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix, Vector, Quaternion
a = sys.argv[sys.argv.index('--') + 1:]
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = json.load(open(os.path.join(P, 'scripts', 'layers.json')))
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
sc = bpy.context.scene; rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
pbs = rig.pose.bones
for pb in pbs: pb.rotation_mode = 'QUATERNION'
B0 = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}
def local(n, Rd):           # armature-space rotation about the bone head -> local basis rotation
    return (B0[n].inverted() @ Rd @ B0[n]).to_quaternion()
def fcurves(act):
    if hasattr(act, 'fcurves') and len(act.fcurves): return act.fcurves
    return act.layers[0].strips[0].channelbags[0].fcurves
def set_act(act):
    rig.animation_data.action = act
    if getattr(act, 'slots', None) is not None and len(act.slots): rig.animation_data.action_slot = act.slots[0]
def sample(act, f):
    """pose (bone -> (quat, loc)) of an action at frame f"""
    set_act(act); sc.frame_set(int(f), subframe=f - int(f))
    return {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy()) for pb in pbs}
FOLD = L['fold']
WING = {s: sorted([b.name for b in rig.data.bones if b.name.startswith(f'Wing_{s}_F') and b.name.endswith('a')]) for s in 'LR'}
dir_ = lambda n: (rig.data.bones[n].tail_local - rig.data.bones[n].head_local).normalized()
TAIL = sorted(b.name for b in rig.data.bones if b.name.startswith('Tail'))
foot = np.zeros(len(me.vertices), bool); core = np.zeros(len(me.vertices), bool)
for v in me.vertices:
    g = max(v.groups, key=lambda g: g.weight); nm = body.vertex_groups[g.group].name
    foot[v.index] = ('Foot' in nm or 'Toe0' in nm); core[v.index] = not (nm.startswith('Tail') or nm.startswith('Wing'))
def zmin(mask=None):
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); m = ev.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); ev.to_mesh_clear(); c = c.reshape(-1, 3)
    return float(c[mask, 2].min() if mask is not None else c[:, 2].min())
smooth = lambda x: x * x * (3 - 2 * x)
stand = bpy.data.actions['Standing']; st0 = sample(stand, 0)
for name, cfg in L['clips'].items():
    act = bpy.data.actions[name]; f0, f1 = (int(x) for x in act.frame_range); n = f1 - f0
    frames = list(range(f0, f1 + 1))
    leap = cfg.get('leap')
    flight_height = {}
    if leap:
        # Match the source jump to takeoff and landing on this rig's actual soles. Keep the anticipation and recovery
        # around the airborne interval while timing the reach to the creature's melee action.
        source_floor = []
        for f in frames:
            set_act(act)
            sc.frame_set(f)
            source_floor.append(zmin(foot))
        apex = int(np.argmax(source_floor))
        threshold = min(source_floor) + 0.12 * (source_floor[apex] - min(source_floor))
        takeoff = max((i for i in range(apex) if source_floor[i] <= threshold), default=0)
        landing = next((i for i in range(apex + 1, len(frames)) if source_floor[i] <= threshold), len(frames) - 1)
        takeoff, landing = frames[takeoff], frames[landing]
        source_markers = [max(f0, takeoff - 12), takeoff, landing, min(f1, landing + 14)]
        jump_start, jump_end = leap['jump']
        n = leap['frames']
        f0, f1 = 0, n
        frames = list(range(n + 1))
        poses = {}
        for f in frames:
            sf = float(np.interp(f, [0, jump_start, jump_end, n], source_markers))
            pose = sample(act, sf)
            u = max(0.0, min(1.0, (f - jump_start) / (jump_end - jump_start)))
            flight_height[f] = leap['height'] * math.sin(math.pi * u)**1.5
            # Both feet clear the ground. Drive forward under the claws at impact; the second wingbeat pulls
            # the body back before the talons land, keeping its feet planted through anticipation and recovery.
            reach = smooth(u / 0.62) if u < 0.62 else smooth((1.0 - u) / 0.38)
            q, loc = pose['B_Pelvis']
            side = pbs['B_L_UpperArm'].head - pbs['B_R_UpperArm'].head
            heading = math.atan2(side.y, side.x)
            yaw_limit = math.radians(14)
            yaw_fix = max(-yaw_limit, min(yaw_limit, heading)) - heading
            q = local('B_Pelvis', Matrix.Rotation(yaw_fix, 3, 'Z')) @ q
            loc += B0['B_Pelvis'].inverted() @ Vector((0, -leap['reach'] * reach, 0))
            pose['B_Pelvis'] = (q, loc)
            poses[f] = pose
        act.use_frame_range = True
        act.frame_start, act.frame_end = f0, f1
        print('LEAP source markers', source_markers, 'airborne', jump_start, jump_end, 'frames', n)
    else:
        poses = {f: sample(act, f) for f in frames}
    # ease from/to Standing frame 0
    ei, eo = cfg.get('ease', cfg.get('ease_in', 0)), cfg.get('ease', 0)
    for f in frames:
        w = 1.0
        if ei and f - f0 < ei: w = smooth((f - f0) / ei)
        if eo and f1 - f < eo: w = min(w, smooth((f1 - f) / eo))
        if w < 1:
            for bn, (q, l) in poses[f].items():
                q0, l0 = st0[bn]; poses[f][bn] = (q0.slerp(q, w), l0.lerp(l, w))
    # wings and tail
    for f in frames:
        t = (f - f0) / max(n, 1)
        fold = cfg['fold']
        if 'open_window' in cfg:
            a0, a1 = cfg['open_window']; e = 0.12
            op = smooth(min(1, max(0, (t - a0) / e))) * smooth(min(1, max(0, (a1 - t) / e)))
            fold = 1.0 - (1.0 - fold) * op
        flap = math.radians(cfg['flap_deg']) * math.sin(2 * math.pi * cfg['beats'] * t)
        if 'open_window' in cfg: flap *= 0.35 + 0.65 * (1 - (fold - cfg['fold']) / max(1e-6, 1 - cfg['fold']))
        limp = smooth(min(1, max(0, (t - 0.25) / 0.45))) if cfg.get('limp') else 0
        for s, sg in (('L', 1), ('R', -1)):
            back = math.radians(FOLD['back_deg']) * fold; down = math.radians(FOLD['down_deg']) * fold + math.radians(35) * limp
            Rd = Matrix.Rotation(sg * back, 3, 'Z') @ Matrix.Rotation(sg * (down - flap * (1 - limp)), 3, 'Y')
            poses[f][f'Wing_{s}_Arm'] = (local(f'Wing_{s}_Arm', Rd), Vector())
            d0 = dir_(WING[s][0])
            lag = math.radians(cfg['flap_deg']) * 0.35 * math.sin(2 * math.pi * cfg['beats'] * t - 0.6) * (1 - limp)
            for fa in WING[s]:
                di = dir_(fa); ang = di.angle(d0); ax = di.cross(d0)
                Rf = Matrix.Rotation(ang * FOLD['fan'] * fold, 3, ax.normalized()) if ax.length > 1e-6 else Matrix.Identity(3)
                poses[f][fa] = (local(fa, Rf), Vector())
                fb = fa[:-1] + 'b'
                poses[f][fb] = (local(fb, Matrix.Rotation(sg * lag, 3, 'Y')), Vector())
        for i, tb in enumerate(TAIL):
            k = (i + 1) / len(TAIL)
            ph = 2 * math.pi * cfg['tail_cycles'] * t - 0.55 * i
            Rd = Matrix.Rotation(math.radians(cfg['tail_deg']) * (0.4 + 0.6 * k) * math.sin(ph), 3, 'Z') @ \
                 Matrix.Rotation(math.radians(cfg['tail_deg']) * 0.3 * math.sin(ph * 0.5 + 1.0), 3, 'X')
            poses[f][tb] = (local(tb, Rd), Vector())
    # write keys
    for fc in list(fcurves(act)): fcurves(act).remove(fc)
    set_act(act)
    for f in frames:
        for bn, (q, l) in poses[f].items():
            pbs[bn].rotation_quaternion = q; pbs[bn].keyframe_insert('rotation_quaternion', frame=f)
            if bn == 'B_Pelvis': pbs[bn].location = l; pbs[bn].keyframe_insert('location', frame=f)
    # floor (pelvis z): armature space == world here (rig at identity)
    mode = cfg['floor']; zs = []
    for f in frames:
        sc.frame_set(f); zs.append(zmin(core if mode == 'body' else foot))
    zs = np.array(zs)
    corr = -zs if mode in ('frame', 'body') else np.full(len(zs), -zs.min())
    if leap:
        corr = np.array([flight_height[f] for f in frames]) - zs
    pel = rig.data.bones['B_Pelvis']
    for f, c in zip(frames, corr):
        sc.frame_set(f); pb = pbs['B_Pelvis']
        # a world +z offset expressed in the pelvis bone's local translation space
        dl = B0['B_Pelvis'].inverted() @ Vector((0, 0, c))
        pb.location = pb.location + dl; pb.keyframe_insert('location', frame=f)
    # head level: pitch the head's forward direction part-way back to its rest pitch (neck and head share it)
    if name != 'Death':
        hb = rig.data.bones['B_Head']; d0 = (hb.tail_local - hb.head_local).normalized(); p0 = math.asin(d0.z)
        for f in frames:
            sc.frame_set(f); bpy.context.view_layer.update()
            for bn in ('B_Neck', 'B_Head'):
                ph = pbs['B_Head']; d = (ph.tail - ph.head).normalized()
                dp = (p0 - math.asin(max(-1, min(1, d.z)))) * L['head_level'] * 0.5
                ax = d.cross(Vector((0, 0, 1)))
                if ax.length < 1e-6: continue
                pb = pbs[bn]; h = pb.head.copy(); T = Matrix.Translation(h)
                pb.matrix = T @ Matrix.Rotation(dp, 4, ax.normalized()) @ T.inverted() @ pb.matrix
                pb.keyframe_insert('rotation_quaternion', frame=f); bpy.context.view_layer.update()
    # tail above the floor: pitch each tail bone (root first) so its end clears 2 cm + the tail radius there
    lifted = 0
    for f in frames:
        sc.frame_set(f)
        for i, tb in enumerate(TAIL):
            pb = pbs[tb]; bpy.context.view_layer.update()
            h, t_ = pb.head, pb.tail; tgt = 0.02 + 0.04 * (1 - i / len(TAIL)) + 0.012 * i / len(TAIL)
            if t_.z < tgt:
                d = (t_ - h); Ln = d.length; dn = d.normalized()
                want = math.asin(max(-1, min(1, (tgt - h.z) / Ln)))
                ang = want - math.asin(max(-1, min(1, dn.z)))
                ax = dn.cross(Vector((0, 0, 1)))
                if ax.length < 1e-6: continue
                Rw = Matrix.Rotation(ang, 4, ax.normalized())
                M = pb.matrix.copy(); T = Matrix.Translation(h)
                pb.matrix = T @ Rw @ T.inverted() @ M
                pb.keyframe_insert('rotation_quaternion', frame=f); lifted += 1
    print(f'LAYERS {name} tail lifts {lifted}')
    print(f'LAYERS {name}: {n + 1} frames, floor {mode} correction cm {100 * corr.min():.1f}..{100 * corr.max():.1f}')
# Dead: last Death frame held
d = bpy.data.actions['Death']; f1 = int(d.frame_range[1]); last = sample(d, f1)
if 'Dead' in bpy.data.actions: bpy.data.actions.remove(bpy.data.actions['Dead'])
dead = bpy.data.actions.new('Dead'); dead.use_fake_user = True; set_act(dead)
for f in (0, 10):
    for bn, (q, l) in last.items():
        pbs[bn].rotation_quaternion = q; pbs[bn].keyframe_insert('rotation_quaternion', frame=f)
        if bn == 'B_Pelvis': pbs[bn].location = l; pbs[bn].keyframe_insert('location', frame=f)
dead.use_frame_range = True; dead.frame_start, dead.frame_end = 0, 10
rig.animation_data.action = None
for pb in pbs: pb.matrix_basis = Matrix()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1]))
