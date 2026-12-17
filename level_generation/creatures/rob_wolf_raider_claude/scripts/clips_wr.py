"""Wolf raider clips from the MM9 wolf clips (clips_mm9.py, as mm9_wolf_claude/scripts/build_export.py), the ground
rule on the wolf, numbers and review renders.

Args: <rig blend> <out anim blend> <report json> <check glb>

1. The MM9 actions are appended read-only from mm9_wolf_claude/work/mm9_wolf_rig.blend and turned into the role
   clips Standing, Walking, Running (cross-faded loop), Fidget, AttackMelee, Hit, Death (clips_mm9.py unchanged);
   Dead = Death's last pose held one second. 30 fps, the MM9 timing kept (bite at 0.414 s).
2. Ground rule (claude_shared/floor/README.md, the operations of mm9_wolf's build_runtime.sh) on the WOLF only (the
   rider is left out of every lowest point; its fall is the next stage's job):
   - tail first: where tail vertices go under the floor, the tail chain bends up from its top (Bone34), the smallest
     angle up to 35 degrees per joint, then the next joint down (floor_fix.py --lift-joints, tail joints only);
   - Standing, Walking, Fidget: the lowest wolf point on the floor at every key (--ground-loop);
   - Running, AttackMelee, Hit: raised where under the floor (--raise);
   - Dead on the floor, Death raised where under it and settling toward the corpse (--ground-death).
   Offsets go on the root bone ('Scene Root') location keys.
3. Numbers per clip: lowest wolf point (and the part it belongs to), lowest rider point, the rider against the
   wolf's back (penetration and gap of the trouser vertices that touch it at bind), the tack against the body, the
   paw strides of Walking and Running (gait_measure.py's rule on the paw joints).
4. Saves the anim blend (actions, rest pose), exports a check GLB (no materials) and renders review/clips_v1/ (side
   view, 4 frames per clip) and review/rider_v1/ (Walking and Running, both sides, 4 frames).
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clips_mm9 as C  # noqa: E402
import wr_common as W  # noqa: E402

RIG, OUT, REP, GLB = W.args()[:4]
TOL = 0.001
TAIL = ['Bone34', 'Bone21', 'Bone22', 'Bone23', 'Bone24']
PAWS = ['Bone19', 'Bone05', 'Bone09', 'Bone42']
LOWER_LEG = {'Bone13', 'Bone19', 'Bone18', 'Bone05', 'Bone03', 'Bone09', 'Bone08', 'Bone42',
             'Bone12', 'Bone17', 'Bone02', 'Bone07'}
GROUND_LOOP = ['Standing', 'Walking', 'Fidget']
RAISE = ['Running', 'AttackMelee', 'Hit']
ORDER = ['Standing', 'Walking', 'Running', 'Fidget', 'AttackMelee', 'Hit', 'Death', 'Dead']

bpy.ops.wm.open_mainfile(filepath=RIG)
sc = bpy.context.scene
rig = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
fps_import = sc.render.fps / sc.render.fps_base
with bpy.data.libraries.load(W.MM9_RIG, link=False) as (s_data, d_data):
    d_data.actions = list(s_data.actions)
originals = list(bpy.data.actions)
roles = {k: v for k, v in C.WOLF.items() if k != 'AttackRanged'}
rig.animation_data_create()
report = C.build_role_clips(rig, fps_import, roles)
report.pop('_recs')
for a in originals:
    bpy.data.actions.remove(a)
sc.render.fps = C.FPS
sc.render.fps_base = 1


def assign(act):
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and rig.animation_data.action_slot is None and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]


act = bpy.data.actions['Death']
assign(act)
sc.frame_set(int(round(act.frame_range[1])))
end = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy()) for pb in rig.pose.bones}
dead = bpy.data.actions.new('Dead')
dead.use_fake_user = True
assign(dead)
for f in (0, C.FPS):
    for pb in rig.pose.bones:
        q, l, s_ = end[pb.name]
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion, pb.location, pb.scale = q, l, s_
        pb.keyframe_insert('rotation_quaternion', frame=f)
        pb.keyframe_insert('location', frame=f)
        pb.keyframe_insert('scale', frame=f)
report['clips']['Dead'] = {'sources': ['Death last pose'], 'duration': 1.0, 'frames': C.FPS}
for a in bpy.data.actions:
    if report['clips'].get(a.name, {}).get('loop'):
        report['clips'][a.name]['seam_after_deg'] = round(C.seam_after(rig, a, C.FPS), 3)
report['bite_seconds'] = 0.414

# ------------------------------------------------------------------ mesh, weights, masks
me = body.data
n = len(me.vertices)


def attr(name):
    a = np.zeros(n, np.int32)
    me.attributes[name].data.foreach_get('value', a)
    return a


group, piece = attr('group'), attr('piece')
rest = np.array([tuple(v.co) for v in me.vertices])
bones = [b.name for b in rig.data.bones]
bidx = {b: i for i, b in enumerate(bones)}
vgn = [g.name for g in body.vertex_groups]
Wb = np.zeros((n, len(bones)))
for v in me.vertices:
    for g in v.groups:
        if vgn[g.group] in bidx:
            Wb[v.index, bidx[vgn[g.group]]] = g.weight
dom = np.array(bones)[Wb.argmax(1)]
wolf = group <= 2
rider = group == 3
tail_v = wolf & np.isin(dom, TAIL)
trousers = rider & (piece == 0)
body_faces = [list(p.vertices) for p in me.polygons if all(group[i] == 0 for i in p.vertices)]
blanket = (group == 2)


def skin_mats():
    """Per bone the armature-space skinning matrix of the current pose."""
    return np.array([np.array(pb.matrix) @ np.array(pb.bone.matrix_local.inverted()) for pb in rig.pose.bones]), \
        [pb.name for pb in rig.pose.bones]


def skin(S, names, rows=None):
    rows = np.arange(n) if rows is None else rows
    Ph = np.hstack([rest[rows], np.ones((len(rows), 1))])
    out = np.zeros((len(rows), 3))
    for k, name in enumerate(names):
        w = Wb[rows, bidx[name]]
        if not w.any():
            continue
        out += w[:, None] * (Ph @ S[k].T)[:, :3]
    return out


def posed():
    S, names = skin_mats()
    return skin(S, names)


def evaluated():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    m = ev.to_mesh()
    a = np.empty(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get('co', a)
    ev.to_mesh_clear()
    return a.reshape(-1, 3).astype(float)


def frames_of(act):
    f0, f1 = act.frame_range
    return list(range(int(round(f0)), int(round(f1)) + 1))


def fc_find(act, bone, prop, index):
    path = f'pose.bones["{bone}"].{prop}'
    for fc in C.fcurves(act):
        if fc.data_path == path and fc.array_index == index:
            return fc
    return None


# sanity: numpy skinning == Blender's evaluated mesh
assign(bpy.data.actions['Walking'])
sc.frame_set(7)
chk = float(np.abs(posed() - evaluated()).max())
report['skin_check_max_diff'] = chk
print('SKINCHECK', chk)

# ------------------------------------------------------------------ ground rule
root = next(pb for pb in rig.pose.bones if pb.parent is None)
R_root = np.array(root.bone.matrix_local.to_3x3())
UP_LOCAL = np.linalg.solve(R_root, np.array([0.0, 0.0, 1.0]))


def ensure_root_keys(act):
    """Location keys on the root at every frame of act (the root keeps its rest location where unkeyed)."""
    assign(act)
    fcs = [fc_find(act, root.name, 'location', i) for i in range(3)]
    for f in frames_of(act):
        if all(fcs) and all(any(abs(kp.co[0] - f) < 1e-6 for kp in fc.keyframe_points) for fc in fcs):
            continue
        sc.frame_set(f)
        if not all(fcs):
            root.location = (0.0, 0.0, 0.0)
        root.keyframe_insert('location', frame=f)
    for i in range(3):
        for kp in fc_find(act, root.name, 'location', i).keyframe_points:
            kp.interpolation = 'LINEAR'


def shift_root(act, offsets):
    """offsets: {frame: model units up}"""
    ensure_root_keys(act)
    for i in range(3):
        fc = fc_find(act, root.name, 'location', i)
        for kp in fc.keyframe_points:
            f = int(round(kp.co[0]))
            if f in offsets:
                d = float(offsets[f] * UP_LOCAL[i])
                kp.co[1] += d
                kp.handle_left[1] += d
                kp.handle_right[1] += d
        fc.update()


def lowest_series(act, mask):
    assign(act)
    out = {}
    for f in frames_of(act):
        sc.frame_set(f)
        P = posed()
        out[f] = float(P[mask, 2].min())
    return out


def rot_about(axis, angle, head):
    R = Matrix.Rotation(angle, 4, Vector(axis).normalized())
    return Matrix.Translation(Vector(head)) @ R @ Matrix.Translation(-Vector(head))


def lift_tail(act):
    """floor_fix.py --lift-joints with --lift-only on the tail chain, in Blender: per key, the tail vertices under the
    floor bend the chain from its top joint by the smallest angle (<= 35 deg) about the axis (centroid - head) x up;
    what is still under moves the bend one joint down."""
    assign(act)
    bent = {}
    limit = math.radians(35)
    for f in frames_of(act):
        sc.frame_set(f)
        for level in range(5):
            S, names = skin_mats()
            P = skin(S, names)
            below = np.nonzero(tail_v & (P[:, 2] < -TOL))[0]
            if not len(below):
                break
            # the strip: from Bone34 down to the deepest dominant tail joint among the vertices under the floor
            deepest = max(TAIL.index(d) for d in dom[below])
            chain = TAIL[:deepest + 1]
            joint = chain[min(level, len(chain) - 1)]
            pb = rig.pose.bones[joint]
            head = np.array(rig.matrix_world @ pb.head)
            cen = P[below].mean(0)
            axis = np.cross(cen - head, np.array([0, 0, 1.0]))
            if np.linalg.norm(axis) < 1e-9:
                break
            M0 = pb.matrix.copy()
            sub = [k for k, nm in enumerate(names) if nm == joint or pb in rig.pose.bones[nm].parent_recursive]

            def low_at(angle):
                Rm = np.array(rot_about(axis, angle, head))
                S2 = S.copy()
                for k in sub:
                    S2[k] = Rm @ S[k]
                return skin(S2, names, below)[:, 2].min()

            if low_at(limit) >= -TOL * 0.5:
                lo, hi = 0.0, limit
                for _ in range(24):
                    mid = 0.5 * (lo + hi)
                    lo, hi = (lo, mid) if low_at(mid) >= -TOL * 0.5 else (mid, hi)
                angle = hi
            else:
                angle = limit
            pb.matrix = rot_about(axis, angle, head) @ M0
            bpy.context.view_layer.update()
            q = pb.rotation_quaternion.copy()
            fcq = [fc_find(act, joint, 'rotation_quaternion', i) for i in range(4)]
            if all(fcq):
                prev = Vector([fc.evaluate(f) for fc in fcq])
                if prev.dot(Vector(q)) < 0:
                    q.negate()
            pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=f)
            for fc in fcq if all(fcq) else []:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
            sc.frame_set(f)   # re-evaluate the frame from the keys (the new key included)
            bent.setdefault(joint, []).append(round(math.degrees(angle), 1))
    for fc in C.fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    return {j: {'keys': len(v), 'max_deg': max(v)} for j, v in bent.items()}


floor = {'tail_lift': {}, 'ops': {}}
before = {}
for name in ORDER:
    a = bpy.data.actions[name]
    lw = lowest_series(a, wolf)
    lt = lowest_series(a, tail_v)
    before[name] = {'wolf_lowest': round(min(lw.values()), 4), 'wolf_highest_low': round(max(lw.values()), 4),
                    'tail_lowest': round(min(lt.values()), 4)}
floor['before'] = before
print('FLOOR before', json.dumps(before))
for name in ORDER:
    if before[name]['tail_lowest'] < -TOL:
        floor['tail_lift'][name] = lift_tail(bpy.data.actions[name])
print('TAILLIFT', json.dumps(floor['tail_lift']))
for name in GROUND_LOOP:
    a = bpy.data.actions[name]
    lw = lowest_series(a, wolf)
    off = {f: (-v if abs(v) > TOL else 0.0) for f, v in lw.items()}
    shift_root(a, off)
    floor['ops'][name] = {'op': 'ground-loop', 'max_up': round(max(off.values()), 4),
                          'max_down': round(min(off.values()), 4)}
for name in RAISE:
    a = bpy.data.actions[name]
    lw = lowest_series(a, wolf)
    off = {f: (-v if v < -TOL else 0.0) for f, v in lw.items()}
    shift_root(a, off)
    floor['ops'][name] = {'op': 'raise', 'keys_raised': sum(1 for v in off.values() if v > 0),
                          'max_up': round(max(off.values()), 4)}
a_dead, a_death = bpy.data.actions['Dead'], bpy.data.actions['Death']
ld = lowest_series(a_dead, wolf)
corpse = float(list(ld.values())[-1])
shift_root(a_dead, {f: -v for f, v in ld.items()})
lw = lowest_series(a_death, wolf)
off = {f: (-v if v < -TOL else -min(max(v, 0.0), max(corpse, 0.0))) for f, v in lw.items()}
shift_root(a_death, off)
floor['ops']['Dead'] = {'op': 'ground-death', 'corpse_moved': round(-corpse, 4)}
floor['ops']['Death'] = {'op': 'ground-death', 'keys_raised': sum(1 for v in lw.values() if v < -TOL),
                         'lowest_before': round(min(lw.values()), 4)}
print('FLOOROPS', json.dumps(floor['ops']))
# how much the spine bones under the saddle turn against their parents in the clips (the rider's bone choice)
spine_rot = {}
for name in ORDER:
    a = bpy.data.actions[name]
    assign(a)
    for f in frames_of(a):
        sc.frame_set(f)
        for b in ('Bone33', 'Bone35', 'Bone32', 'Bone26'):
            q = rig.pose.bones[b].matrix_basis.to_quaternion()
            ang = math.degrees(q.angle if q.angle <= math.pi else 2 * math.pi - q.angle)
            spine_rot.setdefault(name, {}).setdefault(b, 0.0)
            spine_rot[name][b] = round(max(spine_rot[name][b], ang), 2)
report['spine_local_rotation_max_deg'] = spine_rot
print('SPINEROT', json.dumps(spine_rot))

# ------------------------------------------------------------------ numbers after the floor pass
faces_np = body_faces
bind_bvh = BVHTree.FromPolygons([tuple(p) for p in rest], faces_np)
TRIS = np.array([(f[0], f[k], f[k + 1]) for f in faces_np for k in range(1, len(f) - 1)])


def winding(pts, V):
    """Generalised winding number of pts against the wolf-body triangles (posed V): ~1 inside, ~0 outside, robust
    to the open barding flaps and the holes left by the interior-face delete."""
    out = np.zeros(len(pts))
    A0, B0, C0 = V[TRIS[:, 0]], V[TRIS[:, 1]], V[TRIS[:, 2]]
    for s in range(0, len(pts), 32):
        P = pts[s:s + 32, None, :]
        A, B, Cc = A0[None] - P, B0[None] - P, C0[None] - P
        a, b, c = (np.linalg.norm(x, axis=2) for x in (A, B, Cc))
        det = np.einsum('ijk,ijk->ij', A, np.cross(B, Cc))
        den = a * b * c + np.einsum('ijk,ijk->ij', A, B) * c + np.einsum('ijk,ijk->ij', B, Cc) * a \
            + np.einsum('ijk,ijk->ij', Cc, A) * b
        out[s:s + 32] = (2 * np.arctan2(det, den)).sum(1) / (4 * math.pi)
    return out


def signed(bvh, pts, V=None):
    """Distance to the wolf body, negative inside. The nearest face's normal side flags a point as inside; the
    winding number confirms it (an open flap's back face or a flipped face would otherwise read as deep inside)."""
    out = np.empty(len(pts))
    for k, p in enumerate(pts):
        loc, nrm, idx, d = bvh.find_nearest(Vector(p))
        if loc is None:
            out[k] = 1e9
            continue
        out[k] = d if (Vector(p) - loc).dot(nrm) >= 0 else -d
    neg = np.nonzero(out < 0)[0]
    if len(neg):
        w = winding(pts[neg], rest if V is None else V)
        out[neg[np.abs(w) < 0.5]] *= -1
    return out


wolf_len = float(np.ptp(rest[group <= 1][:, 1]))
from mathutils.kdtree import KDTree  # noqa: E402
body_idx = np.nonzero(group == 0)[0]
kb = KDTree(len(body_idx))
for j, i in enumerate(body_idx):
    kb.insert(Vector(rest[i]), j)
kb.balance()
kinds = {d['piece']: d['kind'] for d in json.load(open(W.p('work', 'groups_v1.json')))['pieces']}
tr_ids = np.nonzero(trousers)[0]
sd_tr_bind = signed(bind_bvh, rest[tr_ids])
contact = tr_ids[np.abs(sd_tr_bind) < 0.015 * wolf_len]
sd_contact_bind = sd_tr_bind[np.abs(sd_tr_bind) < 0.015 * wolf_len]
rider_ids = np.nonzero(rider)[0]
sd_rider_bind = signed(bind_bvh, rest[rider_ids])
bl_ids = np.nonzero(blanket)[0]
sd_bl_bind = signed(bind_bvh, rest[bl_ids])
report['contact_bind'] = {'trouser_contact_verts': int(len(contact)), 'contact_band': 0.015 * wolf_len,
                          'rider_verts_inside_wolf_at_bind': int((sd_rider_bind < -TOL).sum()),
                          'rider_deepest_at_bind': round(float(sd_rider_bind.min()), 4),
                          'tack_verts_inside_wolf_at_bind': int((sd_bl_bind < -TOL).sum())}
print('BIND', json.dumps(report['contact_bind']))
paws_low = {}
clipnums = {}
for name in ORDER:
    a = bpy.data.actions[name]
    assign(a)
    rec = {'wolf_low': [], 'wolf_low_part': [], 'rider_low': [], 'rider_pen_new': [], 'gap_open': [],
           'tack_pen_new': [], 'paw_low': []}
    for f in frames_of(a):
        sc.frame_set(f)
        P = posed()
        wl = np.nonzero(wolf)[0][np.argmin(P[wolf, 2])]
        rec['wolf_low'].append(float(P[wl, 2]))
        rec['wolf_low_part'].append('paw/lower leg' if dom[wl] in LOWER_LEG else
                                    ('tail' if dom[wl] in TAIL else dom[wl]))
        rec['rider_low'].append(float(P[rider, 2].min()))
        rec['paw_low'].append(float(P[wolf & np.isin(dom, list(LOWER_LEG)), 2].min()))
        bvh = BVHTree.FromPolygons([tuple(p) for p in P], faces_np)
        sd_r = signed(bvh, P[rider_ids], P)
        pen_new = np.maximum(0, -sd_r) - np.maximum(0, -sd_rider_bind)
        rec['rider_pen_new'].append(float(pen_new.max()))
        worst_v = rider_ids[int(np.argmax(pen_new))]
        near = body_idx[kb.find(Vector(rest[worst_v]))[1]]
        rec.setdefault('rider_pen_part', []).append(f'{kinds[piece[worst_v]]} into {dom[near]}')
        sd_c = signed(bvh, P[contact], P)
        rec['gap_open'].append(float((sd_c - sd_contact_bind).max()))
        sd_b = signed(bvh, P[bl_ids], P)
        tp = np.maximum(0, -sd_b) - np.maximum(0, -sd_bl_bind)
        rec['tack_pen_new'].append(float(tp.max()))
        rec.setdefault('tack_pen_part', []).append(kinds[piece[bl_ids[int(np.argmax(tp))]]])
    wl = np.array(rec['wolf_low'])
    from collections import Counter
    clipnums[name] = {
        'frames': len(wl), 'wolf_lowest': round(float(wl.min()), 4), 'wolf_low_max': round(float(wl.max()), 4),
        'lowest_part': Counter(rec['wolf_low_part']).most_common(3),
        'paw_lowest': round(float(min(rec['paw_low'])), 4),
        'rider_lowest': round(float(min(rec['rider_low'])), 4),
        'rider_penetration_new_max': round(float(max(rec['rider_pen_new'])), 4),
        'rider_penetration_new_frame': int(np.argmax(rec['rider_pen_new'])),
        'rider_penetration_part': rec['rider_pen_part'][int(np.argmax(rec['rider_pen_new']))],
        'trouser_gap_open_max': round(float(max(rec['gap_open'])), 4),
        'trouser_gap_open_frame': int(np.argmax(rec['gap_open'])),
        'tack_penetration_new_max': round(float(max(rec['tack_pen_new'])), 4),
        'tack_penetration_part': rec['tack_pen_part'][int(np.argmax(rec['tack_pen_new']))]}
    print('CLIP', name, json.dumps(clipnums[name]))
report['per_clip'] = clipnums
report['floor'] = floor

# ------------------------------------------------------------------ gait (gait_measure.py's rule, Blender axes)
gait = {}
for name in ('Walking', 'Running'):
    a = bpy.data.actions[name]
    assign(a)
    f0, f1 = a.frame_range
    T = (f1 - f0) / C.FPS
    ts = np.linspace(0, T, 121)
    out = []
    for paw in PAWS:
        pts = []
        for t in ts:
            fr = f0 + t * C.FPS
            sc.frame_set(int(math.floor(fr)), subframe=fr - math.floor(fr))
            pts.append(tuple(rig.matrix_world @ rig.pose.bones[paw].head))
        pts = np.array(pts)
        up, fwd = pts[:, 2], -pts[:, 1]       # glTF y = Blender z, glTF z = Blender -y
        vz = np.gradient(fwd, ts)
        stance = (up < up.min() + 0.25 * (up.max() - up.min())) & (vz < 0)
        speed = -vz[stance].mean() if stance.any() else 0.0
        out.append({'paw': paw, 'swing': round(float(np.ptp(fwd)), 3), 'stance_frac': round(float(stance.mean()), 2),
                    'stride': round(float(speed * T), 3)})
    gait[name] = {'T': round(T, 3), 'paws': out, 'stride_median': round(float(np.median([o['stride'] for o in out])), 3)}
    print('GAIT', name, json.dumps(gait[name]))
report['gait'] = gait
report['joint_heads_rest'] = {b.name: [round(x, 4) for x in b.head_local] for b in rig.data.bones}

# ------------------------------------------------------------------ save, check glb
assign(bpy.data.actions['Standing'])
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
for o in bpy.data.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
os.makedirs(os.path.dirname(GLB), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=GLB, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
print('EXPORTED', GLB)
json.dump(report, open(REP, 'w'), indent=1, default=str)

# ------------------------------------------------------------------ renders
W.setup_workbench(res=(640, 480))
W.set_vertex_colours(body, 'group_colour', np.array([W.GROUP_COLOURS[g] for g in group]))
pm = bpy.data.meshes.new('floor')
L = 6.0
pm.from_pydata([(-L, -L, 0), (L, -L, 0), (L, L, 0), (-L, L, 0)], [], [(0, 1, 2, 3)])
plane = bpy.data.objects.new('floor', pm)
sc.collection.objects.link(plane)
W.set_vertex_colours(plane, 'c', np.array([(0.32, 0.3, 0.27)] * 4))
el = math.radians(8)


def pick_frames(name, act):
    f0, f1 = [int(round(x)) for x in act.frame_range]
    T = f1 - f0
    if name in ('Standing', 'Walking', 'Running'):
        return [f0 + round(T * k / 4) for k in range(4)]
    if name == 'AttackMelee':
        return [f0, f0 + 6, f0 + round(0.414 * C.FPS), f1]
    return [f0 + round(T * k / 3) for k in range(4)]


def framing(names):
    """Posed points (every 7th vertex) over the frames rendered for these clips, plus floor points under them."""
    pts = [rest[::7]]
    for name in names:
        a = bpy.data.actions[name]
        assign(a)
        for f in pick_frames(name, a):
            sc.frame_set(f)
            pts.append(posed()[::7])
    P = np.vstack(pts)
    lo_, hi_ = P.min(0), P.max(0)
    return np.vstack([P, np.array([[0, lo_[1] - 0.2, -0.2], [0, hi_[1] + 0.2, -0.2]])])


def side_cam(sign, pts):
    d = (sign * math.cos(el), 0.0, math.sin(el))
    return W.ortho_camera(pts, d, (0, 0, 1), margin=1.06, res=(640, 480))


os.makedirs(W.p('review', 'clips_v1'), exist_ok=True)
os.makedirs(W.p('review', 'rider_v1'), exist_ok=True)
camL = side_cam(1, framing(ORDER))
for name in ORDER:
    a = bpy.data.actions[name]
    assign(a)
    for k, f in enumerate(pick_frames(name, a)):
        sc.frame_set(f)
        W.render_to(W.p('review', 'clips_v1', f'{ORDER.index(name)}_{name}_{k}_f{f:02d}.png'), camL)
fr = framing(['Walking', 'Running'])
camL = side_cam(1, fr)
camR = side_cam(-1, fr)
for name in ('Walking', 'Running'):
    a = bpy.data.actions[name]
    assign(a)
    for k, f in enumerate(pick_frames(name, a)):
        sc.frame_set(f)
        for side, cam in (('L', camL), ('R', camR)):
            W.render_to(W.p('review', 'rider_v1', f'{name}_{side}_{k}_f{f:02d}.png'), cam)
print('RENDERED')
